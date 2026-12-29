"""Places for the new stories (see the storyline document), in the same house style as world.py and
dungeon_scenes.py: 1920x1080, paper grain and vignette, bottom-left kept open for the hero, top centre quiet for
the caption, centre-right calm for pictures.

Winter versions of existing places (camp, Dragon's Peak, the map) are the same paintings with snow laid over them,
so they always match the summer ones.
"""
import math
import re

import dungeon_scenes as ds
import world
from dungeon_scenes import (ground_shadow, Doc, W, H, INK, smooth, blob_pts, glow, sparkle, torch, tree, pine, lantern, candle,
                            stone_blocks, barrel, crate, sack, banner, arch_path, pillar, floor_planks, rug, motes,
                            stalactites, books_row, grass_blades)
from world import sky, hills, ground, frame_trees, flowers, mountain, house, path_ribbon, finish


def castle(d, cx, base, s=1.0, lit=False):
    """A friendly storybook castle: pale stone, blue cone roofs, red pennants, a big arched gate."""
    o = INK
    out = []
    wall = d.lin([(0, "#f2ece0"), (1, "#cfc4b0")])
    roof = d.lin([(0, "#6a9ae0"), (1, "#3a62a8")], 0, 0, 1, 0)

    def r(v):
        return v * s
    out.append(f'<ellipse cx="{cx}" cy="{base + r(10)}" rx="{r(520)}" ry="{r(40)}" fill="#2f4a22" opacity="0.25"/>')
    # back keep
    out.append(f'<rect x="{cx - r(150)}" y="{base - r(520)}" width="{r(300)}" height="{r(520)}" fill="{wall}" stroke="{o}" stroke-width="6" stroke-opacity="0.6"/>')
    out.append(f'<path d="M{cx - r(176)} {base - r(520)} L{cx} {base - r(720)} L{cx + r(176)} {base - r(520)} Z" fill="{roof}" stroke="{o}" stroke-width="6" stroke-opacity="0.6" stroke-linejoin="round"/>')
    # curtain wall with crenellations
    out.append(f'<rect x="{cx - r(420)}" y="{base - r(300)}" width="{r(840)}" height="{r(300)}" fill="{wall}" stroke="{o}" stroke-width="6" stroke-opacity="0.6"/>')
    for k in range(17):
        out.append(f'<rect x="{cx - r(420) + k * r(50)}" y="{base - r(334)}" width="{r(30)}" height="{r(36)}" fill="{wall}" stroke="{o}" stroke-width="4" stroke-opacity="0.6"/>')
    out.append(stone_blocks(d.r, cx - r(420), base - r(300), cx + r(420), base, r(70), r(36), "#e6dece", "#f6f0e4", "#c9bea8", 0.5))
    # towers
    for tx in (cx - r(440), cx + r(440)):
        out.append(f'<rect x="{tx - r(70)}" y="{base - r(470)}" width="{r(140)}" height="{r(470)}" fill="{wall}" stroke="{o}" stroke-width="6" stroke-opacity="0.6"/>')
        out.append(f'<path d="M{tx - r(92)} {base - r(470)} L{tx} {base - r(650)} L{tx + r(92)} {base - r(470)} Z" fill="{roof}" stroke="{o}" stroke-width="6" stroke-opacity="0.6" stroke-linejoin="round"/>')
        out.append(f'<path d="M{tx} {base - r(650)} v{-r(60)}" stroke="{o}" stroke-width="5"/><path d="M{tx} {base - r(710)} l{r(60)} {r(16)} l{-r(60)} {r(16)} Z" fill="#e23b3b" stroke="{o}" stroke-width="3" stroke-opacity="0.6"/>')
        wc = "#ffe08a" if lit else "#3a3a5a"
        for wy in (r(330), r(200)):
            out.append(f'<path d="M{tx - r(16)} {base - wy} v{-r(40)} a{r(16)} {r(16)} 0 0 1 {r(32)} 0 v{r(40)} Z" fill="{wc}" stroke="{o}" stroke-width="4" stroke-opacity="0.6"/>')
    out.append(f'<path d="M{cx} {base - r(720)} v{-r(70)}" stroke="{o}" stroke-width="5"/><path d="M{cx} {base - r(790)} l{r(70)} {r(18)} l{-r(70)} {r(18)} Z" fill="#ffd34d" stroke="{o}" stroke-width="3" stroke-opacity="0.6"/>')
    # Ruby's tower window, high on the keep, with her bedsheet rope hanging out
    out.append(f'<path d="M{cx + r(40)} {base - r(420)} v{-r(56)} a{r(24)} {r(24)} 0 0 1 {r(48)} 0 v{r(56)} Z" fill="#2a2a4a" stroke="{o}" stroke-width="4" stroke-opacity="0.6"/>')
    rope = f'M{cx + r(64)} {base - r(420)} C{cx + r(80)} {base - r(380)} {cx + r(50)} {base - r(340)} {cx + r(70)} {base - r(300)}'
    out.append(f'<path d="{rope}" stroke="{o}" stroke-width="{r(30)}" fill="none" stroke-linecap="round" stroke-opacity="0.6"/><path d="{rope}" stroke="#fbf6ee" stroke-width="{r(22)}" fill="none" stroke-linecap="round"/>')
    for ky in (380, 340):  # the knots where the sheets are tied together
        out.append(f'<circle cx="{cx + r(66)}" cy="{base - r(ky)}" r="{r(20)}" fill="#fbf6ee" stroke="{o}" stroke-width="3" stroke-opacity="0.6"/>')
    # gate
    out.append(f'<path d="{arch_path(cx - r(90), cx + r(90), base - r(140), base)}" fill="#4a3424" stroke="{o}" stroke-width="6" stroke-opacity="0.7"/>')
    for k in range(5):
        out.append(f'<path d="M{cx - r(72) + k * r(36)} {base - r(170)} V{base}" stroke="#2a1e14" stroke-width="{r(5)}" opacity="0.6"/>')
    return "".join(out)


# ------------------------------------------------------------------------------ Ruby's Quest

def scene_castle_whisperwood():
    """Castle Whisperwood from the road: a sunny hill, the castle across the right half, banners, the bedsheet rope."""
    d = Doc(1001)
    sky(d, "day", (240, 160))
    hills(d, 640, "#bcd27a", "#9ab85e", 40, 3)
    ground(d, 790, "#b8d27a", "#7fa850", 20)
    # the road runs right up to the gate; the castle is drawn over its end, so it disappears through the gate
    path_ribbon(d, [(-60, 1060), (500, 990), (900, 900), (1220, 840), (1380, 806)], 120, "#e6d3a8", "#b8a070")
    d.add(castle(d, 1380, 820, 0.58))
    for x in (760, 1820):
        d.add(f'<path d="M{x} 900 v-260" stroke="#8a5a32" stroke-width="12" stroke-linecap="round"/>')
        d.add(banner(x + 6, 650, 80, 150, "#3a6ac8", "#24448a", "star"))
    flowers(d, 30, 840)
    frame_trees(d, right=False)
    return finish(d)


