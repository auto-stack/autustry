"""Exercise the actual catalog exporter. All artwork is generated in a temp dir."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib

from PIL import Image

from tools.catalog import CatalogError, export_catalog


def write_json(path, document):
    path.write_text(json.dumps(document), encoding="utf-8")


def page(path, key, mode="RGBA", size=(4, 2)):
    image = Image.new(mode, size, "orange" if key == "second" else "navy")
    image.save(path)
    return {"id": key, "path": path.name, "width": size[0], "height": size[1],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def chunk(name, payload=b""):
    return (len(payload).to_bytes(4, "big") + name + payload
            + zlib.crc32(name + payload).to_bytes(4, "big"))


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="catalog-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.json"
        self.output = self.root / "out" / "catalog.json"
        self.data = {
            "pages": [page(self.root / "b.png", "second"), page(self.root / "a.png", "first", "RGB")],
            "regions": [{"id": "icon.ore", "page": "second", "rect": [2, 1, 2, 1]},
                        {"id": "icon.default", "page": "first", "rect": [0, 0, 4, 2]}],
            "items": [{"id": "item.ore", "icon": "icon.ore", "required": True},
                      {"id": "optional", "icon": "absent", "required": False, "fallback": "item.ore"}],
            "aliases": [{"id": "old", "target": "legacy"}, {"id": "legacy", "target": "optional"}],
        }
        write_json(self.source, self.data)
        self.good = export_catalog(self.source, self.output)
        self.saved = self.output.read_bytes()

    def unchanged(self):
        self.assertEqual(self.output.read_bytes(), self.saved)
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])

    def reject(self, pattern):
        write_json(self.source, self.data)
        with self.assertRaisesRegex(CatalogError, pattern):
            export_catalog(self.source, self.output)
        self.unchanged()

    def test_stable_bytes_and_symbolic_references(self):
        self.assertEqual(self.good, json.loads(self.saved))
        for kind, records in self.data.items():
            self.assertEqual(self.good[kind], sorted(records, key=lambda r: r["id"]))
            records.reverse()
        write_json(self.source, self.data)
        self.assertEqual(export_catalog(self.source, self.output), self.good)
        self.unchanged()

    def test_identical_page_from_another_file_collapses(self):
        self.data["page_files"] = ["extra.json"]
        write_json(self.root / "extra.json", {"pages": self.data["pages"][::-1]})
        write_json(self.source, self.data)
        self.assertEqual(export_catalog(self.source, self.output), self.good)
        self.unchanged()

    def test_nested_page_paths_and_equal_bytes_under_different_sources(self):
        nested = self.root / "zones"
        nested.mkdir()
        extra = page(nested / "b.png", "second")
        self.assertEqual(extra, self.data["pages"][0])
        write_json(nested / "zone.json", {"pages": [extra]})
        self.data["page_files"] = ["zones/zone.json"]
        self.reject(r"zone.json.pages\[0\].*duplicate 'second'.*source.json.pages\[0\]")
        self.data["pages"].pop(0)
        write_json(self.source, self.data)
        result = export_catalog(self.source, self.output)
        self.assertEqual(result["pages"][1]["path"], "zones/b.png")

    def test_page_conflict_checked_before_missing_file(self):
        self.data["pages"].append(dict(self.data["pages"][0], path="absent.png"))
        self.reject(r"pages\[2\].*duplicate.*pages\[0\]")

    def test_extra_page_conflicting_size_or_digest(self):
        self.data["page_files"] = ["extra.json"]
        for change in ({"width": 3}, {"sha256": "f" * 64}):
            with self.subTest(change=change):
                extra = dict(self.data["pages"][0], **change)
                write_json(self.root / "extra.json", {"pages": [extra]})
                self.reject(r"extra.json.pages\[0\].*duplicate.*source.json.pages\[0\]")

    def test_duplicate_content_and_region_names(self):
        for kind in ("items", "regions", "aliases"):
            with self.subTest(kind=kind):
                self.data[kind].append(self.data[kind][0])
                self.reject(rf"{kind}\[2\].*duplicate.*{kind}\[0\]")
                self.data[kind].pop()

    def test_alias_cannot_shadow_item(self):
        self.data["aliases"][0]["id"] = "item.ore"
        self.reject(r"aliases\[0\].*already defined.*items\[0\]")

    def test_cycle_in_aliases(self):
        self.data["aliases"][1]["target"] = "old"
        self.reject(r"target cycle old -> legacy -> old")

    def test_fallback_cycle_even_with_available_icon(self):
        self.data["items"][0]["fallback"] = "optional"
        self.reject(r"fallback cycle item.ore -> optional -> item.ore")

    def test_missing_alias_target(self):
        self.data["aliases"][1]["target"] = "ghost"
        self.reject(r"aliases\[1\].*missing target 'ghost'")

    def test_missing_fallback_or_unusable_final_item(self):
        item = self.data["items"][1]
        item["fallback"] = "unknown"
        self.reject("missing fallback 'unknown'")
        item["fallback"] = "legacy"
        self.reject("missing fallback 'legacy'")
        del item["fallback"]
        self.reject("missing icon 'absent'")

    def test_required_icon_cannot_fall_back(self):
        self.data["items"][1]["required"] = True
        self.reject(r"items\[1\].*missing icon 'absent'")

    def test_types_are_not_coerced(self):
        self.data["items"][0]["required"] = 1
        self.reject("required must be boolean")
        self.data["items"][0]["required"] = True
        self.data["pages"][0]["width"] = 4.0
        self.reject("page dimensions")

    def test_region_coordinates(self):
        for rect in ([3, 1, 2, 1], [2, 1, 2, 2], [2, -1, 2, 1], [-1, 0, 2, 1],
                     [0, 0, 0, 1], [0, 0, 1, -1], [True, 0, 1, 1], [0, 1, 2], "1234"):
            with self.subTest(rect=rect):
                self.data["regions"][0]["rect"] = rect
                self.reject(r"regions\[0\].*rect")

    def test_region_missing_page_reference(self):
        self.data["regions"][0]["page"] = "ghost"
        self.reject(r"regions\[0\].*missing page 'ghost'")

    def test_unsupported_metadata_cannot_be_dropped(self):
        self.data["regions"][0]["rotated"] = True
        self.reject(r"regions\[0\].*unknown.*rotated")

    def test_relative_paths_only(self):
        for path in ("../b.png", "a/../b.png", "/b.png", "C:/b.png", "a\\b.png",
                     "b.png:stream", "a//b.png", "b;exit.png", "NUL.png"):
            with self.subTest(path=path):
                self.data["pages"][0]["path"] = path
                self.reject("unsafe relative path")
        self.data["page_files"] = ["../extra.json"]
        self.reject(r"page_files\[0\].*unsafe relative path")

    def test_script_delimiters_rejected(self):
        for key in ("ore;quit", "ore|quit", "a:b", "a\nb", 'a"b', "a..b", "a b", ""):
            with self.subTest(key=key):
                self.data["items"][1]["icon"] = key
                self.reject(r"items\[1\].icon.*invalid identifier")

    def test_missing_page_file(self):
        (self.root / "b.png").unlink()
        self.reject(r"pages\[0\].*cannot load.*b.png")

    def test_png_dimensions_and_limit(self):
        self.data["pages"][0]["height"] = 3
        self.reject("PNG dimensions mismatch")
        self.data["pages"][0] = page(self.root / "b.png", "second", size=(2049, 2))
        self.reject("1..2048")
        self.data["pages"][0] = page(self.root / "b.png", "second", size=(2048, 2))
        write_json(self.source, self.data)
        self.assertEqual(export_catalog(self.source, self.output)["pages"][1]["width"], 2048)

    def test_changed_pixels_under_same_path(self):
        page(self.root / "b.png", "other")
        self.reject("SHA-256 mismatch")

    def test_unsupported_png_and_truncation_with_matching_digest(self):
        self.data["pages"][0] = page(self.root / "b.png", "second", "L")
        self.reject("RGB8 or RGBA8")
        self.data["pages"][0] = page(self.root / "b.png", "second")
        raw = (self.root / "b.png").read_bytes()
        for invalid in (raw[:-3], raw + b"extra"):
            with self.subTest(size=len(invalid)):
                (self.root / "b.png").write_bytes(invalid)
                self.data["pages"][0]["sha256"] = hashlib.sha256(invalid).hexdigest()
                self.reject("PNG")

    def replace_png(self, data):
        (self.root / "b.png").write_bytes(data)
        self.data["pages"][0]["sha256"] = hashlib.sha256(data).hexdigest()

    def test_reject_invalid_png_chunks_even_with_updated_digest(self):
        raw = (self.root / "b.png").read_bytes()
        head, body, end = raw[:33], raw[33:-12], raw[-12:]
        palette = chunk(b"PLTE", b"rgb")
        pixels = body[8:-4]
        self.assertEqual(body, chunk(b"IDAT", pixels))
        for label, data, error in (
            ("bad signature", b"x" + raw[1:], "signature"),
            ("animation", head + chunk(b"acTL", bytes(8)) + body + end, "animation"),
            ("bad stream", head + chunk(b"IDAT", b"not a zlib stream") + end, "stream"),
            ("unknown critical", head + chunk(b"ABCD") + body + end, "unknown critical"),
            ("extra header", head + head[8:] + body + end, "IHDR"),
            ("bad name", head + chunk(b"ab1D") + body + end, "chunk type"),
            ("duplicate palette", head + palette * 2 + body + end, "PLTE"),
            ("late palette", head + body + palette + end, "PLTE"),
            ("missing data", head + end, "IDAT"),
            ("split data", head + chunk(b"IDAT", pixels[:2]) + chunk(b"abCD")
             + chunk(b"IDAT", pixels[2:]) + end, "IDAT"),
            ("bad end length", head + body + chunk(b"IEND", b"x"), "IEND"),
            ("bad end CRC", raw[:-1] + bytes([raw[-1] ^ 1]), "CRC"),
            ("bad data CRC", head + body[:-1] + bytes([body[-1] ^ 1]) + end, "CRC"),
            ("truncated stream", head + chunk(b"IDAT", pixels[:-1]) + end, "stream"),
            ("excess pixels", head + chunk(b"IDAT", zlib.compress(bytes(35))) + end, "stream"),
        ):
            with self.subTest(label=label):
                self.replace_png(data)
                self.reject(r"source.json.pages\[0\].*PNG.*" + error + r".*b.png")

    def test_accept_png_ancillary_chunk_and_contiguous_data(self):
        raw = (self.root / "b.png").read_bytes()
        pixels = raw[41:-16]
        self.replace_png(raw[:33] + chunk(b"abCD") + chunk(b"IDAT", pixels[:2])
                         + chunk(b"IDAT", pixels[2:]) + raw[-12:])
        write_json(self.source, self.data)
        result = export_catalog(self.source, self.output)
        self.assertEqual(result["pages"][1], self.data["pages"][0])
        self.assertEqual(result, json.loads(self.output.read_bytes()))

    def test_duplicate_keys_and_malformed_document(self):
        for raw, message in (('{"pages":[],"pages":[]}', "duplicate JSON key"), ("{", "source.json")):
            with self.subTest(raw=raw):
                self.source.write_text(raw, encoding="utf-8")
                with self.assertRaisesRegex(CatalogError, message):
                    export_catalog(self.source, self.output)
                self.unchanged()

    def test_reject_output_overlapping_an_input(self):
        for path in (self.source, self.root / "b.png"):
            with self.subTest(path=path):
                before = path.read_bytes()
                with self.assertRaisesRegex(CatalogError, "cannot overwrite"):
                    export_catalog(self.source, path)
                self.assertEqual(path.read_bytes(), before)

    def test_atomic_publish_failure_cleans_temp_file(self):
        self.data["regions"][0]["rect"] = [0, 0, 1, 1]
        write_json(self.source, self.data)
        with patch("tools.catalog.os.replace", side_effect=PermissionError("locked")) as replace:
            with self.assertRaisesRegex(PermissionError, "locked"):
                export_catalog(self.source, self.output)
            replace.assert_called_once()
            temp, dest = replace.call_args.args
            self.assertEqual(Path(temp).parent, dest.parent)
            self.assertEqual(dest, self.output)
        self.unchanged()
