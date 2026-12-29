"""Whisperwood: the kingdom map painting, road backdrops and one scene per place.

Same house style as dungeon_scenes (Doc builder, paper grain, vignette) and the same overlay zones:
bottom-left open for the hero, top centre quiet for the caption, centre-right calm for pictures.
Names: `scene_world_map`, `scene_road_<terrain>`, `scene_<location id>` (camp is `scene_camp`,
already painted in dungeon_scenes).
"""
import math
from dungeon_scenes import (Doc, W, H, INK, cloud, ground_shadow, smooth, blob_pts, glow, sparkle, flame, torch, tree, pine,
                            lantern, mushroom, grass_blades, motes, stalactites, stone_blocks, barrel,
                            crate, sack, apple, cattails, lily_pad, banner, arch_path, crystal_cluster)

SKIES = {
    "day": [(0, "#8fc9ef"), (0.6, "#cfe9f5"), (1, "#fff2cf")],
    "dusk": [(0, "#9c8fd0"), (0.45, "#f2b6a0"), (1, "#ffe2a8")],
    "gloom": [(0, "#5d5a86"), (0.6, "#8c88ac"), (1, "#c3bad0")],
    "night": [(0, "#1d2350"), (0.6, "#4a4a86"), (1, "#8a7aa8")],
    "storm": [(0, "#6a7a95"), (0.6, "#a3b0c2"), (1, "#d6dce2")],
}


def sky(d, kind="day", sun=None):
    d.add(f'<rect width="{W}" height="{H}" fill="{d.lin(SKIES[kind])}"/>')
    if kind == "night":
        for _ in range(70):
            d.add(f'<circle cx="{d.r.uniform(0, W):.0f}" cy="{d.r.uniform(0, 420):.0f}" r="{d.r.uniform(1, 3):.1f}" fill="#fffbe6" opacity="0.8"/>')
        d.add(glow(d, 1500, 160, 220, "#f4f0ff", 0.6))
        d.add('<circle cx="1500" cy="160" r="52" fill="#fbf8ff"/>')
    elif sun:
        d.add(glow(d, sun[0], sun[1], 420, "#fff1b8", 0.7))
        d.add(glow(d, sun[0], sun[1], 120, "#fffbe6", 0.8))
        d.add(f'<circle cx="{sun[0]}" cy="{sun[1]}" r="64" fill="{d.rad([(0, "#fffbe8"), (0.7, "#fff0b0"), (1, "#ffe08a")])}"/>')
    for cx, cy, s in [(240, 150, 1.0), (1650, 130, 1.2), (1000, 330, 0.7)]:
        d.add(cloud(d, cx, cy, s, kind))


def hills(d, y, col_a, col_b, amp=70, seed=0, step=240):
    """A band of soft rolling hills: a gradient body, a sunlit crest line and a few tufts along the top."""
    r = d.r
    pts = [(x, y + r.uniform(-amp, amp)) for x in range(-100, W + 200, step)]
    g = d.lin([(0, col_a), (1, col_b)])
    crest = smooth(pts, closed=False)
    d.add(f'<path d="{crest} L{W + 200} {H} L-100 {H} Z" fill="{g}"/>')
    d.add(f'<path d="{crest}" fill="none" stroke="#fdf6d8" stroke-width="7" stroke-linecap="round" opacity="0.35" transform="translate(0 6)"/>')
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if r.random() < 0.5:
            t = r.uniform(0.2, 0.8)
            x, yy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 14
            d.add(tuft(x, yy, 1.4, col_b))


def tuft(x, y, s=1.0, col="#6f9a48"):
    """A little grass tuft: three curved blades."""
    return (f'<path d="M{x - 6 * s:.0f} {y:.0f} C{x - 6 * s:.0f} {y - 5 * s:.0f} {x - 8 * s:.0f} {y - 9 * s:.0f} {x - 11 * s:.0f} {y - 12 * s:.0f} '
            f'M{x:.0f} {y:.0f} C{x:.0f} {y - 6 * s:.0f} {x + 1 * s:.0f} {y - 12 * s:.0f} {x + 2 * s:.0f} {y - 15 * s:.0f} '
            f'M{x + 5 * s:.0f} {y:.0f} C{x + 6 * s:.0f} {y - 5 * s:.0f} {x + 8 * s:.0f} {y - 8 * s:.0f} {x + 11 * s:.0f} {y - 10 * s:.0f}" '
            f'fill="none" stroke="{col}" stroke-width="{2.2 * s:.1f}" stroke-linecap="round" opacity="0.8"/>')


def pebbles(x, y, s=1.0):
    """Two or three small stones with a soft shadow and a light top."""
    return (f'<ellipse cx="{x + 3 * s:.0f}" cy="{y + 3 * s:.0f}" rx="{14 * s:.0f}" ry="{4 * s:.0f}" fill="rgb(20,40,20)" fill-opacity="0.2"/>'
            f'<ellipse cx="{x - 4 * s:.0f}" cy="{y - 2 * s:.0f}" rx="{9 * s:.0f}" ry="{6 * s:.0f}" fill="#c9bfb0" stroke="#9e9080" stroke-width="{1.5 * s:.1f}"/>'
            f'<ellipse cx="{x + 7 * s:.0f}" cy="{y:.0f}" rx="{6 * s:.0f}" ry="{4 * s:.0f}" fill="#d8d0c2" stroke="#9e9080" stroke-width="{1.5 * s:.1f}"/>'
            f'<ellipse cx="{x - 6 * s:.0f}" cy="{y - 5 * s:.0f}" rx="{4 * s:.0f}" ry="{1.6 * s:.0f}" fill="#f1ebe0"/>')


def ground(d, y, a="#a9cf6c", b="#5e9440", wave=30, blades=("#7fb04c", "#6ea443", "#98c75e")):
    """Layered ground: a gradient field, sunny and shaded patches, grass blades, tufts and a few pebbles."""
    g = d.lin([(0, a), (0.5, "#88b955"), (1, b)])
    d.add(f'<path d="M0 {y} C320 {y - wave} 640 {y - wave} 960 {y + 8} S1600 {y + wave} 1920 {y - 6} L1920 {H} L0 {H} Z" fill="{g}"/>')
    r = d.r
    for _ in range(7):
        cx, cy = r.uniform(0, W), r.uniform(y + 40, H)
        light = r.random() < 0.6
        col = "#fdf2c8" if light else "#2f4a22"
        d.add(f'<path d="{smooth(blob_pts(r, cx, cy, r.uniform(160, 320), r.uniform(30, 60), 10, 0.2))}" fill="{d.rad([(0, col, 0.16 if light else 0.1), (1, col, 0)])}"/>')
    d.add(grass_blades(d.r, 0, W, y, H, 380, list(blades)))
    for _ in range(26):
        x, yy = r.uniform(0, W), r.uniform(y + 30, H - 10)
        if 720 < x < 1880 and yy < 1000:
            continue
        d.add(tuft(x, yy, r.uniform(1.2, 1.9), "#5f8f3e"))
    for _ in range(6):
        x, yy = r.uniform(0, W), r.uniform(y + 60, H - 10)
        if 720 < x < 1880 and yy < 1000:
            continue
        d.add(pebbles(x, yy, r.uniform(1.0, 1.6)))


def frame_trees(d, left=True, right=True, pal=("#4f7d3e", "#66974b", "#86b25c")):
    if left:
        d.add(tree(d, d.r, -20, 1000, 1.8, pal))
    if right:
        d.add(tree(d, d.r, 1960, 980, 1.7, pal))


def flowers(d, n=34, y0=820, dry=None):
    """Wildflowers: five soft petals round a warm centre, on a short stem. [dry] (x, y) -> bool keeps them off water."""
    for _ in range(n):
        x, y = d.r.uniform(0, W), d.r.uniform(y0, 1070)
        if 720 < x < 1880 and y < 1000:
            continue
        if dry and not dry(x, y):
            continue
        col = d.r.choice(["#fbf3e2", "#f3d27a", "#f6b6c4", "#cdb8f0"])
        s = d.r.uniform(0.9, 1.3)
        o = f'<path d="M{x:.0f} {y + 14 * s:.0f} C{x - 2:.0f} {y + 8 * s:.0f} {x + 1:.0f} {y + 4 * s:.0f} {x:.0f} {y:.0f}" fill="none" stroke="#6f9a48" stroke-width="2.5"/>'
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            o += f'<ellipse cx="{x + math.cos(a) * 6 * s:.1f}" cy="{y + math.sin(a) * 6 * s:.1f}" rx="{4.6 * s:.1f}" ry="{3.6 * s:.1f}" fill="{col}" transform="rotate({math.degrees(a):.0f} {x + math.cos(a) * 6 * s:.1f} {y + math.sin(a) * 6 * s:.1f})"/>'
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3 * s:.1f}" fill="#e6a94a"/>'
        d.add(o)