def scene_castle_kitchen():
    """The castle kitchen where Nurse Maud worries: a huge hearth with a pot, copper pans, a long table of bread."""
    d = Doc(1002); r = d.r
    wall = d.lin([(0, "#c9b8a0"), (1, "#a8957a")])
    d.add(f'<rect width="{W}" height="{H}" fill="{wall}"/>')
    d.add(stone_blocks(r, 0, 0, W, 820, 110, 56, "#c2b096", "#d6c6ac", "#9a8870", 0.5))
    # hearth on the right
    d.add('<g transform="translate(1920 820) scale(0.8) translate(-1920 -820) translate(70 0)">')
    d.add(f'<rect x="1540" y="380" width="380" height="440" fill="#8a7a68" stroke="{INK}" stroke-width="6" stroke-opacity="0.6"/>')
    d.add(f'<path d="{arch_path(1580, 1880, 520, 820)}" fill="#2a1c14" stroke="{INK}" stroke-width="6"/>')
    d.add(glow(d, 1730, 780, 160, "#ff9a3c", 0.4))
    for k in range(4):
        d.add(ds.flame(1660 + k * 46, 800, 0.9 + (k % 2) * 0.2))
    # the pot stands on an iron tripod over the fire
    d.add(f'<path d="M1650 810 L1700 680 M1810 810 L1760 680 M1730 810 L1730 700" stroke="#2a2a30" stroke-width="8" stroke-linecap="round"/>')
    d.add(f'<path d="M1660 680 C1660 760 1800 760 1800 680 Z" fill="#3a3a44" stroke="{INK}" stroke-width="5"/><ellipse cx="1730" cy="680" rx="70" ry="12" fill="#55556a" stroke="{INK}" stroke-width="4"/>')
    for k in range(3):
        d.add(f'<path d="M{1700 + k * 30} 664 C{1690 + k * 30} 630 {1716 + k * 30} 610 {1704 + k * 30} 580" stroke="#fff" stroke-width="7" fill="none" opacity="0.4" stroke-linecap="round"/>')
    d.add('</g>')
    # copper pans on a rail
    d.add(f'<path d="M420 300 H1120" stroke="#5a4030" stroke-width="10" stroke-linecap="round"/>')
    for k, x in enumerate(range(480, 1100, 120)):
        rr = 34 + (k % 3) * 8
        d.add(f'<path d="M{x} 300 v40" stroke="#5a4030" stroke-width="4"/><circle cx="{x}" cy="{350 + rr}" r="{rr}" fill="#d0844a" stroke="{INK}" stroke-width="5" stroke-opacity="0.6"/>'
              f'<ellipse cx="{x - rr * 0.35:.0f}" cy="{350 + rr * 0.6:.0f}" rx="{rr * 0.25:.0f}" ry="{rr * 0.4:.0f}" fill="#fff" opacity="0.35"/>')
    # floor
    fl = d.lin([(0, "#9a7a5a"), (1, "#6a4e36")])
    d.add(f'<rect x="0" y="820" width="{W}" height="260" fill="{fl}"/>')
    d.add(floor_planks(r, 820, 1080, "#8a6a4a", "#a07a56", "#5a3e28", 6))
    # long table with bread, centre right
    d.add(f'<rect x="760" y="760" width="460" height="34" rx="8" fill="#a8703a" stroke="{INK}" stroke-width="5" stroke-opacity="0.6"/>')
    d.add(f'<path d="M790 794 v140 M1190 794 v140" stroke="#7a4e2a" stroke-width="18" stroke-linecap="round"/>')
    for x in (820, 920, 1040, 1150):
        d.add(f'<ellipse cx="{x}" cy="744" rx="44" ry="24" fill="#e0a25a" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/><path d="M{x - 20} 734 l10 10 M{x} 728 l10 10 M{x + 18} 734 l8 8" stroke="#a8603a" stroke-width="4" stroke-linecap="round"/>')
    d.add(barrel(1440, 990, 120, 150)); d.add(sack(d, 1300, 1020, 110, 120))
    return d.svg(vignette=0.3)


def scene_undercroft():
    """The Undercroft under the castle: low vaulted arches, a portcullis on the right, and a long mural wall of
    picture panels (for the put-it-in-order puzzle)."""
    d = Doc(1003); r = d.r
    d.add(f'<rect width="{W}" height="{H}" fill="#3a3448"/>')
    d.add(stone_blocks(r, 0, 0, W, 800, 100, 50, "#4a4458", "#5e5870", "#2e2a3a", 0.7))
    # vaults
    for a, b in ((-840, 300), (300, 1440), (1440, 2580)):
        d.add(f'<path d="M{a} 0 Q{(a + b) / 2} 260 {b} 0" fill="none" stroke="#2a2434" stroke-width="40"/>')
    for x in (300, 1440):
        d.add(pillar(d, x, 70, 60, 820, "#6a6478", "#86809a", "#4a4458"))
    # mural panels, centre
    for k in range(4):
        x = 500 + k * 220
        d.add(f'<rect x="{x}" y="360" width="190" height="190" rx="12" fill="#e9dcc0" stroke="{INK}" stroke-width="6" stroke-opacity="0.7"/>')
        d.add(f'<rect x="{x + 14}" y="374" width="162" height="162" rx="6" fill="#d8c8a8"/>')
        if k == 2:
            d.add(f'<rect x="{x + 14}" y="374" width="162" height="162" rx="6" fill="#4a3e3a" opacity="0.6"/>')  # the missing one
        else:
            d.add(f'<circle cx="{x + 95}" cy="455" r="{28 + k * 6}" fill="{["#ffd34d", "#e0567a", "#3a8ad6", "#3fae52"][k]}" opacity="0.8"/>')
    # portcullis on the right
    d.add(f'<path d="{arch_path(1500, 1840, 420, 820)}" fill="#141018" stroke="{INK}" stroke-width="8"/>')
    for x in range(1520, 1840, 40):
        d.add(f'<path d="M{x} 440 V800" stroke="#6a6a74" stroke-width="10"/>')
    for y in range(480, 800, 60):
        d.add(f'<path d="M1506 {y} H1834" stroke="#6a6a74" stroke-width="10"/>')
    fl = d.lin([(0, "#4a4458"), (1, "#2a2434")])
    d.add(f'<rect x="0" y="800" width="{W}" height="280" fill="{fl}"/>')
    d.add(stone_blocks(r, 0, 800, W, H, 160, 60, "#4a4458", "#5a546a", "#2e2a3a", 0.5))
    d.add(torch(d, 420, 520, 1.0)); d.add(torch(d, 1360, 520, 1.0))
    d.add(motes(r, 24, 0, W, 200, 800, "#ffe0a0", 1.5, 3))
    return d.svg(vignette=0.38)


