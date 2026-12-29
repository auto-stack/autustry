"""Make independent pixel targets at measured region coordinates for the AGE sampler."""
from PIL import Image, ImageDraw

WINDOW = 2048


def create_targets(metrics, save):
    # Most of the sample fits the first window of each page. Keep the page
    # origin in that case. For remote rectangles use a recorded window offset.
    groups = {}
    for pack, atlas in metrics["packs"].items():
        for r in atlas["records"].values():
            x, y, w, h = r["rect"]
            left = x//WINDOW*WINDOW
            top = y//WINDOW*WINDOW
            if x+w-left > WINDOW:
                left = x
            if y+h-top > WINDOW:
                top = y
            page_id = f"uv_{pack}_{r['page']}_{left}_{top}"
            r["window"] = [left, top]
            r["chart"] = [page_id, x-left, y-top, w, h]
            groups.setdefault(page_id, []).append(r)

    for page_id, group in groups.items():
        width = max(r["chart"][1]+r["chart"][3] for r in group)
        height = max(r["chart"][2]+r["chart"][4] for r in group)
        image = Image.new("RGB", (width, height), "#e91689")
        draw = ImageDraw.Draw(image)
        for r in group:
            _, x, y, w, h = r["chart"]
            # Fiducial colors identify the four corners and a coordinate-coded
            # interior. Bleeding outside the expected bounds exposes magenta.
            u, v = r["rect"][:2]
            color = (u % 256, v % 256, 50 + r["page"]*20)
            draw.rectangle((x, y, x+w-1, y+h-1), color)
            if min(w, h) >= 4:
                for right, bottom, tone in [(0, 0, "#ffc36a"), (1, 0, "#48c9de"),
                                             (0, 1, "#aa89ef"), (1, 1, "#79eca6")]:
                    a, b = x + right*(w-w//4), y + bottom*(h-h//4)
                    draw.rectangle((a, b, a+w//4-1, b+h//4-1), tone)
        save(page_id, image)