def mountain(d, cx, base, w, h, col=("#b49acb", "#8a72a6"), snow=True):
    """A rounded mountain: soft bulging slopes into a rounded peak (the same footprint as before, so caves and paths
    drawn on it still sit on rock), a shaded right flank, creases, and a two-layer snow cap with a scalloped hem."""
    A, B = (cx - w / 2, base), (cx + w / 2, base)
    P, Q = (cx - w * 0.06, base - h), (cx + w * 0.08, base - h * 0.95)
    def bulge(p0, p1, t, k):
        mx, my = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        m = math.hypot(dx, dy)
        return (mx + dy / m * k, my - dx / m * k)
    pts = [(A[0], base + 60), A, bulge(A, P, 0.35, w * 0.06), bulge(A, P, 0.75, w * 0.045), P, Q,
           bulge(B, Q, 0.75, -w * 0.045), bulge(B, Q, 0.35, -w * 0.06), B, (B[0], base + 60)]
    body = smooth(pts)
    clip = d.clip(body)
    g = d.lin([(0, col[0]), (1, col[1])])
    d.add(f'<path d="{body}" fill="{g}"/>')
    d.add(f'<g clip-path="{clip}">')
    d.add(f'<path d="M{P[0] + w * 0.07:.0f} {base - h * 1.1:.0f} C{cx + w * 0.02:.0f} {base - h * 0.6:.0f} {cx + w * 0.14:.0f} {base - h * 0.3:.0f} {cx + w * 0.1:.0f} {base + 60:.0f} L{B[0] + 40:.0f} {base + 60:.0f} L{B[0] + 40:.0f} {base - h * 1.1:.0f} Z" fill="#2a1e3a" opacity="0.16"/>')
    d.add(f'<path d="M{A[0]:.0f} {base:.0f} C{cx - w * 0.3:.0f} {base - h * 0.3:.0f} {cx - w * 0.18:.0f} {base - h * 0.75:.0f} {P[0]:.0f} {P[1] + h * 0.04:.0f} C{cx - w * 0.16:.0f} {base - h * 0.6:.0f} {cx - w * 0.26:.0f} {base - h * 0.3:.0f} {cx - w * 0.3:.0f} {base:.0f} Z" fill="#ffffff" opacity="0.12"/>')
    for fx, k in ((-0.16, 1), (0.2, -1)):
        x0 = cx + w * fx
        d.add(f'<path d="M{x0:.0f} {base - h * 0.55:.0f} C{x0 - 10 * k:.0f} {base - h * 0.4:.0f} {x0 + 12 * k:.0f} {base - h * 0.25:.0f} {x0 - 4 * k:.0f} {base - h * 0.08:.0f}" fill="none" stroke="#2a1e3a" stroke-width="5" stroke-linecap="round" opacity="0.13"/>')
    if snow:
        y = base - h * 0.7
        def hem(dy, k):
            return (f"M{cx - w * 0.3:.0f} {y + dy:.0f} C{cx - w * 0.22:.0f} {y + dy + h * 0.06:.0f} {cx - w * 0.16:.0f} {y + dy - h * 0.05 * k:.0f} {cx - w * 0.09:.0f} {y + dy + h * 0.05:.0f} "
                    f"S{cx + w * 0.02:.0f} {y + dy - h * 0.06 * k:.0f} {cx + w * 0.08:.0f} {y + dy + h * 0.06:.0f} "
                    f"S{cx + w * 0.2:.0f} {y + dy - h * 0.04:.0f} {cx + w * 0.32:.0f} {y + dy:.0f} L{cx + w * 0.5:.0f} {base - h * 1.2:.0f} L{cx - w * 0.5:.0f} {base - h * 1.2:.0f} Z")
        d.add(f'<path d="{hem(h * 0.04, 1)}" fill="#dfe4f0"/>')
        d.add(f'<path d="{hem(0, 1.2)}" fill="#fbf6ee"/>')
        d.add(f'<path d="M{Q[0]:.0f} {Q[1]:.0f} C{cx + w * 0.06:.0f} {base - h * 0.86:.0f} {cx + w * 0.1:.0f} {y + h * 0.04:.0f} {cx + w * 0.12:.0f} {y + h * 0.08:.0f} L{cx + w * 0.5:.0f} {y:.0f} L{cx + w * 0.5:.0f} {base - h * 1.2:.0f} Z" fill="#dfe4f0" opacity="0.7"/>')
    d.add('</g>')
    d.add(f'<path d="{body}" fill="none" stroke="{col[1]}" stroke-width="5" stroke-linejoin="round" opacity="0.9" filter="none"/>')