def scene_tapestry_hall():
    """The bottom of the Undercroft: a great tapestry hangs on the back wall with its three story pictures torn out,
    leaving three empty spaces for the child to fill."""
    d = Doc(1004); r = d.r
    d.add(f'<rect width="{W}" height="{H}" fill="#2e2a3a"/>')
    d.add(stone_blocks(r, 0, 0, W, 820, 120, 60, "#3a3448", "#4e485e", "#221e2c", 0.7))
    d.add(glow(d, 1100, 420, 520, "#ffd59a", 0.25))
    d.add('<g transform="translate(1100 290) scale(0.72) translate(-1100 -120)">')
    # tapestry rod and cloth with ragged empty patches
    d.add(f'<path d="M640 120 H1560" stroke="#8a5a32" stroke-width="18" stroke-linecap="round"/><circle cx="636" cy="120" r="16" fill="#ffd34d" stroke="{INK}" stroke-width="4"/><circle cx="1564" cy="120" r="16" fill="#ffd34d" stroke="{INK}" stroke-width="4"/>')
    cloth = "M670 130 H1530 V700 L1490 680 L1460 720 L1410 690 L1360 730 L1300 690 L1240 720 L1180 690 L1120 730 L1060 690 L1000 720 L940 690 L880 730 L820 690 L760 720 L700 690 L670 700 Z"
    d.add(f'<path d="{cloth}" fill="#b8323e" stroke="{INK}" stroke-width="6" stroke-opacity="0.7"/>')
    d.add(f'<path d="M700 160 H1500 V660 H700 Z" fill="none" stroke="#ffd34d" stroke-width="10" stroke-dasharray="30 14"/>')
    # three empty, torn-out spaces where the castle's story pictures used to be; the child puts them back
    # (item_tapestry_castle, _dragon and _crown), and the mended cloth then shows item_tapestry_shadow
    for x in (760, 1000, 1240):
        d.add(f'<path d="M{x} 230 L{x + 200} 230 L{x + 192} 300 L{x + 204} 360 L{x + 196} 430 L{x} 430 L{x + 8} 370 L{x - 4} 310 Z" fill="#3a2a30" stroke="#ffd34d" stroke-width="6" stroke-dasharray="18 10"/>')
        d.add(f'<path d="M{x + 20} 250 L{x + 180} 250 L{x + 174} 410 L{x + 26} 410 Z" fill="#4a3640" opacity="0.6"/>')
    d.add(f'<path d="M760 480 C900 440 1300 440 1440 480" stroke="#ffd34d" stroke-width="6" fill="none" opacity="0.6"/>')
    d.add('</g>')
    fl = d.lin([(0, "#3a3448"), (1, "#1e1a26")])
    d.add(f'<rect x="0" y="800" width="{W}" height="280" fill="{fl}"/>')
    d.add(stone_blocks(r, 0, 800, W, H, 160, 60, "#3a3448", "#48425a", "#221e2c", 0.5))
    d.add(torch(d, 520, 420, 1.0)); d.add(torch(d, 1680, 420, 1.0))
    return d.svg(vignette=0.42)


# ------------------------------------------------------------------------------ the Book One finale

def scene_inkdeep():
    """The Inkdeep, under the crack: a cave made of the Shadow's stolen pages, stacked into walls and drifting in
    the air, with a pool of ink in the middle and a dim path of glowing words."""
    d = Doc(1005); r = d.r
    bg = d.lin([(0, "#1e1640"), (1, "#3a2d66")])
    d.add(f'<rect width="{W}" height="{H}" fill="{bg}"/>')
    # heaps of loose pages, each one a whole sheet at its own angle
    for cx, base, wid in ((150, 900, 330), (1780, 900, 330)):
        for k in range(46):
            x = cx + r.uniform(-wid / 2, wid / 2) * (1 - k / 60)
            y = base - k * 13 - r.uniform(0, 10)
            d.add(f'<g transform="rotate({r.uniform(-28, 28):.0f} {x:.0f} {y:.0f})"><rect x="{x - 46:.0f}" y="{y - 30:.0f}" width="92" height="60" rx="4" fill="#efe6d0" stroke="#8a7a9a" stroke-width="3"/>'
                  f'<path d="M{x - 34:.0f} {y - 12:.0f} h60 M{x - 34:.0f} {y + 2:.0f} h50" stroke="#c9b8d8" stroke-width="3"/></g>')
    # drifting pages
    for k in range(14):
        x, y, a = ((r.uniform(420, 660), r.uniform(290, 470)) if k % 2 else (r.uniform(1580, 1860), r.uniform(60, 270))) + (r.uniform(-30, 30),)
        d.add(f'<rect x="{x - 34:.0f}" y="{y - 44:.0f}" width="68" height="88" rx="4" fill="#f6eedc" stroke="#8a7a9a" stroke-width="3" opacity="0.85" transform="rotate({a:.0f} {x:.0f} {y:.0f})"/>')
    # ink floor and pool
    d.add(f'<path d="M0 820 Q960 760 1920 820 V1080 H0 Z" fill="#241a48"/>')
    pool = blob_pts(r, 1080, 880, 420, 70, 14, 0.1)
    d.add(f'<path d="{smooth(pool)}" fill="#120a2a" stroke="#3a2d66" stroke-width="6"/>')
    d.add(f'<ellipse cx="980" cy="866" rx="120" ry="12" fill="#6a5a9a" opacity="0.4"/>')
    # glowing path of letter-shapes (shapes only, nothing to read)
    for k in range(9):
        x, y = 160 + k * 90, 1020 - k * 18
        d.add(glow(d, x, y, 40, "#ffe680", 0.35))
        d.add(f'<circle cx="{x}" cy="{y}" r="10" fill="#fff3b0"/>')
    d.add(motes(r, 40, 0, W, 60, 800, "#b8a8ff", 1.5, 3.5))
    return d.svg(vignette=0.45)


