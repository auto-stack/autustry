"""Project validated catalog records into lookup functions for the AGE script host."""
import re
from pathlib import Path


def literal(name):
    # Interpolated values cross both Auto source and the host command grammar.
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError(f"invalid Auto catalog key: {name!r}")
    return name


def bind_script(catalog, template: Path) -> str:
    """Generate only data accessors. Alias and optional-item traversal stay in Auto."""
    items = catalog["items"]
    aliases = catalog["aliases"]
    lines = [f"fn catalog_size() int {{ return {len(items) + len(aliases)} }}"]

    def table(name, records, column):
        lines.append(f"fn {name}(id str) str {{")
        for record in records:
            if column in record:
                key = literal(record["id"])
                value = literal(record[column])
                lines.append(f'    if id == "{key}" {{ return "{value}" }}')
        lines.extend(['    return ""', '}'])

    table("alias_target", aliases, "target")
    table("item_icon", items, "icon")
    table("item_fallback", items, "fallback")
    lines.append("fn region_frame(id str) str {")
    for entry in catalog["regions"]:
        key = literal(entry["id"])
        rect = entry["rect"]
        if len(rect) != 4 or any(type(n) is not int for n in rect):
            raise ValueError(f"invalid pixel rectangle for {key}")
        frame = "|".join([literal(entry["page"]), *map(str, rect)])
        lines.append(f'    if id == "{key}" {{ return "{frame}" }}')
    lines.extend(['    return ""', '}'])

    for name, prefix, records in [
        ("clicked_id", "event=ui_action:select.", items + aliases),
        ("selected_id", ";kv.selected=", items),
    ]:
        lines.append(f"fn {name}(ctx str) str {{")
        for entry in records:
            key = literal(entry["id"])
            lines.append(f'    if ctx.contains("{prefix}{key};") {{ return "{key}" }}')
        lines.extend(['    return ""', '}'])
    return "\n".join(lines) + "\n\n" + template.read_text(encoding="utf-8")
