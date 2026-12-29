"""Run one named raw-sprite metadata check. See docs/reports/java-sprite-binding.md."""
from time import perf_counter

START = perf_counter()

import argparse
import json
from pathlib import Path
import struct
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.sprite_audit import audit_sprites


def expect(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def png_header(repo, relative, width=3, height=2):
    # IHDR only: the routine must not need pixel data.
    path = repo / "core/assets-raw/sprites" / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    chunk = b"IHDR" + struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0\r" + chunk + struct.pack(">I", zlib.crc32(chunk)))
    return path


def counts(*names):
    return dict(floor={}, overlay={}, block=dict.fromkeys(names, 1))


def six_groups(repo):
    for stem in ("sun", "sun1", "dust1", "dust2", "hay1", "hay3", "pit", "air-factory",
                 "blue-router", "alpha/a", "beta/a", "alpha/b1", "beta/b1"):
        png_header(repo, stem + ".png")
    data = counts("sun", "dust", "hay", "air", "blue", "a", "b", "Pit")
    data["overlay"] = {"blue": 42, "air": 100}
    result = audit_sprites(repo, data)
    expect(result["summary"], dict(names=8, exact=1, variant=1, partial=1,
                                   missing=2, ambiguous=2, excluded=1))
    expect(result["items"]["dust"]["sizes"], [[3, 2]])
    expect(result["items"]["blue"]["layers"], ["overlay", "block"])
    expect(result["items"]["hay"]["kind"], "partial")
    expect(result["items"]["sun"]["kind"], "exact")
    expect(result["items"]["Pit"]["kind"], "missing")
    expect(result["items"]["air"]["sizes"], [])
    expect(result["items"]["a"]["kind"], "ambiguous")
    expect(result["items"]["b"]["kind"], "ambiguous")
    expect(result["png_count"], 13)
    expect(result["component_checks"], {})
    expect(json.loads(json.dumps(result)), result)


def parts(repo):
    for stem in ("reinforced-conduit-bottom-0", "reinforced-conduit-top-0",
                 "conduit-bottom-0", "conduit-bottom-1", "conduit-bottom-2",
                 "alt/conduit-bottom-2", "reinforced-conduit-cap"):
        png_header(repo, stem + ".png")
    result = audit_sprites(repo, counts("reinforced-conduit"))
    expect(result["summary"]["partial"], 1)
    probe = result["component_checks"]["reinforced-conduit"]
    expect(probe["cap"], "direct")
    expect(probe["top"], dict(direct=1, fallback=0, ambiguous=0, absent=4))
    expect(probe["bottom"], dict(direct=1, fallback=1, ambiguous=1, absent=2))


def presence(repo):
    png_header(repo, "marker.png")
    out = repo / "core/assets/sprites"
    (out / "fallback").mkdir(parents=True)
    for atlas in (None, "fallback/sprites.aatls", "sprites.aatls"):
        if atlas:
            (out / atlas).touch()
        result = audit_sprites(repo, counts("marker"))
        expect(result["atlas_present"], atlas == "sprites.aatls")
        expect(result["fallback_present"], atlas is not None)


def reject(case, repo):
    ref = counts("input")
    if case == "empty":
        (repo / "core/assets-raw/sprites").mkdir(parents=True)
    elif case == "crc":
        path = png_header(repo, "input.png")
        path.write_bytes(path.read_bytes()[:29] + b"\0" * 4)
    elif case == "size":
        png_header(repo, "input.png", 0)
    else:
        png_header(repo, "input.png")
        if case == "layers":
            ref.pop("floor")
        elif case == "count":
            ref["block"]["input"] = True
        elif case == "name":
            ref = counts("../input")
    try:
        audit_sprites(repo, ref)
    except ValueError as error:
        expected = {"empty": "index is empty", "crc": "PNG header", "size": "PNG dimensions",
                    "layers": "expected floor", "count": "block count", "name": "block name"}
        if expected[case] not in str(error):
            raise
    else:
        raise AssertionError("expected an explicit " + case + " failure")


def real(case, repo):
    from tools.msav_inspect import inspect_map

    data = inspect_map(repo / "core/assets/maps/erekir" / (case + ".msav"))
    result = audit_sprites(repo, data["counts"])
    n = 45 if case == "onset" else 41
    expect(result["summary"], dict(names=n, exact=18, variant=n - 21, partial=2,
                                   missing=0, ambiguous=0, excluded=1))
    expect(result["png_count"], 2208)
    rows = result["items"]
    expect(rows["rhyolite"], dict(kind="variant", layers=["floor"], numbered=3,
                                   components=0, sizes=[[32, 32]]))
    expect(rows["yellow-stone-wall"]["numbered"], 2)
    expect(rows["ore-tungsten"]["layers"], ["overlay"])
    expect(rows["ore-tungsten"]["numbered"], 3)
    expect(rows["core-bastion"]["sizes"], [[128, 128]])
    expect(rows["air"]["kind"], "excluded")
    expect(rows["reinforced-conduit"]["sizes"], [[32, 32], [50, 32]])
    expect({k for k, v in rows.items() if v["kind"] == "partial"}, {"duct", "reinforced-conduit"})
    for key, parts_check in result["component_checks"].items():
        expect(parts_check["top"]["direct"], 5)
        expect(parts_check["bottom"]["direct" if key == "duct" else "fallback"], 5)
        expect(parts_check["cap"], "absent" if key == "duct" else "direct")
    expect(sorted(result["component_checks"]), ["duct", "reinforced-conduit"])
    for key in ("atlas_present", "fallback_present"):
        folder = repo / "core/assets/sprites"
        if key == "fallback_present":
            folder /= "fallback"
        expect(result[key], (folder / "sprites.aatls").is_file())


if __name__ == "__main__":
    synthetic = {"groups": six_groups, "parts": parts, "presence": presence}
    cases = [*synthetic, "empty", "crc", "size", "layers", "count", "name", "onset", "aegis"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=cases)
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="autustry-sprite-") as folder:
        prepared = perf_counter()
        if args.case in ("onset", "aegis"):
            if args.repo is None:
                parser.error("official checks require --repo at the documented revision")
            real(args.case, args.repo)
        elif args.case in synthetic:
            synthetic[args.case](Path(folder))
        else:
            reject(args.case, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=prepared - START, checks=checked - prepared,
                          cleanup=end - checked, seconds=end - START)))
    if end - START > 10:
        raise TimeoutError(args.case)