def scene_storybook_ball():
    """The Storybook Ball in the castle's great hall: chandeliers, bunting, a long feast table on the right, a
    dance floor in front, and empty space for every friend to stand."""
    d = Doc(1006); r = d.r
    wall = d.lin([(0, "#e8d8c0"), (1, "#d0b896")])
    d.add(f'<rect width="{W}" height="{H}" fill="{wall}"/>')
    d.add(glow(d, 960, 400, 900, "#fff1c8", 0.5, ry=500))
    # tall windows with night sky
    for x in (240, 620, 1300, 1680):
        d.add(f'<path d="{arch_path(x - 90, x + 90, 200, 640)}" fill="#2a3a7a" stroke="{INK}" stroke-width="6" stroke-opacity="0.6"/>')
        for _ in range(6):
            d.add(f'<circle cx="{x + r.uniform(-70, 70):.0f}" cy="{r.uniform(160, 600):.0f}" r="{r.uniform(2, 4):.1f}" fill="#fff6c2"/>')
        d.add(f'<path d="M{x} 110 V640 M{x - 90} 400 H{x + 90}" stroke="#d0b896" stroke-width="10"/>')
    # bunting
    cols = ["#e23b3b", "#ffd34d", "#3a8ad6", "#3fae52", "#e0567a"]
    for a, b in ((0, 360), (1560, 1920)):
        d.add(f'<path d="M{a} 300 Q{(a + b) / 2} 380 {b} 300" fill="none" stroke="#8a5a32" stroke-width="4"/>')
        for k in range(1, 7):
            t = k / 7
            x = a + (b - a) * t
            y = 300 + 80 * 4 * t * (1 - t) * 0.5
            d.add(f'<path d="M{x - 18:.0f} {y:.0f} l18 40 l18 -40 Z" fill="{cols[k % 5]}" stroke="{INK}" stroke-width="2" stroke-opacity="0.5"/>')
    # chandeliers
    for x in (230, 1690):
        d.add(f'<path d="M{x} 0 V150" stroke="#8a6a3a" stroke-width="5"/><ellipse cx="{x}" cy="170" rx="110" ry="22" fill="none" stroke="#c98a12" stroke-width="8"/>')
        for k in range(5):
            d.add(candle(d, x - 100 + k * 50, 160, 0.8))
    # floor: checkered dance floor
    fl = d.lin([(0, "#b89a6a"), (1, "#7a5a3a")])
    d.add(f'<rect x="0" y="760" width="{W}" height="320" fill="{fl}"/>')
    for row in range(5):
        y0 = 760 + row * 64
        for col in range(-2, 22):
            if (row + col) % 2:
                x0 = col * 100 + row * 20 - 40
                d.add(f'<path d="M{x0} {y0} h100 l20 64 h-100 Z" fill="#f2e4c2" opacity="0.35"/>')
    # feast table on the right
    d.add(f'<rect x="1260" y="700" width="620" height="40" rx="10" fill="#fbf6ee" stroke="{INK}" stroke-width="5" stroke-opacity="0.6"/>')
    d.add(f'<path d="M1260 740 H1880 L1860 820 H1280 Z" fill="#e0567a" stroke="{INK}" stroke-width="4" stroke-opacity="0.5"/>')
    for x in (1330, 1480, 1640, 1800):
        d.add(f'<ellipse cx="{x}" cy="690" rx="50" ry="22" fill="#e0a25a" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>')
    d.add(f'<rect x="1540" y="610" width="70" height="80" rx="10" fill="#fff0d6" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/><path d="M1540 630 q35 20 70 0" stroke="#ff9ac8" stroke-width="10" fill="none"/>')
    d.add(motes(r, 30, 0, W, 200, 760, "#fff6c2", 2, 4))
    return d.svg(vignette=0.22)


# ------------------------------------------------------------------------------ Book Two

