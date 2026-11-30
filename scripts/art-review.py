#!/usr/bin/env python3
"""The art review tool and the automatic layer checks.

    ./gradlew :engine:artManifest
    python3 scripts/art-review.py engine/build/art/manifest.json app/src/main/res/drawable-nodpi OUT_DIR   # review sheets
    python3 scripts/art-review.py engine/build/art/manifest.json app/src/main/res/drawable-nodpi --check  # checks only

Review sheets: every character stacked exactly as the game stacks it (the manifest's layer order, every face), with its
pivots marked, and every backdrop with the stage drawn over it (the floor band where feet go, the hero's side, the
visitors' side and the corner the picture choices sit in), so a review is a look at a few pages, not at 500 files.

Checks (they fail the build): every layer of a character is painted on the same canvas; no painted layer is empty; the
eyes and mouths sit inside the head (or the body, for one-piece characters); no hat, helmet or crown (a character's own,
or any head gear on a hero) comes down over the eyes; every pivot is on the canvas; every backdrop is 16:9.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

FACE_TOLERANCE = 0.04  # a face may reach this far (of the canvas) past its head, for ears and big grins
HAT_WORDS = {"hat", "helm", "helmet", "crown", "hood", "cap"}
HAT_LIMIT = 0.5  # a hat's brim may come down this far into the eyes' box (which holds the brows), and no further


def is_hat(name):
    """A hat by the words of its name (art_gear_leather_cap, hat, iron_helm), so a cape is not one."""
    words = name.replace(".webp", "").split("_")
    return any(w in HAT_WORDS for w in words)


def brim(img, x0, x1, fill=0.25):
    """The lowest row where the hat covers at least [fill] of the columns between x0 and x1, or None."""
    a = img.getchannel("A").crop((x0, 0, x1, img.size[1]))
    w = x1 - x0
    px = a.load()
    for y in range(a.size[1] - 1, -1, -1):
        if sum(1 for x in range(w) if px[x, y] > 128) > fill * w:
            return y
    return None


def hats_over_eyes(manifest, art_dir):
    """Jason's note (low hats): every hat a character can wear must sit above the eye line."""
    problems = []
    head_gear = sorted(f[:-5] for f in os.listdir(art_dir) if f.startswith("art_gear_") and f.endswith(".webp") and is_hat(f))
    for rig in manifest["rigs"]:
        eye = load(art_dir, f"art_{rig['id']}_{rig['eyeOpen']}")
        box = eye.getchannel("A").getbbox() if eye is not None else None
        if box is None:
            continue
        hats = [(l["name"], load(art_dir, f"art_{rig['id']}_{l['name']}")) for l in rig["layers"] if not l.get("gear") and is_hat(l["name"])]
        if any(l.get("gear") == "HEAD" for l in rig["layers"]):
            hats += [(g, load(art_dir, g)) for g in head_gear]
        line = box[1] + HAT_LIMIT * (box[3] - box[1])
        for name, img in hats:
            if img is None or img.size != eye.size:
                continue
            y = brim(img, box[0], box[2])
            if y is not None and y > line:
                problems.append(f"{rig['id']}: {name} comes down to row {y}, over the eyes (they start at {box[1]})")
    return problems


def load(art_dir, name):
    path = os.path.join(art_dir, name + ".webp")
    return Image.open(path).convert("RGBA") if os.path.exists(path) else None


def rig_layers(rig, art_dir):
    """The painted layers of a rig in drawing order (gear overlays and locked extras left out), and its faces."""
    out = []
    for layer in rig["layers"]:
        if layer.get("gear"):
            continue
        if layer["motion"] == "FACE":
            for face in (rig["eyeOpen"], rig["mouthCalm"]):
                img = load(art_dir, f"art_{rig['id']}_{face}")
                if img is not None:
                    out.append((face, "FACE", img))
            continue
        img = load(art_dir, f"art_{rig['id']}_{layer['name']}")
        if img is not None:
            out.append((layer["name"], layer["motion"], img))
    return out


