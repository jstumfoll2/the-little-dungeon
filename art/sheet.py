"""Review sheets: before (git HEAD) / after (working tree) pictures side by side.

Run: python3 art/sheet.py OUT.png [--cols N] [--width PX] [--only-after] NAME_OR_PREFIX ...
A name is an art name without the art_ prefix (scene_world_map, npc_guard_tam, item_rope...). A name
ending in * takes every match. Layered sprites are stacked in their layer order with the resting face
(open eyes, calm mouth), the way the game shows them at rest.
"""
import glob, io, os, subprocess, sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = "app/src/main/res/drawable-nodpi"
HIDE = ("eye_closed", "mouth_talk", "mouth_scared", "mouth_happy", "lid_open", "glow", "brew")
ORDER = ["shadow", "wing_back", "wing_left", "wing_right", "cape", "tail", "leg_back", "legs", "arm_back", "back",
         "base", "body", "leg_front", "wing_front", "arm", "head", "eye_open", "mouth_calm", "lid_closed", "front",
         "left", "right", "frame", "hat", "feather", "gear", "arm_front"]


def files_for(name, layers):
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, RES, f"art_{name}_*.webp"))):
        layer = os.path.basename(f)[len(f"art_{name}_"):-5]
        if layer in layers:
            out.append((layers.index(layer), f))
    return [f for _, f in sorted(out)]


def names_matching(pat):
    if pat.endswith("*"):
        base = pat[:-1]
        found = set()
        for f in glob.glob(os.path.join(ROOT, RES, f"art_{base}*.webp")):
            n = os.path.basename(f)[4:-5]
            for l in ORDER + list(HIDE):
                if n.endswith("_" + l):
                    n = n[: -len(l) - 1]
                    break
            found.add(n)
        return sorted(found)
    return [pat]


def load(path, before):
    rel = os.path.relpath(path, ROOT)
    if before:
        r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{rel}"], capture_output=True)
        if r.returncode:
            return None
        return Image.open(io.BytesIO(r.stdout)).convert("RGBA")
    return Image.open(path).convert("RGBA")


def picture(name, before):
    single = os.path.join(ROOT, RES, f"art_{name}.webp")
    if os.path.exists(single):
        return load(single, before)
    parts = [p for p in files_for(name, ORDER) if p]
    img = None
    for p in parts:
        im = load(p, before)
        if im is None:
            continue
        img = im if img is None else Image.alpha_composite(img, im.resize(img.size))
    return img


def main():
    args = sys.argv[1:]
    out = args.pop(0)
    cols, width, only_after = 2, 900, False
    while args and args[0].startswith("--"):
        a = args.pop(0)
        if a == "--cols":
            cols = int(args.pop(0))
        elif a == "--width":
            width = int(args.pop(0))
        elif a == "--only-after":
            only_after = True
    names = [n for pat in args for n in names_matching(pat)]
    tiles = []
    for n in names:
        for before in ([False] if only_after else [True, False]):
            im = picture(n, before)
            if im is None:
                continue
            h = int(im.height * width / im.width)
            bg = Image.new("RGBA", (width, h + 28), "#efe6d6")
            bg.alpha_composite(im.resize((width, h), Image.LANCZOS))
            ImageDraw.Draw(bg).text((8, h + 6), f"{n}  {'BEFORE' if before else 'AFTER'}", fill="#3a2a20")
            tiles.append(bg)
    if not tiles:
        sys.exit("nothing matched")
    if not only_after:
        cols = max(2, cols - cols % 2)
    rows = (len(tiles) + cols - 1) // cols
    th = max(t.height for t in tiles)
    sheet = Image.new("RGB", (cols * (width + 8) + 8, rows * (th + 8) + 8), "#cfc4b2")
    for i, t in enumerate(tiles):
        sheet.paste(t, (8 + (i % cols) * (width + 8), 8 + (i // cols) * (th + 8)), t)
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