def scene_goblin_hills():
    """The western hills outside the Goblin Den: a grassy hill with a round door, stolen signs stuck in the ground at
    every angle, and a washing line of goblin socks."""
    d = Doc(1007); r = d.r
    sky(d, "day", (1600, 200))
    hills(d, 560, "#a9c76a", "#86b055", 60, 5)
    # the den hill, right
    d.add(f'<path d="M980 840 Q1420 260 1900 840 Z" fill="#7fae52" stroke="{INK}" stroke-width="6" stroke-opacity="0.4"/>')
    d.add(grass_blades(r, 1000, 1880, 560, 840, 120, ["#6e9a44", "#8fbf5a"]))
    d.add(f'<path d="{arch_path(1340, 1520, 640, 840)}" fill="#2a2016" stroke="{INK}" stroke-width="8"/>')
    d.add(f'<path d="{arch_path(1370, 1490, 700, 840)}" fill="#e8a040" opacity="0.55"/>')
    d.add(glow(d, 1430, 790, 120, "#ffc777", 0.4))
    ground(d, 820, "#a9cf6c", "#5e9440", 20)
    # stolen signs, crooked
    for x, y, a in ((780, 880, -12), (930, 910, 9), (1150, 890, -6), (1700, 900, 14)):
        d.add(f'<g transform="rotate({a} {x} {y})"><path d="M{x} {y} v-130" stroke="#7a4e2a" stroke-width="12" stroke-linecap="round"/>'
              f'<path d="M{x - 60} {y - 170} h110 l20 22 l-20 22 h-110 Z" fill="#e9d2a8" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>'
              f'<circle cx="{x - 30}" cy="{y - 148}" r="14" fill="{r.choice(["#e0567a", "#3a8ad6", "#3fae52"])}"/></g>')
    # washing line of socks
    for px in (760, 1200):
        d.add(f'<path d="M{px} 880 V550" stroke="#7a4e2a" stroke-width="12" stroke-linecap="round"/>')
    d.add(f'<path d="M760 560 Q980 640 1200 560" stroke="#6b4a32" stroke-width="4" fill="none"/>')
    for k in range(5):
        x = 800 + k * 80
        y = 560 + 80 * 4 * ((x - 760) / 440) * (1 - (x - 760) / 440) * 0.9
        d.add(f'<path d="M{x} {y:.0f} v40 h24 v-10 h-12 v-30 Z" fill="{["#e23b3b", "#3fae52", "#ffd34d", "#8a5ad6", "#3a8ad6"][k]}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    frame_trees(d, right=False)
    return finish(d)


def scene_goblin_throne():
    """Inside the Goblin Den: a cosy cave throne room piled with stolen signs, Grubnik's patched throne on the right
    and lanterns made of jars."""
    d = Doc(1008); r = d.r
    bg = d.lin([(0, "#4a3a28"), (1, "#6a5236")])
    d.add(f'<rect width="{W}" height="{H}" fill="{bg}"/>')
    d.add(stalactites(r, 0, W, 0, 40, 140, "#5a4630", INK))
    d.add(glow(d, 1300, 500, 600, "#ffc777", 0.35))
    fl = d.lin([(0, "#6a5236"), (1, "#3e2e1e")])
    d.add(f'<path d="M0 800 Q960 770 1920 800 V1080 H0 Z" fill="{fl}"/>')
    d.add(rug(d, 1120, 940, 520, 70, "#3fae52", "#ffd34d", "#2e7a3a"))
    # heaps of stolen signposts: arrow boards with picture dots, and posts sticking out, resting on the floor
    for cx, base in ((860, 850), (1230, 840)):
        for k in range(3):
            x = cx + (k - 1) * 70
            d.add(f'<path d="M{x} {base} L{x + (k - 1) * 40} {base - 230}" stroke="#7a4e2a" stroke-width="12" stroke-linecap="round"/>')
        for k in range(7):
            x, y, a = cx + r.uniform(-120, 120), base - 20 - k * 26, r.uniform(-14, 14) + (180 if k % 2 else 0)
            col = r.choice(["#e9d2a8", "#d8b884", "#c9a46a"])
            d.add(f'<g transform="rotate({a:.0f} {x:.0f} {y:.0f})"><path d="M{x - 80:.0f} {y - 22:.0f} h130 l26 22 l-26 22 h-130 Z" fill="{col}" stroke="{INK}" stroke-width="4" stroke-opacity="0.7"/>'
                  f'<circle cx="{x - 50:.0f}" cy="{y:.0f}" r="12" fill="{r.choice(["#e0567a", "#3a8ad6", "#3fae52", "#ffd34d"])}"/></g>')
    # Grubnik's patched throne: a tall back, two arms, a cushion and four stubby legs on the floor
    tg = d.lin([(0, "#9a62d8"), (1, "#5a2a8a")], 0, 0, 1, 0)
    d.add(f'<path d="M1450 700 V430 Q1560 350 1670 430 V700 Z" fill="{tg}" stroke="{INK}" stroke-width="6"/>')
    d.add(f'<rect x="1480" y="470" width="60" height="50" rx="4" fill="#3fae52" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/><rect x="1580" y="520" width="50" height="40" rx="4" fill="#ffd34d" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
    d.add(f'<path d="M1484 476 l52 38 M1584 526 l42 28" stroke="#2a2016" stroke-width="3" stroke-dasharray="6 5" opacity="0.6"/>')
    d.add(f'<path d="M1504 398 l16 -36 l18 26 l22 -38 l22 38 l18 -26 l16 36 Z" fill="#ffd34d" stroke="{INK}" stroke-width="4"/><circle cx="1560" cy="382" r="6" fill="#e23b3b"/>')
    for lx in (1424, 1696):
        d.add(f'<rect x="{lx - 12}" y="760" width="24" height="76" rx="6" fill="#5a2a8a" stroke="{INK}" stroke-width="5"/>')
    d.add(f'<rect x="1400" y="690" width="320" height="80" rx="14" fill="#7a42b8" stroke="{INK}" stroke-width="6"/>')
    d.add(f'<rect x="1416" y="660" width="288" height="50" rx="18" fill="#e0567a" stroke="{INK}" stroke-width="5"/><ellipse cx="1510" cy="674" rx="60" ry="9" fill="#fff" opacity="0.25"/>')
    for ax in (1390, 1680):
        d.add(f'<path d="M{ax} 680 V590 Q{ax} 570 {ax + 25} 570 Q{ax + 50} 570 {ax + 50} 590 V680 Z" fill="{tg}" stroke="{INK}" stroke-width="5"/>'
              f'<circle cx="{ax + 25}" cy="586" r="12" fill="#ffd34d" stroke="{INK}" stroke-width="3"/>')
    for x, y in ((300, 300), (860, 300), (1840, 300)):
        d.add(f'<path d="M{x} 0 V{y - 40}" stroke="#4a3a28" stroke-width="4"/><rect x="{x - 24}" y="{y - 40}" width="48" height="60" rx="10" fill="#ffd77a" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>')
        d.add(glow(d, x, y - 10, 90, "#ffd36a", 0.5))
    return d.svg(vignette=0.35)


def scene_bakery_cellars():
    """Under the Pennywhistle bakery: flour sacks, racks of pies, a trail of floury paw prints toward the back."""
    d = Doc(1009); r = d.r
    bg = d.lin([(0, "#8a6a52"), (1, "#a8866a")])
    d.add(f'<rect width="{W}" height="{H}" fill="{bg}"/>')
    d.add(stone_blocks(r, 0, 0, W, 800, 110, 54, "#9a7a60", "#b0907a", "#7a5a44", 0.55))
    d.add(f'<path d="M0 0 H{W} V60 H0 Z" fill="#6a4e3a"/>')
    for x in range(80, W, 260):
        d.add(f'<rect x="{x}" y="0" width="40" height="80" fill="#5a3e2a"/>')
    # pie racks, centre right
    for k, x in enumerate((1000, 1420)):
        d.add(f'<rect x="{x}" y="300" width="340" height="500" fill="none" stroke="#6a4430" stroke-width="16"/>')
        for j, y in enumerate((420, 560, 700)):
            d.add(f'<path d="M{x} {y} H{x + 340}" stroke="#6a4430" stroke-width="12"/>')
            for p in range(3):
                if (k + j + p) % 4 == 3:
                    continue  # an empty spot where a pie went missing
                px = x + 60 + p * 110
                d.add(f'<ellipse cx="{px}" cy="{y - 18}" rx="46" ry="16" fill="#e8b860" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/><path d="M{px - 24} {y - 24} l48 0 M{px - 18} {y - 14} l36 0" stroke="#c98a4a" stroke-width="5" stroke-linecap="round"/>')
    fl = d.lin([(0, "#b0906e"), (1, "#7a5e44")])
    d.add(f'<rect x="0" y="800" width="{W}" height="280" fill="{fl}"/>')
    d.add(stone_blocks(r, 0, 800, W, H, 160, 60, "#a08060", "#b8987a", "#7a5e44", 0.4))
    # flour sacks left and a dusting of flour
    for x, y in ((1600, 1010), (1760, 1030), (1690, 930)):
        d.add(sack(d, x, y, 130, 140, "#f2ead8", "#c8bca0", "#8a6a4a"))
    d.add(f'<ellipse cx="1500" cy="1040" rx="160" ry="30" fill="#fbf6ee" opacity="0.5"/>')
    # paw prints leading to a little hole at the back
    for k in range(7):
        x, y = 560 + k * 120, 1000 - k * 30
        d.add(f'<g opacity="0.75"><ellipse cx="{x}" cy="{y}" rx="16" ry="12" fill="#fbf6ee"/>'
              + "".join(f'<circle cx="{x + dx}" cy="{y - 16}" r="5" fill="#fbf6ee"/>' for dx in (-12, 0, 12)) + '</g>')
    d.add(f'<path d="{arch_path(1840, 1910, 740, 800)}" fill="#2a1c14"/>')
    d.add(lantern(d, 760, 60, 260, 1.0))
    return d.svg(vignette=0.32)


def scene_lake_race():
    """The Great Race: the lake shore at the start line, a striped arch with flags, a racing track, crowd tents and
    numbered pennants."""
    d = Doc(1010); r = d.r
    sky(d, "day", (1500, 160))
    hills(d, 520, "#bcd27a", "#9ab85e", 40, 7)
    lake = d.lin([(0, "#6fc3e6"), (1, "#3f8fb8")])
    d.add(f'<path d="M0 560 Q960 520 1920 560 V700 Q960 660 0 700 Z" fill="{lake}"/>')
    for k in range(10):
        d.add(f'<path d="M{100 + k * 180} {600 + (k % 2) * 30} q20 -10 40 0" stroke="#bfeaf7" stroke-width="4" fill="none" stroke-linecap="round"/>')
    ground(d, 700, "#b8d27a", "#7fa850", 12)
    # the track: a wide sandy curve with lane lines
    path_ribbon(d, [(-80, 1060), (500, 900), (1100, 850), (1980, 900)], 220, "#e8c98b", "#b8975e")
    for off in (-40, 40):
        d.add(f'<path d="{smooth([(-80, 1060 + off), (500, 900 + off), (1100, 850 + off), (1980, 900 + off)], closed=False)}" stroke="#fff" stroke-width="5" fill="none" stroke-dasharray="30 20" opacity="0.8"/>')
    # start arch
    ax = 1280
    for x in (ax - 200, ax + 200):
        d.add(f'<rect x="{x - 16}" y="600" width="32" height="300" fill="#fbf6ee" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>')
        for k in range(6):
            d.add(f'<rect x="{x - 16}" y="{610 + k * 50}" width="32" height="24" fill="#e23b3b"/>')
    d.add(f'<path d="M{ax - 220} 600 Q{ax} 520 {ax + 220} 600 L{ax + 220} 640 Q{ax} 560 {ax - 220} 640 Z" fill="#ffd34d" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/>')
    d.add(f'<rect x="{ax - 200}" y="880" width="400" height="16" fill="#fbf6ee"/>' + "".join(f'<rect x="{ax - 200 + k * 40}" y="880" width="20" height="8" fill="#2a2a2a"/><rect x="{ax - 180 + k * 40}" y="888" width="20" height="8" fill="#2a2a2a"/>' for k in range(10)))
    # tents
    for x, c in ((1560, "#3a8ad6"), (1790, "#e0567a")):
        d.add(f'<path d="M{x - 110} 760 L{x} 620 L{x + 110} 760 Z" fill="{c}" stroke="{INK}" stroke-width="4" stroke-opacity="0.6"/><path d="M{x - 30} 760 L{x} 690 L{x + 30} 760 Z" fill="#2a2a3a" opacity="0.6"/>')
    # pennants with number dots (one to five dots, no digits)
    for k in range(5):
        x = 520 + k * 110
        d.add(f'<path d="M{x} 760 v-150" stroke="#8a5a32" stroke-width="6"/><path d="M{x} 612 l70 22 l-70 22 Z" fill="{["#e23b3b", "#ffd34d", "#3fae52", "#3a8ad6", "#8a5ad6"][k]}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/>')
        for j in range(k + 1):
            d.add(f'<circle cx="{x + 12 + (j % 3) * 14}" cy="{626 + (j // 3) * 14}" r="4" fill="#fff"/>')
    return finish(d)


def scene_winter_market():
    """Pennywhistle in winter: snowy stalls with warm lanterns, a knitting stall with striped scarves, a gift stall,
    and the winter road climbing north between pines."""
    d = Doc(1011); r = d.r
    sky(d, "dusk")
    hills(d, 560, "#e8eef6", "#cfd8e6", 40, 9)
    for x in (1420, 1560, 1700, 1820):
        d.add(pine(x, 640, 0.9, "#3f6e5a", "#2f5a48"))
        d.add(f'<path d="M{x - 30} 442 C{x - 20} 420 {x - 6} 388 {x} 384 C{x + 6} 388 {x + 20} 420 {x + 30} 442 C{x + 16} 434 {x + 8} 448 {x} 440 C{x - 8} 448 {x - 16} 434 {x - 30} 442 Z" fill="#fbfdff"/>'
              f'<path d="M{x - 52} 500 C{x - 30} 486 {x + 30} 486 {x + 52} 500 C{x + 30} 494 {x + 10} 506 {x} 498 C{x - 12} 506 {x - 30} 494 {x - 52} 500 Z" fill="#fbfdff" opacity="0.9"/>')
    g = d.lin([(0, "#f2f6fb"), (1, "#c8d4e4")])
    d.add(f'<path d="M0 760 Q480 748 960 768 Q1440 784 1920 754 L1920 {H} L0 {H} Z" fill="{g}"/>')
    path_ribbon(d, [(-60, 1000), (600, 900), (1300, 780), (1700, 640)], 150, "#e6ecf4", "#b8c4d6")
    cols = ["#e23b3b", "#3fae9a", "#ffd34d"]
    d.add('<g transform="translate(1180 780) scale(0.72) translate(-1180 -780) translate(0 -40)">')
    for i, x in enumerate((760, 1040, 1320)):
        d.add(ground_shadow(d, x + 130, 784, 140, 14))
        d.add(f'<rect x="{x}" y="640" width="220" height="140" fill="#c9a06a" stroke="{INK}" stroke-width="4" stroke-opacity="0.5"/>')
        for k in range(7):
            c = cols[i] if k % 2 == 0 else "#fff3dc"
            d.add(f'<path d="M{x - 10 + k * 34} 614 h34 l-6 54 h-22 Z" fill="{c}" stroke="{INK}" stroke-width="2" stroke-opacity="0.4"/>')
        d.add(f'<path d="M{x - 14} 612 Q{x + 110} 590 {x + 234} 612 L{x + 234} 622 Q{x + 110} 600 {x - 14} 622 Z" fill="#fff"/>')
        d.add(lantern(d, x + 110, 560, 640, 0.8))
    # wares: scarves, gifts, mugs
    for k in range(4):
        d.add(f'<path d="M{790 + k * 46} 660 v80" stroke="{["#e23b3b", "#3a8ad6", "#e0567a", "#3fae52"][k]}" stroke-width="22"/>' + "".join(f'<path d="M{780 + k * 46} {670 + j * 20} h22" stroke="#fff" stroke-width="5"/>' for j in range(4)))
    for k in range(3):
        x = 1070 + k * 60
        d.add(f'<rect x="{x}" y="710" width="46" height="46" rx="4" fill="{["#3fae52", "#e0567a", "#3a8ad6"][k]}" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/><path d="M{x + 23} 710 v46 M{x} 733 h46" stroke="#ffd34d" stroke-width="6"/>')
    for k in range(4):
        x = 1350 + k * 46
        d.add(f'<rect x="{x}" y="726" width="32" height="34" rx="6" fill="#fbf6ee" stroke="{INK}" stroke-width="3" stroke-opacity="0.6"/><path d="M{x + 8} 720 q4 -14 0 -24" stroke="#fff" stroke-width="4" fill="none" opacity="0.7"/>')
    d.add('</g>')
    # snowman, right (away from the hero's corner)
    sx = 1680
    d.add(ground_shadow(d, sx + 18, 858, 74, 12))
    d.add(f'<circle cx="{sx}" cy="800" r="60" fill="#fff" stroke="#a8b8cc" stroke-width="4"/><circle cx="{sx}" cy="710" r="42" fill="#fff" stroke="#a8b8cc" stroke-width="4"/>'
          f'<path d="M{sx} 712 l30 6 l-30 6 Z" fill="#f08a20"/><circle cx="{sx - 12}" cy="700" r="5" fill="#2a2a2a"/><circle cx="{sx + 12}" cy="700" r="5" fill="#2a2a2a"/>'
          f'<path d="M{sx - 38} 740 Q{sx} 756 {sx + 38} 740" stroke="#e23b3b" stroke-width="10" fill="none"/>')
    for _ in range(70):
        d.add(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, H):.0f}" r="{r.uniform(2, 6):.1f}" fill="#fff" opacity="0.8"/>')
    return finish(d, 0.22)


def scene_frost_hollow():
    """The Frost Hollow: an ice cave lit blue from within, icicles, a frozen floor to slide on with snowflake
    patterns, and the moon showing through a hole in the roof."""
    d = Doc(1012); r = d.r
    bg = d.lin([(0, "#2a3a6a"), (1, "#5a7aa8")])
    d.add(f'<rect width="{W}" height="{H}" fill="{bg}"/>')
    d.add(f'<circle cx="1360" cy="150" r="54" fill="#fbf8ff"/><circle cx="1340" cy="136" r="10" fill="#e6e2f4"/><circle cx="1376" cy="168" r="7" fill="#e6e2f4"/>')
    d.add(glow(d, 1360, 160, 260, "#cfe6ff", 0.4))
    # cave walls: pale ice blobs
    for side, x in ((-1, 0), (1, W)):
        for k in range(6):
            cx, cy = x - side * r.uniform(40, 260), 120 + k * 150
            pts = blob_pts(r, cx, cy, r.uniform(140, 220), r.uniform(80, 130), 10, 0.18)
            d.add(f'<path d="{smooth(pts)}" fill="{r.choice(["#bfe0f6", "#a8d0ee", "#d8eefc"])}" stroke="#7aa8d0" stroke-width="4"/>')
    d.add(stalactites(r, 0, 700, 0, 30, 80, "#d8eefc", "#7aa8d0", (90, 160)))
    d.add(stalactites(r, 1560, W, 0, 30, 80, "#d8eefc", "#7aa8d0", (90, 160)))
    # ice floor with snowflake marks
    floor = d.lin([(0, "#cfe8fa"), (1, "#9ccaec")])
    d.add(f'<path d="M0 760 Q960 700 1920 760 V1080 H0 Z" fill="{floor}" stroke="#7aa8d0" stroke-width="5"/>')
    for x, y in ((700, 880), (1000, 940), (1300, 860), (1600, 960)):
        for k in range(6):
            a = k * math.pi / 3
            d.add(f'<path d="M{x} {y} l{40 * math.cos(a):.0f} {14 * math.sin(a):.0f}" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity="0.8"/>')
    for k in range(4):
        d.add(f'<path d="M{200 + k * 380} 820 q140 -14 280 0" stroke="#fff" stroke-width="6" fill="none" opacity="0.6" stroke-linecap="round"/>')
    d.add(motes(r, 50, 0, W, 0, 760, "#ffffff", 2, 4))
    return d.svg(vignette=0.35, vig_color="#0e1430")


# ------------------------------------------------------------------------------ winter versions

def snow_over(svg, seed=5, ground_y=760, tint=0.0):
    """Lays winter over a finished scene: the painting is washed toward snow (frost()), then a few soft drifts along
    the very bottom and falling flakes go on top. Grass and trees turn snowy white-blue, so nothing green shows."""
    import random
    r = random.Random(seed)
    o = []
    for _ in range(14):
        x, y = r.uniform(0, W), r.uniform(H - 90, H)
        rx, ry = r.uniform(90, 200), r.uniform(16, 30)
        # a soft drift: a cool shadow pool, a mound with a curved top, and a bright lit crest
        o.append(f'<ellipse cx="{x + rx * 0.12:.0f}" cy="{y + ry * 0.6:.0f}" rx="{rx * 1.05:.0f}" ry="{ry * 0.6:.0f}" fill="#8aa0c0" opacity="0.25"/>'
                 f'<path d="M{x - rx:.0f} {y + ry * 0.5:.0f} C{x - rx * 0.7:.0f} {y - ry:.0f} {x + rx * 0.5:.0f} {y - ry * 1.1:.0f} {x + rx:.0f} {y + ry * 0.5:.0f} Z" fill="#f8fbff" opacity="0.95"/>'
                 f'<path d="M{x - rx * 0.6:.0f} {y - ry * 0.2:.0f} C{x - rx * 0.3:.0f} {y - ry * 0.8:.0f} {x + rx * 0.2:.0f} {y - ry * 0.85:.0f} {x + rx * 0.45:.0f} {y - ry * 0.4:.0f}" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>'
                 f'<path d="M{x - rx * 0.2:.0f} {y + ry * 0.4:.0f} C{x + rx * 0.2:.0f} {y + ry * 0.1:.0f} {x + rx * 0.6:.0f} {y + ry * 0.1:.0f} {x + rx * 0.9:.0f} {y + ry * 0.45:.0f}" fill="none" stroke="#c4d2e6" stroke-width="5" stroke-linecap="round" opacity="0.8"/>')
    for _ in range(110):
        o.append(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, H):.0f}" r="{r.uniform(2, 6):.1f}" fill="#fff" opacity="0.85"/>')
    return frost(svg, "".join(o))