def house(d, x, base, w, h, wall="#f2dcb6", roof="#cf6a58", door="#7a4e2e", win=True, lit=False):
    """A cottage: soft shadow on the ground, shaded side wall, a curved roof with eaves, door and window."""
    d.add(ground_shadow(d, x + w / 2 + w * 0.12, base + 4, w * 0.75, 14))
    d.add(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" rx="3" fill="{wall}" stroke="{INK}" stroke-width="4" stroke-opacity="0.55"/>')
    d.add(f'<rect x="{x + w * 0.7}" y="{base - h}" width="{w * 0.3}" height="{h}" fill="#b89a74" opacity="0.28"/>')
    top = base - h - w * 0.55
    d.add(f'<path d="M{x - 14} {base - h + 2} C{x + w * 0.12} {base - h - w * 0.2} {x + w * 0.4} {top + 6} {x + w / 2} {top} '
          f'C{x + w * 0.6} {top + 6} {x + w * 0.88} {base - h - w * 0.2} {x + w + 14} {base - h + 2} C{x + w * 0.6} {base - h + 8} {x + w * 0.4} {base - h + 8} {x - 14} {base - h + 2} Z" '
          f'fill="{roof}" stroke="{INK}" stroke-width="4" stroke-opacity="0.6" stroke-linejoin="round"/>')
    d.add(f'<path d="M{x + w / 2} {top} C{x + w * 0.6} {top + 6} {x + w * 0.88} {base - h - w * 0.2} {x + w + 14} {base - h + 2} L{x + w * 0.66} {base - h + 4} C{x + w * 0.62} {base - h - w * 0.2} {x + w * 0.56} {top + 12} {x + w / 2} {top} Z" fill="#000" opacity="0.12"/>')
    dw = w * 0.24
    d.add(f'<path d="M{x + w * 0.22} {base} v{-h * 0.5} a{dw / 2} {dw / 2} 0 0 1 {dw} 0 v{h * 0.5} Z" fill="{door}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    if win:
        wc = "#ffe08a" if lit else "#bfe3f2"
        d.add(f'<rect x="{x + w * 0.6}" y="{base - h * 0.68}" width="{w * 0.22}" height="{w * 0.22}" rx="4" fill="{wc}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
        if lit:
            d.add(glow(d, x + w * 0.71, base - h * 0.57, 60, "#ffd36a", 0.5))


def path_ribbon(d, pts, wid, col="#e6c98b", edge="#b8975e"):
    """A dirt path: a darker worn edge, the path, a sunlit middle and pebbles along its sides."""
    p = smooth(pts, closed=False)
    d.add(f'<path d="{p}" fill="none" stroke="{edge}" stroke-width="{wid + 10}" stroke-linecap="round"/>')
    d.add(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="{wid}" stroke-linecap="round"/>')
    d.add(f'<path d="{p}" fill="none" stroke="#fff6dc" stroke-width="{wid * 0.35:.0f}" stroke-linecap="round" opacity="0.25"/>')
    r = d.r
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for _ in range(2):
            t = r.uniform(0.1, 0.9)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + r.choice((-1, 1)) * wid * 0.42
            if 720 < x < 1880 and y < 1000:
                continue
            d.add(pebbles(x, y, r.uniform(0.8, 1.3)))


FOAM = "#f3faf4"


def river(d, pts, wid, col="#6fc3e6", hi="#bfeaf7"):
    """A river: earthy bank, a foamy shore line, a deeper edge, the water and soft ripples."""
    p = smooth(pts, closed=False)
    d.add(f'<path d="{p}" fill="none" stroke="#8fa86a" stroke-width="{wid + 26}" stroke-linecap="round" opacity="0.55"/>')
    d.add(f'<path d="{p}" fill="none" stroke="{FOAM}" stroke-width="{wid + 14}" stroke-linecap="round"/>')
    d.add(f'<path d="{p}" fill="none" stroke="#4f8ea6" stroke-width="{wid + 6}" stroke-linecap="round" opacity="0.7"/>')
    d.add(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="{wid}" stroke-linecap="round"/>')
    d.add(f'<path d="{p}" fill="none" stroke="#4f8ea6" stroke-width="{wid * 0.3:.0f}" stroke-linecap="round" opacity="0.15"/>')
    # a few soft ripples scattered on the water (a dashed centre line read as a road marking)
    if wid >= 60:
        r = d.r
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for _ in range(2):
                t = r.uniform(0.15, 0.85)
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + r.uniform(-0.25, 0.25) * wid
                L = r.uniform(26, 44)
                d.add(f'<path d="M{x - L:.0f} {y:.0f} C{x - L * 0.6:.0f} {y - 10:.0f} {x - L * 0.2:.0f} {y - 10:.0f} {x:.0f} {y:.0f} S{x + L * 0.6:.0f} {y + 10:.0f} {x + L:.0f} {y:.0f}" fill="none" stroke="{hi}" stroke-width="4" stroke-linecap="round" opacity="0.7"/>')


def river_toward(d, left, right, col="#6fc3e6", hi="#bfeaf7", horizon=None):
    """A river seen from its bank, flowing from the far hills down to the bottom edge: [left] and [right] are its
    banks from far to near. Bridges can cross it with both ends on dry land. [horizon] cuts its far end flat
    where the ground meets the hills, so it runs off into the distance instead of ending in a round cap.
    The banks get a foamy white edge."""
    shape = smooth(left + list(reversed(right)))
    body = (f'<path d="{shape}" fill="none" stroke="{FOAM}" stroke-width="22" stroke-linejoin="round"/>'
            f'<path d="{shape}" fill="{col}" stroke="#4f8ea6" stroke-width="8" stroke-linejoin="round" stroke-opacity="0.8"/>')
    if horizon is not None:
        d.add(f'<defs><clipPath id="farbank"><rect x="0" y="{horizon}" width="{W}" height="{H}"/></clipPath></defs>')
        body = f'<g clip-path="url(#farbank)">{body}</g>'
    d.add(body)
    r = d.r
    for (lx, ly), (rx, ry) in zip(left, right):
        for _ in range(2):
            t = r.uniform(0.2, 0.8)
            x, y = lx + (rx - lx) * t, (ly + ry) / 2 + r.uniform(-20, 20)
            L = 12 + (y - left[0][1]) * 0.06
            d.add(f'<path d="M{x - L:.0f} {y:.0f} C{x - L * 0.6:.0f} {y - 8:.0f} {x - L * 0.2:.0f} {y - 8:.0f} {x:.0f} {y:.0f} S{x + L * 0.6:.0f} {y + 8:.0f} {x + L:.0f} {y:.0f}" fill="none" stroke="{hi}" stroke-width="4" stroke-linecap="round" opacity="0.75"/>')


def finish(d, v=0.22):
    return d.svg(vignette=v)


# ------------------------------------------------------------------------------ world map
# The map is built from reusable <defs> components in worldmap.py.
from worldmap import scene_world_map  # noqa: E402


# ------------------------------------------------------------------------------ road backdrops
def scene_road(kind):
    d = Doc(910 + len(kind))
    r = d.r
    if kind == "road":
        sky(d, "day", (1500, 220))
        hills(d, 560, "#bcd27a", "#9ab85e", 50, 1)
        hills(d, 660, "#a8cc6a", "#86b055", 40, 2)
        ground(d, 740)
        path_ribbon(d, [(-60, 1020), (400, 900), (900, 800), (1400, 760), (1990, 740)], 150)
        for x in (1100, 1250, 1500):
            house(d, x, 700, 60, 50, "#f2dcb6", "#cf6a58", win=False)
        frame_trees(d)
        flowers(d)
    elif kind == "forest":
        sky(d, "dusk")
        # the forest floor the trees stand on, so their shadows fall on moss, not on the sky
        d.add(f'<path d="M0 600 C400 585 800 610 1200 596 S1700 590 1920 604 L1920 {H} L0 {H} Z" fill="{d.lin([(0, "#6f9a58"), (1, "#4f7a45")])}"/>')
        for i, (cx, s) in enumerate([(100, 1.4), (400, 1.1), (800, 0.9), (1300, 1.0), (1700, 1.3), (1000, 0.7), (600, 0.7)]):
            d.add(pine(cx, 640 + i * 6, s * 2.2, "#4a7f55", "#35634a"))
        ground(d, 740, "#7aa850", "#3f7040")
        path_ribbon(d, [(-60, 1000), (500, 880), (1000, 800), (1500, 770), (1990, 760)], 130, "#c9ac76", "#8f7448")
        for x, y in [(300, 900), (1550, 880), (1700, 960)]:
            d.add(mushroom(d, x, y, 1.0, "#e8604a", "#f6efe0", 0.0))
        for k in range(5):
            x = 760 + k * 120
            d.add(f'<path d="M{x} 0 L{x - 60} 640 L{x + 20} 640 Z" fill="#fff3b0" opacity="0.14"/>')
        d.add(tree(d, r, -20, 1000, 2.1, ("#3f6e3a", "#55873f", "#7aa44f")))
        d.add(tree(d, r, 1960, 990, 2.0, ("#3f6e3a", "#55873f", "#7aa44f")))
        d.add(motes(r, 24, 0, W, 300, 900, "#fff2a0", 2, 4, avoid=(700, 300, 1880, 1000)))
    elif kind == "mountain":
        sky(d, "gloom")
        mountain(d, 1400, 680, 900, 520, ("#a9a0c4", "#7a7098"))
        mountain(d, 500, 700, 800, 420, ("#b8b0d0", "#8a80a8"))
        mountain(d, 1000, 740, 700, 300, ("#9d94b8", "#6f6690"))
        ground(d, 760, "#a8a58a", "#6f7060", 20)
        path_ribbon(d, [(-60, 1020), (300, 930), (800, 850), (1300, 810), (1990, 780)], 120, "#cdbfa0", "#9a8a68")
        for _ in range(26):
            x, y = r.uniform(0, W), r.uniform(790, 1060)
            if 700 < x < 1880 and y < 1000:
                continue
            d.add(pebbles(x, y, r.uniform(1.6, 3.4)))
        d.add(pine(120, 1000, 2.4, "#4a6a58", "#385046"))
        d.add(pine(1820, 980, 2.0, "#4a6a58", "#385046"))
    elif kind == "river":
        sky(d, "day", (1550, 200))
        hills(d, 580, "#bcd27a", "#9ab85e", 50, 1)
        ground(d, 740)
        river(d, [(-60, 900), (500, 820), (1000, 790), (1500, 830), (1990, 790)], 150)
        # stepping stones from the near bank to the far one, smaller as they go away
        for x, y, rx in [(958, 884, 48), (1010, 846, 42), (962, 810, 36), (1006, 778, 32), (966, 748, 28), (1000, 722, 24)]:
            d.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * 0.42:.0f}" fill="#9a9aa4" stroke="{INK}" stroke-width="3" stroke-opacity="0.5"/>')
        d.add(cattails(d.r, 120, 1000, 6) if False else "")
        frame_trees(d)
        bank = [(-60, 900), (500, 820), (1000, 790), (1500, 830), (1990, 790)]

        def dry(x, y):  # the river is 150 wide around its centre line
            for (ax, ay), (bx, by) in zip(bank, bank[1:]):
                if ax <= x <= bx:
                    return abs(y - (ay + (by - ay) * (x - ax) / (bx - ax))) > 105
            return True
        flowers(d, dry=dry)
    else:  # swamp
        sky(d, "gloom")
        for cx, s in [(200, 1.3), (900, 0.9), (1500, 1.2), (1750, 1.0)]:
            d.add(tree(d, r, cx, 700, s * 1.4, ("#4a6a45", "#5f7f4f", "#7a9a5f"), "#4a3a2a"))
        g = d.lin([(0, "#6e8a55"), (1, "#3f5a40")])
        d.add(f'<path d="M0 720 Q480 700 960 730 Q1440 750 1920 710 L1920 {H} L0 {H} Z" fill="{g}"/>')
        for _ in range(6):
            x, y = r.uniform(200, 1700), r.uniform(800, 1040)
            prx, pry = r.uniform(120, 240), r.uniform(30, 50)
            d.add(f'<path d="{smooth(blob_pts(r, x, y, prx + 16, pry + 10, 12, 0.1))}" fill="#7a9a5e" opacity="0.7"/>'
                  f'<path d="{smooth(blob_pts(r, x, y, prx + 5, pry + 4, 12, 0.08))}" fill="#e8f4e8" opacity="0.6"/>'
                  f'<path d="{smooth(blob_pts(r, x, y, prx, pry, 12, 0.08))}" fill="{d.rad([(0, "#7fae98"), (1, "#5f8f78")])}"/>'
                  f'<path d="M{x - prx * 0.4:.0f} {y - 4:.0f} C{x - prx * 0.2:.0f} {y - 12:.0f} {x + prx * 0.1:.0f} {y - 12:.0f} {x + prx * 0.3:.0f} {y - 4:.0f}" fill="none" stroke="#cfe8dc" stroke-width="4" stroke-linecap="round" opacity="0.7"/>')
            d.add(lily_pad(d, x - 40, y, 22, False))
        for x in (100, 400, 1300, 1800):
            d.add(cattails(r, x, 1000, 5))
        d.add(motes(r, 22, 0, W, 400, 950, "#d8f8a8", 2, 4, avoid=(700, 300, 1880, 1000)))
        d.add(f'<rect width="{W}" height="{H}" fill="#cfe8c0" opacity="0.10"/>')
    return finish(d)


# ------------------------------------------------------------------------------ places
def scene_meadow():
    d = Doc(920); r = d.r
    sky(d, "day", (400, 220))
    hills(d, 520, "#c4dc84", "#a2c468", 50, 1)
    hills(d, 640, "#b0d070", "#8fb85a", 40, 2)
    ground(d, 740)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(780, 1070)
        if 720 < x < 1880 and y < 1000:
            continue
        col = r.choice(["#ff9fb8", "#ffd36a", "#c7a6ff", "#ffffff"])
        d.add(f'<path d="M{x:.0f} {y + 28:.0f} v-26" stroke="#5f9a45" stroke-width="4"/><circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{col}" stroke="{INK}" stroke-width="2" stroke-opacity="0.4"/><circle cx="{x:.0f}" cy="{y:.0f}" r="3.5" fill="#e09a2a"/>')
    for bx, by in [(1200, 360), (1500, 300), (1700, 420)]:
        d.add(f'<ellipse cx="{bx}" cy="{by}" rx="12" ry="8" fill="#ffd23a" stroke="{INK}" stroke-width="2"/><path d="M{bx - 8} {by - 6} q-6 -14 6 -12 M{bx + 4} {by - 8} q6 -14 -4 -12" stroke="#cfe9f5" stroke-width="5" fill="none"/>')
    d.add(tree(d, r, 1960, 980, 1.9)); d.add(tree(d, r, -30, 990, 1.6))
    d.add(motes(r, 14, 0, W, 300, 900, "#fff2a0", 2, 4, avoid=(700, 300, 1880, 1000)))
    return finish(d)


def scene_fairy_ring():
    d = Doc(921); r = d.r
    sky(d, "night")
    for i, cx in enumerate([80, 380, 1500, 1820, 900]):
        d.add(pine(cx, 640 + i * 5, 2.2 + (i % 2) * 0.3, "#2f5a5a", "#234848"))
    ground(d, 760, "#4f8a68", "#2f5a48")
    d.add(glow(d, 1300, 800, 520, "#9ffff0", 0.28, ry=160))
    for k in range(14):
        a = 2 * math.pi * k / 14
        d.add(mushroom(d, 1300 + math.cos(a) * 330, 830 + math.sin(a) * 90, 1.0 + math.sin(a) * 0.15, "#7ff0e0", "#d8f0ee", 0.45))
    for x, y, s in [(220, 960, 1.6), (520, 1020, 1.2), (1700, 1010, 1.4)]:
        d.add(mushroom(d, x, y, s, "#ff9fd6", "#f6e8f0", 0.4))
    d.add(motes(r, 40, 0, W, 300, 1000, "#d8fff0", 2, 5, avoid=(700, 300, 1880, 1000)))
    return finish(d, 0.35)


def scene_mossbrook():
    d = Doc(922); r = d.r
    sky(d, "day", (360, 220))
    hills(d, 560, "#bcd27a", "#9ab85e", 50, 1)
    ground(d, 740)
    river(d, [(-60, 990), (500, 930), (1000, 960), (1500, 1000), (1990, 980)], 90)
    for x, h, c in [(1000, 110, "#f2dcb6"), (1190, 130, "#efd0a8"), (1380, 100, "#f6e6c4"), (1560, 125, "#f2dcb6"), (1740, 95, "#efd0a8")]:
        house(d, x, 770 + (x % 3) * 10, 110, h, c, r.choice(["#cf6a58", "#7aa04a", "#c4883a"]), lit=False)
    path_ribbon(d, [(560, 1100), (600, 1000), (1000, 860), (1400, 820), (1900, 800)], 80)
    # a little wooden footbridge carries the road over the brook
    d.add(f'<path d="M540 990 Q600 950 660 900 L700 930 Q640 985 580 1030 Z" fill="#b07a46" stroke="{INK}" stroke-width="4" stroke-opacity="0.55"/>')
    for k in range(1, 6):
        t = k / 6
        d.add(f'<path d="M{540 + 120 * t:.0f} {990 - 90 * t:.0f} L{580 + 120 * t:.0f} {1030 - 100 * t:.0f}" stroke="#7a4e2a" stroke-width="3" opacity="0.7"/>')
    for x0, y0 in [(540, 990), (580, 1030)]:
        d.add(f'<path d="M{x0} {y0} v-40 M{x0 + 60} {y0 - 50} v-40 M{x0 + 120} {y0 - 90} v-40 M{x0} {y0 - 36} Q{x0 + 60} {y0 - 96} {x0 + 120} {y0 - 126}" fill="none" stroke="#8a5a32" stroke-width="7" stroke-linecap="round"/>')
    frame_trees(d); flowers(d)
    return finish(d)


def scene_old_bridge():
    d = Doc(923); r = d.r
    sky(d, "day", (1500, 200))
    hills(d, 600, "#bcd27a", "#9ab85e", 50, 1)
    ground(d, 660)
    left = [(925, 600), (900, 670), (860, 720), (800, 820), (700, 950), (540, 1100)]
    right = [(995, 600), (1020, 670), (1060, 720), (1120, 820), (1220, 950), (1380, 1100)]
    river_toward(d, left, right, horizon=668)
    # the far end of the river bends away into the grass instead of stopping at a cut
    d.add(f'<ellipse cx="960" cy="672" rx="110" ry="16" fill="#a9cf6c" filter="{d.blur(7)}"/>')
    d.add(f'<path d="M905 676 C930 664 990 664 1015 676" fill="none" stroke="#f3faf4" stroke-width="4" stroke-linecap="round" opacity="0.7"/>')
    # the arch: its feet stand on the grass either side of the water
    span = "M560 830 Q960 640 1360 830 L1360 880 L1230 880 Q960 730 690 880 L560 880 Z"
    d.add(f'<defs><clipPath id="span"><path d="{span}"/></clipPath></defs>')
    d.add(f'<ellipse cx="960" cy="886" rx="250" ry="14" fill="rgb(20,40,20)" fill-opacity="0.2" filter="{d.blur(5)}"/>')
    d.add(f'<path d="{span}" fill="#b8b2a0"/>')
    d.add('<g clip-path="url(#span)">' + stone_blocks(r, 560, 700, 1360, 880, 70, 34, "#b8b2a0", "#d2ccba", "#8f8a78", 0.5) + '</g>')
    d.add(f'<path d="{span}" fill="none" stroke="{INK}" stroke-width="5" stroke-opacity="0.55"/>')
    for x in range(620, 1320, 80):
        t = (x - 560) / 800
        y = (1 - t) ** 2 * 830 + 2 * (1 - t) * t * 640 + t * t * 830
        d.add(f'<ellipse cx="{x}" cy="{y + 4:.0f}" rx="24" ry="10" fill="#6f9a45" opacity="0.8"/>')
    for x in (580, 1300):
        d.add(f'<rect x="{x}" y="740" width="40" height="140" fill="#a8a290" stroke="{INK}" stroke-width="4" stroke-opacity="0.5"/>')
    # the arch's reflection in the water under it
    d.add(f'<path d="M770 900 Q960 990 1150 900" fill="none" stroke="#9ad2ea" stroke-width="8" opacity="0.6"/>')
    d.add(cattails(r, 520, 1010, 5)); d.add(cattails(r, 1420, 1020, 5))
    frame_trees(d)

    def dry(x, y):  # outside the banks, with a little room for the flower
        for (ax, ay), (bx, by), (cx, cy), (ex, ey) in zip(left, left[1:], right, right[1:]):
            if ay <= y <= by:
                t = (y - ay) / (by - ay)
                return not (ax + (bx - ax) * t - 30 < x < cx + (ex - cx) * t + 30)
        return True
    flowers(d, 20, 900, dry)
    return finish(d)


def scene_sunken_crypt():
    d = Doc(924); r = d.r
    sky(d, "gloom")
    hills(d, 560, "#8a9a88", "#6a7a70", 50, 1)
    ground(d, 740, "#7a8a68", "#4a5a48")
    # stone entrance in a mound
    d.add(ground_shadow(d, 1520, 790, 440, 26))
    d.add(f'<path d="M1090 790 C1180 640 1320 548 1500 540 S1820 640 1910 790 Z" fill="{d.lin([(0, "#7a8a6a"), (1, "#5a6a52")])}"/>')
    d.add(f'<path d="M1090 790 C1180 640 1320 548 1500 540 S1820 640 1910 790" fill="none" stroke="#4a5844" stroke-width="5" stroke-linecap="round"/>')
    d.add(f'<path d="M1180 690 C1260 610 1380 560 1500 556" fill="none" stroke="#a8bc86" stroke-width="12" stroke-linecap="round" opacity="0.6"/>')
    for bx, by, bw, bh in [(1200, 740, 110, 70), (1330, 640, 120, 70), (1690, 650, 130, 74), (1800, 740, 110, 66), (1510, 600, 150, 60)]:
        d.add(f'<path d="{smooth(blob_pts(r, bx, by, bw / 2, bh / 2, 9, 0.12))}" fill="#a6a294" stroke="#6e6a5e" stroke-width="3"/>'
              f'<path d="M{bx - bw * 0.3:.0f} {by - bh * 0.2:.0f} C{bx - bw * 0.1:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.15:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.3:.0f} {by - bh * 0.28:.0f}" fill="none" stroke="#d6d2c4" stroke-width="5" stroke-linecap="round"/>'
              f'<path d="M{bx - bw * 0.4:.0f} {by - bh * 0.1:.0f} C{bx - bw * 0.2:.0f} {by - bh * 0.5:.0f} {bx + bw * 0.2:.0f} {by - bh * 0.55:.0f} {bx + bw * 0.1:.0f} {by - bh * 0.4:.0f}" fill="none" stroke="#8fae62" stroke-width="9" stroke-linecap="round" opacity="0.7"/>')
    d.add(f'<path d="{arch_path(1360, 1640, 700, 780)}" fill="#1f2230" stroke="#4a4a5a" stroke-width="10"/>')
    d.add(f'<path d="{arch_path(1360, 1640, 700, 780)}" fill="none" stroke="#c8c4b6" stroke-width="3" opacity="0.6"/>')
    d.add(glow(d, 1500, 740, 180, "#7fffd8", 0.35))
    d.add(f'<path d="M1330 800 C1400 780 1600 780 1670 800 L1660 930 C1580 944 1420 944 1340 930 Z" fill="#2a2a34" opacity="0.55"/>')
    for k in range(5):
        x0, x1, y0 = 1340 + k * 15, 1660 - k * 15, 800 + k * 26
        d.add(f'<path d="M{x0} {y0 + 4} C{x0} {y0 - 2} {x0 + 6} {y0} {x0 + 14} {y0} L{x1 - 14} {y0} C{x1 - 6} {y0} {x1} {y0 - 2} {x1} {y0 + 4} L{x1} {y0 + 22} C{x1 - 100} {y0 + 28} {x0 + 100} {y0 + 28} {x0} {y0 + 22} Z" fill="#9a9ea8" stroke="#5e6270" stroke-width="3"/>'
              f'<path d="M{x0 + 16} {y0 + 3} H{x1 - 16}" stroke="#cfd2da" stroke-width="3" stroke-linecap="round" opacity="0.7"/>'
              f'<path d="M{x0 + 4} {y0 + 24} C{x0 + 100} {y0 + 32} {x1 - 100} {y0 + 32} {x1 - 4} {y0 + 24}" fill="none" stroke="#2a2a34" stroke-width="5" opacity="0.35"/>')
    for x, y in [(1100, 800), (1700, 810), (1860, 820)]:
        d.add(f'<path d="M{x} {y + 50} v-56 a22 22 0 0 1 44 0 v56 Z" fill="#a8aab8" stroke="{INK}" stroke-width="4" stroke-opacity="0.55"/><path d="M{x + 22} {y - 30} v30 M{x + 10} {y - 14} h24" stroke="#6f7284" stroke-width="5"/>')
    d.add(pine(120, 1000, 2.2, "#3a5a4a", "#2a4a3a")); d.add(motes(r, 18, 0, W, 400, 950, "#c8fff0", 2, 4, avoid=(700, 300, 1880, 1000)))
    return finish(d, 0.35)


def scene_hermit_hill():
    d = Doc(925); r = d.r
    sky(d, "day", (400, 200))
    hills(d, 640, "#bcd27a", "#9ab85e", 40, 1)
    d.add(f'<path d="M900 1000 Q1300 400 1700 460 Q1900 520 1990 1000 Z" fill="{d.lin([(0, "#a8d070"), (1, "#7fae52")])}" stroke="{INK}" stroke-width="4" stroke-opacity="0.3"/>')
    d.add(f'<circle cx="1480" cy="760" r="70" fill="#7a4e2e" stroke="{INK}" stroke-width="6"/><circle cx="1480" cy="760" r="52" fill="#a8693c"/><circle cx="1500" cy="765" r="7" fill="#f6d36a"/>')
    d.add(f'<path d="M1585 560 v-60 h26 v60 Z" fill="#8a7a6a" stroke="{INK}" stroke-width="3"/>')
    for k in range(4):
        d.add(f'<circle cx="{1600 - k * 6}" cy="{480 - k * 40}" r="{14 + k * 5}" fill="#fff" opacity="{0.8 - k * 0.15:.2f}"/>')
    ground(d, 900, "#a9cf6c", "#5e9440", 10)
    # the path runs from the round door down the hill and out across the meadow to the viewer
    path_ribbon(d, [(1470, 852), (1400, 890), (1250, 960), (1120, 1120)], 56)
    for x in (200, 440, 640):
        d.add(f'<path d="M{x} 1000 q-6 -90 10 -160" stroke="#5f9a45" stroke-width="5" fill="none"/>')
        d.add(f'<circle cx="{x + 10}" cy="836" r="22" fill="#ffffff" opacity="0.75" stroke="#d8d8c8" stroke-width="2"/><circle cx="{x + 10}" cy="836" r="5" fill="#c8b880"/>')
    d.add(f'<path d="M1690 470 l-26 70 M1690 470 l26 70 M1690 470 v74" stroke="#6b4a32" stroke-width="7" stroke-linecap="round"/>')
    d.add(f'<g transform="rotate(-28 1690 466)"><rect x="1630" y="452" width="120" height="28" rx="8" fill="#c8963a" stroke="{INK}" stroke-width="4"/><rect x="1740" y="446" width="22" height="40" rx="6" fill="#8a5a2a" stroke="{INK}" stroke-width="4"/></g>')
    d.add(tree(d, r, -20, 1000, 1.8)); flowers(d, 20, 900)
    return finish(d)


def scene_pennywhistle():
    d = Doc(926); r = d.r
    sky(d, "day", (420, 220))
    hills(d, 580, "#bcd27a", "#9ab85e", 50, 1)
    ground(d, 760, "#c8d890", "#8fb060", 14)
    path_ribbon(d, [(-60, 1000), (700, 900), (1300, 860), (1990, 840)], 160, "#e6d3a8", "#b8a070")
    cols = ["#e2574c", "#4fa3d9", "#ffcf4a", "#7fcf6a"]
    for i, x in enumerate([980, 1220, 1460, 1700]):
        d.add(f'<rect x="{x}" y="660" width="170" height="120" fill="#e9d2a8" stroke="{INK}" stroke-width="4" stroke-opacity="0.5"/>')
        for k in range(6):
            c = cols[i % 4] if k % 2 == 0 else "#fff3dc"
            d.add(f'<path d="M{x - 10 + k * 32} 640 h32 l-6 54 h-20 Z" fill="{c}" stroke="{INK}" stroke-width="2" stroke-opacity="0.4"/>')
        d.add(f'<rect x="{x + 20}" y="720" width="130" height="60" fill="#8a5a33" stroke="{INK}" stroke-width="3" stroke-opacity="0.5"/>')
        d.add(apple(x + 40, 715) + apple(x + 80, 712, 1.0, "#f2b43a") + apple(x + 120, 715))
    for x in (900, 1900):
        d.add(f'<rect x="{x - 9}" y="500" width="18" height="300" rx="6" fill="#8a5a32" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/><circle cx="{x}" cy="498" r="13" fill="#ffd34d" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    rope = lambda t: (900 + 1000 * t, 520 + 90 * 4 * t * (1 - t))
    d.add(f'<path d="M900 520 Q1400 700 1900 520" fill="none" stroke="#6b4a32" stroke-width="4"/>')
    for k in range(1, 16):
        fx, fy = rope(k / 16)
        d.add(f'<path d="M{fx - 15:.0f} {fy - 2:.0f} l15 34 l15 -34 Z" fill="{cols[k % 4]}" stroke="{INK}" stroke-width="2" stroke-opacity="0.4"/>')
    # Zig's sign (a picture of a wheel and a star) by the road
    d.add(f'<path d="M640 900 v-150" stroke="#7a4e2a" stroke-width="14" stroke-linecap="round"/><rect x="560" y="700" width="160" height="80" rx="10" fill="#e9d2a8" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>')
    d.add(f'<circle cx="610" cy="740" r="24" fill="none" stroke="#8a5a32" stroke-width="6"/><path d="M610 716 v48 M586 740 h48" stroke="#8a5a32" stroke-width="4"/>')
    d.add(f'<path d="M674 718 l6 14 l15 1 l-11 10 l4 15 l-14 -8 l-14 8 l4 -15 l-11 -10 l15 -1 Z" fill="#ffd34d" stroke="{INK}" stroke-width="2" stroke-opacity="0.6"/>')
    d.add(barrel(120, 960, 120, 150)); d.add(crate(300, 1000, 120, 100))
    frame_trees(d, left=False)
    return finish(d)


def scene_gloomwood_mine():
    d = Doc(927); r = d.r
    sky(d, "gloom")
    mountain(d, 1300, 800, 1400, 600, ("#9a90ac", "#6f6684"), snow=False)
    ground(d, 790, "#8a8a6a", "#5a5a48", 20)
    d.add(f'<path d="M1180 810 L1180 660 C1180 590 1420 590 1420 660 L1420 810 Z" fill="#1c1a24" stroke="#6b4a32" stroke-width="16"/>')
    d.add(f'<path d="M1160 810 L1160 650 C1160 566 1440 566 1440 650 L1440 810" fill="none" stroke="#7a5230" stroke-width="22" stroke-linecap="round"/>')
    d.add(f'<path d="M1168 640 C1200 586 1400 586 1432 640" fill="none" stroke="#a87a4a" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')
    for bx, by, bw, bh in [(980, 700, 130, 80), (1620, 660, 150, 90), (1760, 560, 110, 70), (860, 640, 90, 60)]:
        d.add(f'<path d="{smooth(blob_pts(r, bx, by, bw / 2, bh / 2, 9, 0.12))}" fill="#8a8098" stroke="#5e5670" stroke-width="3"/>'
              f'<path d="M{bx - bw * 0.3:.0f} {by - bh * 0.2:.0f} C{bx - bw * 0.1:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.15:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.3:.0f} {by - bh * 0.28:.0f}" fill="none" stroke="#b8b0c6" stroke-width="5" stroke-linecap="round"/>')
    d.add(lantern(d, 1500, 560, 640, 0.9))
    d.add(glow(d, 1300, 740, 140, "#ffd27a", 0.4))
    for x, y in [(1305, 770), (1215, 790)]:
        d.add(f'<path d="M{x - 40} {y + 30} h110" stroke="#5a4a3a" stroke-width="6"/>')
    # the cart track comes out of the mine towards the viewer, its rails closing together into the dark
    (la, lb), (ra, rb), y0, y1 = (1270, 640), (1330, 980), 812, 1090
    for k in range(9):
        t = (k / 8) ** 1.4
        y = y0 + (y1 - y0) * t
        d.add(f'<path d="M{la + (lb - la) * t - 14 - 20 * t:.0f} {y:.0f} H{ra + (rb - ra) * t + 14 + 20 * t:.0f}" stroke="#5a4636" stroke-width="{6 + 12 * t:.0f}" stroke-linecap="round"/>')
    d.add(f'<path d="M{la} {y0} L{lb} {y1} M{ra} {y0} L{rb} {y1}" stroke="#a89a82" stroke-width="10" stroke-linecap="round"/>')
    # the mine cart, standing on the rails
    t = 0.55; cl, cr, cy = la + (lb - la) * t, ra + (rb - ra) * t, y0 + (y1 - y0) * t
    d.add(ground_shadow(d, (cl + cr) / 2 + 20, cy + 18, (cr - cl) / 2 + 60, 16))
    d.add(f'<path d="M{cl - 24:.0f} {cy - 70:.0f} H{cr + 24:.0f} L{cr:.0f} {cy - 8:.0f} H{cl:.0f} Z" fill="#6a5a4a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    d.add(f'<path d="M{cl - 24:.0f} {cy - 70:.0f} H{cr + 24:.0f}" stroke="#4a3a2e" stroke-width="10" stroke-linecap="round"/>')
    for x in (cl + 16, cr - 16):
        d.add(f'<circle cx="{x:.0f}" cy="{cy:.0f}" r="20" fill="#4a4a54" stroke="{INK}" stroke-width="4"/><circle cx="{x:.0f}" cy="{cy:.0f}" r="6" fill="#8a8a94"/>')
    for x in (1500, 1600, 1760):
        d.add(crystal_cluster(d, r, x, 800, 0.5, [("#9fe0ff", "#e8f8ff", "#4a7aa8")], n=3, spread=40, glow_op=0.3) if False else "")
    d.add(pine(120, 1000, 2.0, "#4a6a58", "#385046"))
    return finish(d, 0.32)


def scene_spider_caves():
    d = Doc(928); r = d.r
    sky(d, "gloom")
    d.add(f'<path d="M1000 800 C1080 560 1300 360 1560 340 S1900 520 1990 800 Z" fill="{d.lin([(0, "#6a6080"), (1, "#4a4260")])}"/>')
    d.add(f'<path d="M1000 800 C1080 560 1300 360 1560 340 S1900 520 1990 800" fill="none" stroke="#3a3450" stroke-width="5" stroke-linecap="round"/>')
    for bx, by, bw, bh in [(1150, 600, 160, 110), (1330, 430, 170, 100), (1560, 390, 200, 90), (1790, 460, 180, 110), (1900, 650, 150, 120)]:
        d.add(f'<path d="{smooth(blob_pts(r, bx, by, bw / 2, bh / 2, 9, 0.12))}" fill="#5e5674" stroke="#3a3450" stroke-width="3"/>'
              f'<path d="M{bx - bw * 0.3:.0f} {by - bh * 0.2:.0f} C{bx - bw * 0.1:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.15:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.3:.0f} {by - bh * 0.28:.0f}" fill="none" stroke="#8a82a4" stroke-width="5" stroke-linecap="round"/>')
    d.add(f'<path d="M1240 420 C1350 350 1480 330 1600 340 S1800 380 1860 430" fill="none" stroke="#6f8a58" stroke-width="20" stroke-linecap="round" opacity="0.7"/>')
    d.add(f'<path d="M1280 800 C1280 660 1400 548 1560 540 S1820 640 1820 800 Z" fill="#17141f" stroke="#2a2438" stroke-width="12"/>')
    d.add(f'<path d="M1290 760 C1300 640 1410 556 1560 550 S1800 630 1812 760" fill="none" stroke="#9a92b4" stroke-width="4" stroke-linecap="round" opacity="0.6"/>')

    ground(d, 790, "#6f7a58", "#434a38", 14)
    d.add(ground_shadow(d, 1520, 800, 520, 22))
    for k in range(9):
        ex = 1280 + k * 66
        d.add(f'<path d="M1560 540 Q{(1560 + ex) / 2 + (k - 4) * 6:.0f} {680 - abs(k - 4) * 6} {ex} 800" fill="none" stroke="#f4f4ff" stroke-width="2" opacity="0.75"/>')
    for rr in (60, 120, 190, 260):
        d.add(f'<path d="M{1560 - rr * 1.0} {800 - rr * 0.1} Q1560 {540 + rr * 0.3} {1560 + rr} {800 - rr * 0.1}" fill="none" stroke="#f4f4ff" stroke-width="2" opacity="0.6"/>')
    d.add(f'<path d="M1500 0 V420" stroke="#f4f4ff" stroke-width="2"/><ellipse cx="1500" cy="440" rx="22" ry="26" fill="#5a4a7a" stroke="#3a2e52" stroke-width="3"/>'
          f'<circle cx="1500" cy="414" r="15" fill="#6a5a8a" stroke="#3a2e52" stroke-width="3"/><circle cx="1494" cy="412" r="4" fill="#fff"/><circle cx="1506" cy="412" r="4" fill="#fff"/>'
          f'<circle cx="1494" cy="413" r="2" fill="#2a2030"/><circle cx="1506" cy="413" r="2" fill="#2a2030"/>'
          + "".join(f'<path d="M{1500 + sgn * 18} {430 + k * 8} C{1500 + sgn * 32} {420 + k * 8} {1500 + sgn * 38} {436 + k * 10} {1500 + sgn * 44} {446 + k * 12}" fill="none" stroke="#3a2e52" stroke-width="3" stroke-linecap="round"/>' for sgn in (-1, 1) for k in range(3)))
    d.add(motes(r, 16, 0, W, 300, 950, "#e8e8ff", 2, 3, avoid=(700, 300, 1880, 1000)))
    d.add(pine(100, 1000, 2.3, "#3f5a4a", "#2f483a"))
    return finish(d, 0.35)


def scene_lantern_hollow():
    d = Doc(929); r = d.r
    sky(d, "dusk")
    hills(d, 560, "#9a8ab8", "#7a6a98", 50, 1)
    ground(d, 750, "#88a860", "#4f7040", 14)
    path_ribbon(d, [(-60, 1000), (600, 900), (1200, 840), (1990, 820)], 150, "#d8bd8a", "#a88c5a")
    for x, h in [(1000, 130), (1230, 150), (1480, 120), (1700, 140)]:
        house(d, x, 790, 130, h, r.choice(["#f2dcb6", "#e4cfa6"]), r.choice(["#8a5a9a", "#5a7aa0", "#b46a58"]), lit=True)
    posts = [(300, 800), (1180, 800), (1900, 800)]
    for x, base in posts:
        d.add(f'<rect x="{x - 10}" y="300" width="20" height="{base - 300}" rx="6" fill="#6b4a32" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/><circle cx="{x}" cy="298" r="14" fill="#ffd77a" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    for (x0, _), (x1, _) in zip(posts, posts[1:]):
        sag = 150
        d.add(f'<path d="M{x0} 320 Q{(x0 + x1) / 2} {320 + 2 * sag} {x1} 320" fill="none" stroke="#6b4a32" stroke-width="3"/>')
        for k in range(1, 6):
            t = k / 6
            x, y = x0 + (x1 - x0) * t, 320 + 4 * sag * t * (1 - t)
            col = r.choice(["#ffd77a", "#ffb08a", "#9fe0ff", "#ffe9a0"])
            d.add(f'<path d="M{x:.0f} {y:.0f} v14" stroke="#6b4a32" stroke-width="3"/>')
            d.add(glow(d, x, y + 34, 80, col, 0.45) + f'<path d="M{x - 16:.0f} {y + 14:.0f} h32 l-6 38 h-20 Z" fill="{col}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    # lanterns floating up into the evening sky for the Festival of Lights
    for x, y in [(520, 170), (760, 110), (1480, 140), (1700, 210)]:
        d.add(glow(d, x, y, 50, "#ffd77a", 0.4) + f'<path d="M{x - 12} {y - 14} h24 l-4 28 h-16 Z" fill="#ffe2a0" stroke="{INK}" stroke-width="2" stroke-opacity="0.5"/>')
    d.add(tree(d, r, -20, 1000, 1.7, ("#4f6a6a", "#5f8a7a", "#7aa88a")))
    return finish(d, 0.28)


def scene_whispering_falls():
    d = Doc(930); r = d.r
    sky(d, "day", (400, 180))
    # a rounded, mossy rock cliff built from soft boulders, lit from the left
    cliff = smooth([(1100, 800), (1110, 520), (1150, 300), (1220, 150), (1360, 96), (1500, 80), (1660, 92), (1800, 150), (1880, 320), (1920, 560), (1930, 800)])
    d.add(f'<path d="{cliff}" fill="{d.lin([(0, "#a9a4a0"), (1, "#7c7672")])}" stroke="#6a625e" stroke-width="5"/>')
    for bx, by, bw, bh in [(1210, 300, 150, 120), (1180, 520, 170, 150), (1700, 260, 170, 130), (1760, 500, 180, 160), (1300, 180, 120, 80), (1660, 140, 130, 80)]:
        d.add(f'<path d="{smooth(blob_pts(r, bx, by, bw / 2, bh / 2, 9, 0.12))}" fill="#9a9490" stroke="#6a625e" stroke-width="3" opacity="0.85"/>')
        d.add(f'<path d="M{bx - bw * 0.35:.0f} {by - bh * 0.15:.0f} C{bx - bw * 0.2:.0f} {by - bh * 0.42:.0f} {bx + bw * 0.1:.0f} {by - bh * 0.45:.0f} {bx + bw * 0.25:.0f} {by - bh * 0.35:.0f}" fill="none" stroke="#c8c2bc" stroke-width="6" stroke-linecap="round" opacity="0.7"/>')
    d.add(f'<path d="M1150 300 C1260 220 1400 150 1500 140 S1760 170 1840 230" fill="none" stroke="#8fae62" stroke-width="22" stroke-linecap="round" opacity="0.75"/>')
    for k in range(9):
        vx = 1180 + k * 80
        d.add(f'<path d="M{vx} {200 + (k % 3) * 20} C{vx - 10} {260} {vx + 12} {320} {vx - 4} {380 + (k % 2) * 40}" fill="none" stroke="#6f9a4c" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')
    g = d.lin([(0, "#e8f8ff"), (1, "#9fd8f0")])
    d.add(f'<path d="M1420 100 L1560 100 Q1600 420 1620 760 L1380 760 Q1400 420 1420 100 Z" fill="{g}" stroke="#7ab8d8" stroke-width="5"/>')
    for k in range(6):
        d.add(f'<path d="M{1440 + k * 22} 130 Q{1450 + k * 24} 420 {1420 + k * 36} 740" stroke="#fff" stroke-width="4" fill="none" opacity="0.8"/>')
    d.add(glow(d, 1500, 760, 220, "#ffffff", 0.7, ry=60))
    ground(d, 790, "#8fc060", "#4f8a45", 10)
    # the fall keeps going over the grass bank and spills into the pool
    d.add(f'<path d="M1380 750 L1620 750 Q1640 800 1660 850 L1340 850 Q1360 800 1380 750 Z" fill="#9fd8f0"/>')
    pool = blob_pts(r, 1500, 880, 420, 90, 12, 0.08)
    d.add(f'<path d="{smooth(pool)}" fill="#3f8fb8"/>')
    d.add(f'<path d="{smooth([(x * 0.95 + 75, y * 0.92 + 70) for x, y in pool])}" fill="#7acbe8"/>')
    for x, y, rx in [(1250, 900, 36), (1740, 880, 30), (1500, 960, 40)]:
        d.add(lily_pad(d, x, y, rx, False))
    # white foam where the fall lands
    for k in range(7):
        d.add(f'<ellipse cx="{1370 + k * 43}" cy="{846 + (k % 2) * 8}" rx="{34 - (k % 3) * 5}" ry="14" fill="#ffffff" opacity="0.85"/>')
    d.add(f'<path d="M1500 770 q-40 -50 -10 -100" stroke="#fff" stroke-width="3" fill="none" opacity="0.6"/>')
    d.add(tree(d, r, -20, 1000, 1.8)); flowers(d, 22, 900)
    return finish(d)


def scene_fishers_dock():
    d = Doc(931); r = d.r
    sky(d, "dusk", (420, 480))
    sea = d.lin([(0, "#7ac4e8"), (1, "#3f86b0")])
    d.add(f'<rect x="0" y="560" width="{W}" height="{H - 560}" fill="{sea}"/>')
    for k in range(18):
        x, y = r.uniform(0, W), r.uniform(600, 1050)
        d.add(f'<path d="M{x:.0f} {y:.0f} q18 -10 36 0 q18 10 36 0" stroke="#d6f0fa" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.7"/>')
    d.add(glow(d, 420, 600, 600, "#ffe2a0", 0.4, ry=70))
    d.add(f'<path d="M0 600 L{W} 600" stroke="#fff" stroke-width="3" opacity="0.4"/>')
    # dock planks
    d.add(f'<path d="M-40 1080 L360 760 L1900 760 L1990 1080 Z" fill="#b8854a" stroke="{INK}" stroke-width="5" stroke-opacity="0.55"/>')
    for k in range(9):
        t = k / 9
        d.add(f'<path d="M{-40 + 400 * t} {1080 - 320 * t} L{1990 - 90 * (1 - t)} {1080 - 320 * t}" stroke="#7a4e2a" stroke-width="3" opacity="0.6"/>')
    for x in (560, 960, 1360, 1760):
        d.add(f'<rect x="{x}" y="700" width="26" height="130" fill="#7a4e2a" stroke="{INK}" stroke-width="3" stroke-opacity="0.5"/>')
    # boat
    d.add(f'<path d="M1150 640 Q1400 700 1650 640 L1580 700 Q1400 730 1240 700 Z" fill="#c4473f" stroke="{INK}" stroke-width="4"/>')
    d.add(f'<path d="M1400 640 V400 M1400 420 L1560 600 H1400 Z" stroke="{INK}" stroke-width="4" fill="#fbe9cf"/>')
    d.add(barrel(1740, 980, 110, 140)); d.add(crate(1580, 1000, 110, 90))
    d.add(f'<path d="M300 0 V300" stroke="{INK}" stroke-width="3" opacity="0"/>')
    for x, y in [(160, 700), (260, 660)]:
        d.add(f'<path d="M{x} {y} q18 -22 36 -6 q18 -18 36 6" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>')
    return finish(d)


def scene_windy_pass():
    d = Doc(932); r = d.r
    sky(d, "storm")
    mountain(d, 300, 820, 900, 640, ("#a09ab8", "#6f6890"))
    mountain(d, 1650, 820, 1000, 700, ("#9a94b2", "#68608a"))
    ground(d, 800, "#a8a58a", "#6f7060", 10)
    d.add(f'<path d="M420 1090 C640 980 860 900 930 806 L990 806 C960 900 840 1000 760 1090 Z" fill="#cdbfa0" stroke="#9a8a68" stroke-width="6" stroke-linejoin="round"/>')
    # a golden scale glinting by the road: the dragon of Dragon's Peak flew over here
    d.add(glow(d, 1080, 960, 50, "#ffe08a", 0.6) + f'<path d="M1066 948 Q1080 936 1094 948 Q1094 970 1080 980 Q1066 970 1066 948 Z" fill="#ffc23a" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    for k in range(12):
        y = 160 + k * 60
        d.add(f'<path d="M{200 + (k * 137) % 1500} {y} q80 -26 160 0 q40 10 80 -6" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.6"/>')
    # a cairn of stones marks the top of the pass
    for x, y, rx in [(200, 1000, 46), (204, 958, 36), (198, 924, 26), (204, 898, 16)]:
        d.add(pebbles(x, y, rx / 14))
    d.add(pine(1800, 1000, 2.2, "#4a6a58", "#385046"))
    return finish(d, 0.3)


def scene_inkwell_cellars():
    d = Doc(933); r = d.r
    sky(d, "gloom")
    ground(d, 790, "#6a5a7a", "#3f3550", 10)
    d.add(f'<rect x="900" y="480" width="900" height="320" fill="#6a6078" stroke="{INK}" stroke-width="5" stroke-opacity="0.5"/>')
    d.add(stone_blocks(r, 900, 480, 1800, 800, 90, 44, "#6a6078", "#857a96", "#4a4258", 0.7))
    d.add(f'<path d="{arch_path(1260, 1440, 640, 800)}" fill="#1a1428" stroke="{INK}" stroke-width="6"/>')
    d.add(glow(d, 1350, 760, 130, "#9a7aff", 0.4))
    for x in (1020, 1620):
        d.add(barrel(x, 800, 130, 160, "#4a3a5a", "#2f2540", "#7a6a9a"))
    d.add(f'<path d="M1080 800 Q1150 840 1230 800" fill="#1a1230"/>')
    d.add(f'<path d="M300 1060 Q500 960 700 980 Q900 1000 1000 900" fill="none" stroke="#2c2550" stroke-width="42" stroke-linecap="round"/>')
    for x, y in [(600, 960), (400, 1030)]:
        d.add(f'<ellipse cx="{x}" cy="{y}" rx="60" ry="16" fill="#2a2050"/><circle cx="{x - 20}" cy="{y - 4}" r="8" fill="#6a5aa8" opacity="0.7"/>')
    d.add(torch(d, 860, 600, 1.0)); d.add(torch(d, 1840, 600, 1.0))
    return finish(d, 0.35)


def scene_lair_peak():
    d = Doc(934); r = d.r
    sky(d, "dusk", (260, 460))
    mountain(d, 1420, 900, 1500, 860, ("#9a82b8", "#6a5288"))
    mountain(d, 360, 900, 900, 400, ("#b8a0cc", "#8a72a6"))
    d.add(f'<path d="M1360 330 Q1420 270 1480 330 L1500 400 Q1420 370 1340 400 Z" fill="#17101f"/>')
    d.add(glow(d, 1420, 380, 150, "#ff9a4a", 0.55))
    for k in range(5):
        d.add(f'<circle cx="{1440 + k * 26}" cy="{250 - k * 50}" r="{18 + k * 8}" fill="#6a5a6a" opacity="{0.6 - k * 0.1:.2f}"/>')
    ground(d, 840, "#8a7f78", "#5a524f", 16)
    path_ribbon(d, [(300, 1070), (800, 950), (1200, 760), (1380, 560), (1420, 420)], 90, "#cdbfa0", "#8a7a5a")
    for x, y in [(170, 960), (1700, 940), (1800, 1020)]:
        d.add(pebbles(x, y, 3.2))
    # the dragon's shiny things glitter at the mouth of the cave
    for x, y, c in [(1376, 404, "#ffd34d"), (1398, 412, "#ffe08a"), (1446, 408, "#ffd34d"), (1466, 400, "#9fe0ff"), (1424, 414, "#ff9fb8")]:
        d.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" stroke="{INK}" stroke-width="2" stroke-opacity="0.6"/>')
    for x, y in [(1360, 360), (1490, 370), (1420, 330)]:
        d.add(sparkle(x, y, 12, "#fff6c2"))
    return finish(d, 0.3)


def scene_lair_manor():
    d = Doc(935); r = d.r
    sky(d, "night")
    for i, cx in enumerate([80, 300, 1700, 1860]):
        d.add(tree(d, r, cx, 780 + i * 6, 1.6, ("#2f3a50", "#3f4a66", "#566280"), "#4a3c4c"))
    ground(d, 800, "#3e4c52", "#26323a", 12, ("#3f5458", "#34484e", "#4a6064"))
    path_ribbon(d, [(500, 1070), (900, 950), (1250, 860), (1280, 800)], 130, "#7a7488", "#4a4660")
    for sx, sy, ss in [(640, 1030, 2.2), (860, 960, 2.0), (1060, 900, 1.8), (1210, 850, 1.5)]:
        d.add(f'<ellipse cx="{sx + 4}" cy="{sy + 6}" rx="{30 * ss:.0f}" ry="{9 * ss:.0f}" fill="#1c1a2a" opacity="0.3"/><ellipse cx="{sx}" cy="{sy}" rx="{28 * ss:.0f}" ry="{10 * ss:.0f}" fill="#9a94b0" stroke="#5a5470" stroke-width="3"/>'
              f'<ellipse cx="{sx - 6}" cy="{sy - 3}" rx="{14 * ss:.0f}" ry="{4 * ss:.0f}" fill="#bcb6d0" opacity="0.7"/>')
    x, base = 1050, 810
    wall, wall_dk, edge = "#6a6488", "#524c70", "#3a3456"
    d.add(ground_shadow(d, x + 280, base + 8, 330, 26))
    # a tall crooked house: slightly leaning walls, a shaded side, stone corners and a curved, overhanging roof
    d.add(f'<path d="M{x} {base} L{x + 8} {base - 330} L{x + 478} {base - 322} L{x + 470} {base} Z" fill="{wall}" stroke="{edge}" stroke-width="5" stroke-linejoin="round"/>')
    d.add(f'<path d="M{x + 330} {base - 325} L{x + 478} {base - 322} L{x + 470} {base} L{x + 330} {base} Z" fill="{wall_dk}" opacity="0.7"/>')
    for k in range(6):
        for cx in (x + 4, x + 452):
            d.add(f'<rect x="{cx + (k % 2) * 6}" y="{base - 56 - k * 52}" width="22" height="30" rx="5" fill="#8a84a6" opacity="0.6"/>')
    top = base - 590
    d.add(f'<path d="M{x - 44} {base - 318} C{x + 40} {base - 380} {x + 160} {top + 40} {x + 228} {top} C{x + 300} {top + 46} {x + 420} {base - 380} {x + 520} {base - 314} '
          f'C{x + 400} {base - 300} {x + 80} {base - 300} {x - 44} {base - 318} Z" fill="#3c3658" stroke="#2a2440" stroke-width="5" stroke-linejoin="round"/>')
    d.add(f'<path d="M{x + 228} {top} C{x + 300} {top + 46} {x + 420} {base - 380} {x + 520} {base - 314} C{x + 470} {base - 310} {x + 420} {base - 308} {x + 380} {base - 306} C{x + 340} {base - 400} {x + 280} {top + 70} {x + 228} {top} Z" fill="#000" opacity="0.15"/>')
    for k in range(5):
        y = base - 330 - k * 46
        d.add(f'<path d="M{x + 120 + k * 22} {y} C{x + 180 + k * 10} {y - 10} {x + 280 - k * 10} {y - 10} {x + 340 - k * 22} {y}" fill="none" stroke="#2a2440" stroke-width="3" opacity="0.35"/>')
    d.add(f'<path d="M{x + 316} {base - 440} L{x + 318} {base - 520} L{x + 370} {base - 518} L{x + 368} {base - 404} Z" fill="#544e72" stroke="#2a2440" stroke-width="4" stroke-linejoin="round"/>')
    d.add(f'<path d="M{x + 308} {base - 520} C{x + 324} {base - 532} {x + 364} {base - 530} {x + 378} {base - 518}" fill="none" stroke="#2a2440" stroke-width="8" stroke-linecap="round"/>')
    for wx, wy, lit in [(1090, 600, False), (1260, 600, True), (1400, 600, False), (1090, 720, False), (1400, 720, False)]:
        c = "#ffe08a" if lit else "#2a2644"
        if lit:
            d.add(glow(d, wx + 28, wy + 38, 130, "#ffd36a", 0.55))
        d.add(f'<path d="M{wx} {wy + 76} v-50 c0 -34 56 -34 56 0 v50 Z" fill="{c}" stroke="#2a2440" stroke-width="4"/>')
        d.add(f'<path d="M{wx + 28} {wy + 6} v70 M{wx} {wy + 40} h56" stroke="#3a3456" stroke-width="3"/>')
        d.add(f'<rect x="{wx - 6}" y="{wy + 74}" width="68" height="10" rx="4" fill="#8a84a6" stroke="#3a3456" stroke-width="2"/>')
    d.add(f'<path d="M1236 {base} v-90 c0 -54 88 -54 88 0 v90 Z" fill="#4a3030" stroke="#2a1e20" stroke-width="4"/>')
    d.add(f'<circle cx="1306" cy="{base - 50}" r="5" fill="#e8c46a"/>')
    d.add(f'<path d="M1210 {base + 4} C1250 {base + 12} 1310 {base + 12} 1350 {base + 4}" fill="none" stroke="#7a7488" stroke-width="10" stroke-linecap="round"/>')
    d.add(motes(r, 16, 0, W, 300, 900, "#d8d8ff", 2, 3, avoid=(700, 300, 1880, 1000)))
    return finish(d, 0.4)


def scene_lair_belfry():
    """The Bat Belfry: an old stone bell tower on a rocky hill at dusk, a big bell in its arch and bats about it."""
    d = Doc(936); r = d.r
    sky(d, "dusk", (300, 420))
    hills(d, 640, "#8a7f9a", "#6a5f7a", 60, 3)
    # the rocky hill
    d.add(f'<path d="M820 860 Q980 520 1360 500 Q1720 520 1900 860 Z" fill="{d.lin([(0, "#9a8f88"), (1, "#6a605a")])}" stroke="{INK}" stroke-width="4" stroke-opacity="0.4"/>')
    for x, y, rx in [(980, 760, 60), (1700, 780, 70), (1240, 700, 40), (1560, 690, 46)]:
        d.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * 0.55:.0f}" fill="#7f746d" stroke="{INK}" stroke-width="3" stroke-opacity="0.35"/>')
    # the path climbs the hill in a zig-zag to the tower door
    path_ribbon(d, [(1320, 880), (1200, 790), (1420, 700), (1360, 612)], 56, "#cdbfa0", "#8a7a5a")
    # the tower: stone blocks clipped to its walls, then the outline on top
    tx, base, tw = 1360, 610, 260
    x0, y0 = tx - tw / 2, base - 400
    d.add(f'<defs><clipPath id="tower"><rect x="{x0}" y="{y0}" width="{tw}" height="400"/></clipPath></defs>')
    d.add(f'<rect x="{x0}" y="{y0}" width="{tw}" height="400" fill="#a8a0b8"/>')
    d.add(f'<g clip-path="url(#tower)">' + stone_blocks(r, x0, y0, x0 + tw, base, 65, 40, "#a8a0b8", "#c4bcd2", "#8a829c", 0.6) + '</g>')
    d.add(f'<rect x="{x0}" y="{y0}" width="{tw}" height="400" fill="none" stroke="{INK}" stroke-width="6"/>')
    d.add(f'<path d="M{x0 - 30} {y0 + 2} L{tx} {base - 580} L{x0 + tw + 30} {y0 + 2} Z" fill="#4a4a6a" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    # the bell in its arch
    d.add(f'<path d="{arch_path(tx - 80, tx + 80, base - 330, base - 190)}" fill="#1a1428" stroke="{INK}" stroke-width="5"/>')
    d.add(glow(d, tx, base - 250, 120, "#ffe08a", 0.35))
    d.add(f'<path d="M{tx - 44} {base - 210} C{tx - 40} {base - 270} {tx - 26} {base - 296} {tx} {base - 296} C{tx + 26} {base - 296} {tx + 40} {base - 270} {tx + 44} {base - 210} Z" fill="#e0b040" stroke="{INK}" stroke-width="5"/>')
    d.add(f'<circle cx="{tx}" cy="{base - 204}" r="10" fill="#c08a20" stroke="{INK}" stroke-width="4"/><path d="M{tx - 26} {base - 270} q8 -14 20 -16" stroke="#fff6c2" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/>')
    # door and a lantern by it
    d.add(f'<path d="M{tx - 40} {base} v-90 a40 40 0 0 1 80 0 v90 Z" fill="#2a1e20" stroke="{INK}" stroke-width="5"/>')
    d.add(glow(d, tx + 80, base - 70, 70, "#ffd36a", 0.45) + f'<path d="M{tx + 66} {base - 80} h28 l-5 32 h-18 Z" fill="#ffd77a" stroke="{INK}" stroke-width="3"/>')
    # bats circling the roof
    for k in range(9):
        a = k / 9 * math.tau
        bx, by = tx + 300 * math.cos(a), 220 + 70 * math.sin(a)
        s = r.uniform(0.7, 1.2)
        d.add(f'<path d="M{bx - 22 * s:.0f} {by:.0f} q{11 * s:.0f} -14 {22 * s:.0f} 0 q{11 * s:.0f} -14 {22 * s:.0f} 0 q-{11 * s:.0f} 4 -{22 * s:.0f} 10 q-{11 * s:.0f} -6 -{22 * s:.0f} -10 Z" fill="#3a3046" stroke="{INK}" stroke-width="2"/>')
    ground(d, 860, "#8a8a6a", "#56584a", 14)
    path_ribbon(d, [(300, 1070), (700, 980), (1100, 900), (1320, 860)], 110, "#cdbfa0", "#8a7a5a")
    d.add(pine(120, 1010, 2.1, "#4a6a58", "#385046"))
    return finish(d, 0.32)


def scene_lair_dam():
    """The Beaver Dam: a great wall of sticks across the river, high in the hills. Behind it the water is a wide still
    pond with the Beaver Queen's lodge in it; in front of it the riverbed is nearly dry, with only a trickle getting through."""
    d = Doc(937); r = d.r
    sky(d, "day", (1560, 190))
    hills(d, 520, "#bcd27a", "#9ab85e", 40, 1)
    # the pond held back behind the dam
    d.add(f'<path d="M180 640 Q300 560 960 556 Q1620 560 1740 640 Z" fill="#3f8fb8"/>')
    d.add(f'<path d="M220 640 Q330 572 960 568 Q1590 572 1700 640 Z" fill="#7acbe8"/>')
    for x, y in [(520, 600), (760, 586), (1500, 604)]:
        d.add(f'<path d="M{x} {y} q20 -8 40 0 q20 8 40 0" stroke="#bfeaf7" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.8"/>')
    # the lodge: a dome of sticks and mud standing in the pond
    lx, ly = 1260, 616
    d.add(f'<path d="M{lx - 130} {ly} Q{lx - 120} {ly - 120} {lx} {ly - 130} Q{lx + 120} {ly - 120} {lx + 130} {ly} Z" fill="#8a6a48" stroke="{INK}" stroke-width="5" stroke-opacity="0.5"/>')
    for k in range(16):
        a = r.uniform(-1.3, 1.3); rr = r.uniform(30, 110)
        x, y = lx + rr * math.sin(a), ly - 10 - r.uniform(10, 100) * math.cos(a * 0.8)
        L = r.uniform(40, 80); t = r.uniform(-0.6, 0.6)
        d.add(f'<path d="M{x - L / 2 * math.cos(t):.0f} {y - L / 2 * math.sin(t):.0f} L{x + L / 2 * math.cos(t):.0f} {y + L / 2 * math.sin(t):.0f}" stroke="#5f4630" stroke-width="7" stroke-linecap="round"/>')
    d.add(f'<path d="M{lx - 26} {ly} v-30 a26 26 0 0 1 52 0 v30 Z" fill="#2a1e16"/>')
    ground(d, 760, "#a9cf6c", "#5e9440", 16)
    # the riverbed below the dam is nearly dry: pebbles, a few puddles, and a thin trickle
    bed = [(720, 744), (1200, 744), (1340, 860), (1520, 1100), (400, 1100), (600, 860)]
    d.add(f'<path d="{smooth(bed)}" fill="#d2c094" stroke="#a8946a" stroke-width="6"/>')
    d.add(f'<path d="M960 760 C940 820 990 880 950 950 C920 1010 980 1050 960 1100" stroke="#7acbe8" stroke-width="16" fill="none" stroke-linecap="round"/>')
    for x, y, rx in [(760, 900, 60), (1180, 960, 70), (880, 1030, 44), (1080, 840, 40)]:
        d.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * 0.3:.0f}" fill="#7acbe8" stroke="#3f8fb8" stroke-width="4"/>')
    for _ in range(26):
        x, y = r.uniform(560, 1360), r.uniform(790, 1080)
        if abs(x - 960) < 50:
            continue
        rx = r.uniform(8, 18) * (0.6 + (y - 760) / 600)
        d.add(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{rx * 0.6:.0f}" fill="#a8a29a" stroke="{INK}" stroke-width="2" stroke-opacity="0.4"/>')
    # the dam: a long heap of sticks and mud, end to end across the river
    d.add(f'<path d="M260 760 Q300 640 420 636 L1500 636 Q1620 640 1660 760 Z" fill="#7a5a3c" stroke="{INK}" stroke-width="5" stroke-opacity="0.5"/>')
    for k in range(70):
        x = r.uniform(320, 1600); y = r.uniform(650, 750)
        L = r.uniform(60, 140); t = r.uniform(-0.35, 0.35)
        col = r.choice(["#5f4630", "#8a6a48", "#a07a50", "#6b5038"])
        d.add(f'<path d="M{x - L / 2 * math.cos(t):.0f} {y - L / 2 * math.sin(t):.0f} L{x + L / 2 * math.cos(t):.0f} {y + L / 2 * math.sin(t):.0f}" stroke="{col}" stroke-width="{r.uniform(7, 12):.0f}" stroke-linecap="round"/>')
    for x in (520, 900, 1340):
        d.add(f'<ellipse cx="{x}" cy="{r.uniform(690, 730):.0f}" rx="{r.uniform(40, 70):.0f}" ry="16" fill="#5a4630" opacity="0.6"/>')
    # a little water squeezes through the middle of the dam, into the trickle
    d.add(f'<path d="M944 700 C950 720 948 740 952 766 L968 766 C972 740 970 720 976 700 Z" fill="#7acbe8" stroke="#3f8fb8" stroke-width="3"/>')
    # the green banks the dam is built against
    d.add(f'<path d="M0 560 Q200 560 320 660 Q360 720 300 780 L0 800 Z" fill="{d.lin([(0, "#a9cf6c"), (1, "#7fae52")])}" stroke="{INK}" stroke-width="4" stroke-opacity="0.25"/>')
    d.add(f'<path d="M1920 560 Q1720 560 1600 660 Q1560 720 1620 780 L1920 800 Z" fill="{d.lin([(0, "#a9cf6c"), (1, "#7fae52")])}" stroke="{INK}" stroke-width="4" stroke-opacity="0.25"/>')
    d.add(cattails(r, 300, 1000, 5)); d.add(cattails(r, 1600, 1010, 5))
    frame_trees(d)
    return finish(d)


def scenes() -> dict:
    out = {"scene_world_map": scene_world_map()}
    for k in ("road", "forest", "mountain", "river", "swamp"):
        out[f"scene_road_{k}"] = scene_road(k)
    for n in ("meadow fairy_ring mossbrook old_bridge sunken_crypt hermit_hill pennywhistle gloomwood_mine "
              "spider_caves lantern_hollow whispering_falls fishers_dock windy_pass inkwell_cellars "
              "lair_peak lair_manor lair_belfry lair_dam").split():
        out[f"scene_{n}"] = globals()[f"scene_{n}"]()
    return out