def check(manifest, art_dir):
    problems = []
    for rig in manifest["rigs"]:
        layers = rig_layers(rig, art_dir)
        faces = [load(art_dir, f"art_{rig['id']}_{f}") for f in rig["faces"]]
        if not layers:
            continue
        size = layers[0][2].size
        for name, _, img in layers + [(f, "FACE", i) for f, i in zip(rig["faces"], faces) if i is not None]:
            if img.size != size:
                problems.append(f"{rig['id']}: {name} is {img.size}, the rest are {size}")
            if img.getchannel("A").getbbox() is None:
                problems.append(f"{rig['id']}: {name} is empty")
        holder = [i for n, m, i in layers if m == "HEAD"]
        if holder:
            box = holder[0].getchannel("A").getbbox()
            for f, img in zip(rig["faces"], faces):
                if img is None or box is None or img.size != holder[0].size:
                    continue
                fb = img.getchannel("A").getbbox()
                if fb is None:
                    continue
                w, h = img.size
                slack = (FACE_TOLERANCE * w, FACE_TOLERANCE * h)
                if fb[0] < box[0] - slack[0] or fb[1] < box[1] - slack[1] or fb[2] > box[2] + slack[0] or fb[3] > box[3] + slack[1]:
                    problems.append(f"{rig['id']}: {f} {fb} sits outside its head {box}")
        for key in ("neck", "tailRoot", "shoulder", "wingRoot"):
            x, y = rig[key]
            if not (0 <= x <= 1 and 0 <= y <= 1):
                problems.append(f"{rig['id']}: {key} {rig[key]} is off the canvas")
    problems += hats_over_eyes(manifest, art_dir)
    aspect = manifest["stage"]["aspect"]
    for f in sorted(os.listdir(art_dir)):
        if f.startswith("art_scene_") and f.endswith(".webp"):
            w, h = Image.open(os.path.join(art_dir, f)).size
            if abs(w / h - aspect) > 0.01:
                problems.append(f"{f}: {w}x{h} is not 16:9")
    return problems


def sheet(manifest, art_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cell = 300
    rigs = manifest["rigs"]
    cols = 6
    rows = (len(rigs) + cols - 1) // cols
    page = Image.new("RGBA", (cols * cell, rows * (cell + 24)), (250, 246, 236, 255))
    draw = ImageDraw.Draw(page)
    for i, rig in enumerate(rigs):
        layers = rig_layers(rig, art_dir)
        if not layers:
            continue
        canvas = Image.new("RGBA", layers[0][2].size, (0, 0, 0, 0))
        for _, _, img in layers:
            if img.size == canvas.size:
                canvas.alpha_composite(img)
        cw, ch = canvas.size
        d = ImageDraw.Draw(canvas)
        for key, colour in (("neck", (220, 40, 40, 255)), ("shoulder", (40, 120, 220, 255)), ("tailRoot", (40, 170, 60, 255)), ("wingRoot", (160, 60, 200, 255))):
            x, y = rig[key]
            r = max(cw, ch) // 80
            d.ellipse((x * cw - r, y * ch - r, x * cw + r, y * ch + r), outline=colour, width=max(2, r // 2))
        canvas.thumbnail((cell, cell))
        x0, y0 = (i % cols) * cell, (i // cols) * (cell + 24)
        page.alpha_composite(canvas, (x0 + (cell - canvas.width) // 2, y0))
        draw.text((x0 + 6, y0 + cell + 4), rig["id"], fill=(40, 30, 20, 255))
    page.convert("RGB").save(os.path.join(out_dir, "characters.png"))

    st = manifest["stage"]
    scenes = sorted(f for f in os.listdir(art_dir) if f.startswith("art_scene_") and f.endswith(".webp"))
    w, h = 480, 270
    cols = 4
    for start in range(0, len(scenes), 16):
        part = scenes[start:start + 16]
        rows = (len(part) + cols - 1) // cols
        page = Image.new("RGB", (cols * w, rows * (h + 22)), (250, 246, 236))
        draw = ImageDraw.Draw(page)
        for i, f in enumerate(part):
            img = Image.open(os.path.join(art_dir, f)).convert("RGBA").resize((w, h))
            over = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            o = ImageDraw.Draw(over)
            o.rectangle((0, st["floor"][0] * h, w, st["floor"][1] * h), fill=(255, 220, 0, 60), outline=(255, 200, 0, 200))
            o.line((st["heroRight"] * w, 0, st["heroRight"] * w, h), fill=(40, 120, 220, 200), width=2)
            o.line((st["visitorLeft"] * w, 0, st["visitorLeft"] * w, h), fill=(220, 40, 40, 200), width=2)
            o.rectangle((st["choices"][0] * w, st["choices"][1] * h, w, h), outline=(255, 255, 255, 220), width=2)
            img.alpha_composite(over)
            x0, y0 = (i % cols) * w, (i // cols) * (h + 22)
            page.paste(img.convert("RGB"), (x0, y0))
            draw.text((x0 + 4, y0 + h + 4), f[len("art_scene_"):-5], fill=(40, 30, 20))
        page.save(os.path.join(out_dir, f"backdrops-{start // 16 + 1}.png"))


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    manifest = json.load(open(sys.argv[1]))
    art_dir = sys.argv[2]
    problems = check(manifest, art_dir)
    for p in problems:
        print("ART:", p)
    if sys.argv[3] != "--check":
        sheet(manifest, art_dir, sys.argv[3])
        print("Review sheets in", sys.argv[3])
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