def frost(svg, over, snow=0.55):
    """Turns a finished painting to winter. Anything green (grass, leaves, hills) is painted over with snow whose
    shade follows the colour underneath, so hills and trees keep their shape and outlines stay crisp; everything
    else (sky, water, paths, tents, the fire) only cools a little, so water reads as ice and nothing fades into fog.
    Then [over] goes on top. [snow] is how strongly the whole picture cools."""
    head, rest = svg.split("</defs>", 1)
    body, tail = rest[:rest.rindex("</svg>")], "</svg>"
    lum = (0.30, 0.55, 0.15)
    def row(scale, add):
        return " ".join(str(round(c * scale, 3)) for c in lum) + f" 0 {add}"
    # white-blue snow, shaded by the pixel's own brightness; opaque where the pixel is green
    mask = " ".join([row(0.42, 0.6), row(0.42, 0.63), row(0.36, 0.72), "-1.9 3.8 -1.9 0 -0.12"])
    k = snow * 0.3
    cool = f"{1 - k} 0 0 0 {round(k * 0.85, 3)} 0 {1 - k} 0 0 {round(k * 0.92, 3)} 0 0 {1 - k} 0 {k} 0 0 0 1 0"
    filt = ('<filter id="winterwash" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
            f'<feColorMatrix in="SourceGraphic" type="matrix" values="{mask}" result="snow"/>'
            '<feComposite in="snow" in2="SourceGraphic" operator="over" result="snowed"/>'
            f'<feColorMatrix in="snowed" type="matrix" values="{cool}"/></filter>')
    return f'{head}{filt}</defs><g filter="url(#winterwash)">{body}</g>{over}{tail}'


def scene_camp_winter():
    """Camp under snow: the summer painting (same tent and fire, which sit at the back of the hero's patch so the
    hero is always by the fire at camp) washed to snow, without the summer flowers, and with snow caps on the two
    side trees. The camp fire stays orange-warm after the wash."""
    caps = ""
    for k, (cx, cy, rr) in enumerate(((-20, 532, 216), (1960, 538, 204))):  # the frame trees' crowns (tree(), s 1.8 / 1.7)
        caps += (f'<clipPath id="cap{k}"><circle cx="{cx}" cy="{cy}" r="{rr}"/></clipPath><g clip-path="url(#cap{k})">'
                 f'<path d="M{cx - rr} {cy - rr * 0.45} Q{cx - rr * 0.5} {cy - rr * 0.3} {cx} {cy - rr * 0.42} Q{cx + rr * 0.5} {cy - rr * 0.3} {cx + rr} {cy - rr * 0.45} V{cy - rr} H{cx - rr} Z" fill="#f8fbff"/></g>'
                 f'<path d="M{cx - rr * 0.9} {cy - rr * 0.44} Q{cx - rr * 0.5} {cy - rr * 0.3} {cx} {cy - rr * 0.42} Q{cx + rr * 0.5} {cy - rr * 0.3} {cx + rr * 0.9} {cy - rr * 0.44}" stroke="#a8bcd4" stroke-width="5" fill="none" opacity="0.7"/>')
    svg = snow_over(ds.scene_camp(flowers=False), seed=5, ground_y=820)
    return svg.replace("</svg>", caps + "</svg>")


def scene_lair_peak_winter():
    """Dragon's Peak in winter, for the Lost Baby Dragon: the same mountains and cave as the summer painting, but
    the meadow is deep snow, the road up is a trodden track in it, and the rocks wear snow caps."""
    import random
    d = Doc(934); r = d.r
    sky(d, "dusk", (260, 460))
    mountain(d, 1420, 900, 1500, 860, ("#9a82b8", "#6a5288"))
    mountain(d, 360, 900, 900, 400, ("#b8a0cc", "#8a72a6"))
    d.add(f'<path d="M1360 330 Q1420 270 1480 330 L1500 400 Q1420 370 1340 400 Z" fill="#17101f"/>')
    d.add(glow(d, 1420, 380, 150, "#ff9a4a", 0.55))
    for k in range(5):
        d.add(f'<circle cx="{1440 + k * 26}" cy="{250 - k * 50}" r="{18 + k * 8}" fill="#6a5a6a" opacity="{0.6 - k * 0.1:.2f}"/>')
    # snow on the lower slopes, then the snowy meadow
    d.add(f'<path d="M0 860 Q300 800 700 820 Q1100 760 1500 800 Q1760 820 1920 790 L1920 900 L0 900 Z" fill="#e6eef8" opacity="0.9"/>')
    sg = d.lin([(0, "#f6f9fd"), (0.6, "#e2eaf4"), (1, "#c6d4e6")])
    d.add(f'<path d="M0 840 Q480 810 960 848 Q1440 876 1920 834 L1920 {H} L0 {H} Z" fill="{sg}" stroke="#a8bcd4" stroke-width="4" stroke-opacity="0.6"/>')
    for _ in range(9):
        x, y = r.uniform(0, W), r.uniform(900, 1060)
        d.add(f'<path d="M{x - 120:.0f} {y:.0f} Q{x:.0f} {y - 26:.0f} {x + 120:.0f} {y:.0f}" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.8" stroke-linecap="round"/>'
              f'<path d="M{x - 100:.0f} {y + 8:.0f} Q{x:.0f} {y - 10:.0f} {x + 100:.0f} {y + 8:.0f}" stroke="#b8c8dc" stroke-width="4" fill="none" opacity="0.5" stroke-linecap="round"/>')
    # the road up is a trodden track in the snow, with footprints
    path_ribbon(d, [(300, 1070), (800, 950), (1200, 760), (1380, 560), (1420, 420)], 90, "#d6dfea", "#a4b4c8")
    for k in range(10):
        t = k / 10
        x, y = 360 + t * 760, 1050 - t * 260
        d.add(f'<ellipse cx="{x + (12 if k % 2 else -12):.0f}" cy="{y:.0f}" rx="7" ry="4" fill="#9aaac0" opacity="0.7"/>')
    for x, y in [(170, 960), (1700, 940), (1800, 1020)]:
        d.add(f'<ellipse cx="{x}" cy="{y}" rx="46" ry="26" fill="#8f8a9a" stroke="{INK}" stroke-width="3" stroke-opacity="0.4"/>'
              f'<path d="M{x - 44} {y - 6} Q{x - 30} {y - 34} {x} {y - 30} Q{x + 30} {y - 34} {x + 44} {y - 6} Q{x} {y - 16} {x - 44} {y - 6} Z" fill="#f8fbff" stroke="#a8bcd4" stroke-width="3"/>')
        d.add(f'<ellipse cx="{x + 8}" cy="{y + 24}" rx="50" ry="8" fill="#8aa0c0" opacity="0.35"/>')
    for x, y, c in [(1376, 404, "#ffd34d"), (1398, 412, "#ffe08a"), (1446, 408, "#ffd34d"), (1466, 400, "#9fe0ff"), (1424, 414, "#ff9fb8")]:
        d.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" stroke="{INK}" stroke-width="2" stroke-opacity="0.6"/>')
    for x, y in [(1360, 360), (1490, 370), (1420, 330)]:
        d.add(sparkle(x, y, 12, "#fff6c2"))
    fr = random.Random(6)
    for _ in range(110):
        d.add(f'<circle cx="{fr.uniform(0, W):.0f}" cy="{fr.uniform(0, H):.0f}" r="{fr.uniform(2, 6):.1f}" fill="#fff" opacity="0.85"/>')
    return finish(d, 0.3)


def scene_world_map_winter():
    """The map under snow, for the Winter Market and the last story: painted snowy (worldmap winter=True) with falling flakes."""
    import random
    r = random.Random(8)
    import worldmap
    svg = worldmap.scene_world_map(winter=True)
    o = []
    for _ in range(140):
        o.append(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, H):.0f}" r="{r.uniform(2, 5):.1f}" fill="#fff" opacity="0.8"/>')
    return svg[:svg.rindex("</svg>")] + "".join(o) + "</svg>"


def scenes() -> dict:
    out = {}
    for n in ("castle_whisperwood castle_kitchen undercroft tapestry_hall inkdeep storybook_ball goblin_hills "
              "goblin_throne bakery_cellars lake_race winter_market frost_hollow camp_winter lair_peak_winter "
              "world_map_winter").split():
        out[f"scene_{n}"] = globals()[f"scene_{n}"]()
    return out
