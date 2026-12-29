"""The painted map of Whisperwood, built from reusable <defs> components.

Every asset type is drawn once as a component in <defs> (trees, pines, mountains, hills, tufts, flowers,
pebbles, reeds, ripples, stepping stones...) and placed with <use>, so each one can carry rich internal
detail: a soft rgb(20, 40, 20) ground shadow, layered foliage or snow, a light side and a shade side,
and outlines tinted from its own colours. The places the story visits are drawn as one-off landmark
groups with warmer light, stronger edges and a soft halo, so they stand out from the background scenery.

Positions are the game's own: a location at (x, y) in the kingdom is at (x * 1920, y * 1080) here.
"""
import math
import random

from dungeon_scenes import Doc, W, H, smooth, blob_pts, glow, sparkle

SH = 'fill="rgb(20,40,20)" fill-opacity="0.2"'  # the ground shadow colour, rgba(20, 40, 20, 0.2)

# a warm pastel / earthy palette
SEA = ("#9fd0d2", "#78b3c2")
SAND = "#efdcae"
SAND_EDGE = "#d9bf86"
GRASS = ("#c8da92", "#b2cc7e", "#9fbd6c")
MEADOW = "#d6e3a2"
FOREST_FLOOR = "#93b06a"
DIRT = "#dcbf8f"
DIRT_EDGE = "#c3a271"
WATER = "#8ccbd8"
WATER_DEEP = "#64a7bd"
WATER_EDGE = "#4f8ea6"
FOAM = "#f3faf4"
LEAF = [("#6f9a58", "#86b064", "#a6c97a"), ("#7aa25a", "#93b967", "#b5d084"), ("#65905a", "#7ea866", "#9cc27c")]
PINE = [("#4f7d57", "#5f8f63", "#7aa878"), ("#567f52", "#6a945f", "#86ae74")]
TRUNK = "#8a6446"
ROCK = ("#c2b2c8", "#a593b0", "#8a789a")
SNOW = ("#fffaf2", "#c9d3e8")


def L(pt):
    return f"{pt[0]:.1f} {pt[1]:.1f}"


# ------------------------------------------------------------------ curve sampling (for river banks, foam, reeds)
def catmull(pts, steps=14):
    """Points along the same Catmull-Rom curve that smooth() draws (open), with unit normals."""
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, n - 1)]
        for k in range(steps):
            t = k / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    res = []
    for i, (x, y) in enumerate(out):
        a, b = out[max(i - 1, 0)], out[min(i + 1, len(out) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        res.append((x, y, -dy / m, dx / m))
    return res


# ------------------------------------------------------------------ components
def blob(r, cx, cy, rx, ry, n=9, jit=0.1, rot=0.0):
    return smooth(blob_pts(r, cx, cy, rx, ry, n, jit, rot))


def comp_tree(r, cid, leaf, s=1.0):
    """A round leafy tree: trunk with a root flare, four foliage clusters (back, two sides, a lit crown),
    leaf flecks, and a soft shadow thrown down-right onto the ground."""
    dk, md, lt = leaf
    edge = "#4f6e3c"
    o = [f'<g id="{cid}">',
         f'<ellipse cx="{10 * s:.1f}" cy="{3 * s:.1f}" rx="{30 * s:.1f}" ry="{8 * s:.1f}" {SH} filter="url(#msoft)"/>',
         f'<path d="M{-6 * s:.1f} 0 C{-3 * s:.1f} {-8 * s:.1f} {-5 * s:.1f} {-20 * s:.1f} {-3 * s:.1f} {-30 * s:.1f} '
         f'L{3 * s:.1f} {-30 * s:.1f} C{5 * s:.1f} {-20 * s:.1f} {3 * s:.1f} {-8 * s:.1f} {7 * s:.1f} 0 '
         f'C{3 * s:.1f} {1.5 * s:.1f} {-3 * s:.1f} {1.5 * s:.1f} {-6 * s:.1f} 0 Z" fill="{TRUNK}" stroke="#6a4a32" stroke-width="1.5"/>']
    o.append(f'<path d="{blob(r, 2 * s, -44 * s, 26 * s, 21 * s)}" fill="{dk}" stroke="{edge}" stroke-width="2"/>')
    o.append(f'<path d="{blob(r, -13 * s, -38 * s, 17 * s, 15 * s)}" fill="{md}" stroke="{edge}" stroke-width="2"/>')
    o.append(f'<path d="{blob(r, 14 * s, -36 * s, 16 * s, 14 * s)}" fill="{dk}" stroke="{edge}" stroke-width="2"/>')
    o.append(f'<path d="{blob(r, -3 * s, -52 * s, 19 * s, 15 * s)}" fill="{md}" stroke="{edge}" stroke-width="2"/>')
    o.append(f'<path d="{blob(r, -8 * s, -56 * s, 11 * s, 8 * s)}" fill="{lt}" opacity="0.9"/>')
    for _ in range(5):
        x, y = r.uniform(-18, 18) * s, r.uniform(-58, -32) * s
        o.append(f'<path d="M{x:.1f} {y:.1f} c{2 * s:.1f} {-3 * s:.1f} {5 * s:.1f} {-3 * s:.1f} {6 * s:.1f} 0" fill="none" stroke="{lt}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
    o.append('</g>')
    return "".join(o)


def comp_pine(cid, pal, s=1.0, snow=False):
    """A soft pine: three rounded tiers with scalloped hems, a lit left side and a shadow on the ground."""
    dk, md, lt = pal
    edge = "#3e6247"
    o = [f'<g id="{cid}">',
         f'<ellipse cx="{9 * s:.1f}" cy="{2 * s:.1f}" rx="{22 * s:.1f}" ry="{6 * s:.1f}" {SH} filter="url(#msoft)"/>',
         f'<path d="M{-3.5 * s:.1f} 0 L{-3 * s:.1f} {-14 * s:.1f} L{3 * s:.1f} {-14 * s:.1f} L{4 * s:.1f} 0 Z" fill="{TRUNK}"/>']
    caps = []
    for k, (y0, w, h) in enumerate([(-10, 22, 30), (-24, 17, 26), (-37, 12, 22)]):
        y0, w, h = y0 * s, w * s, h * s
        top = y0 - h
        body = (f"M{-w:.1f} {y0:.1f} C{-w * 0.55:.1f} {y0 + 5 * s:.1f} {-w * 0.2:.1f} {y0 + 1 * s:.1f} 0 {y0 + 4 * s:.1f} "
                f"C{w * 0.2:.1f} {y0 + 1 * s:.1f} {w * 0.55:.1f} {y0 + 5 * s:.1f} {w:.1f} {y0:.1f} "
                f"C{w * 0.6:.1f} {y0 - h * 0.35:.1f} {w * 0.18:.1f} {top + 3 * s:.1f} 0 {top:.1f} "
                f"C{-w * 0.18:.1f} {top + 3 * s:.1f} {-w * 0.6:.1f} {y0 - h * 0.35:.1f} {-w:.1f} {y0:.1f} Z")
        o.append(f'<path d="{body}" fill="{dk if k == 0 else md}" stroke="{edge}" stroke-width="1.8" stroke-linejoin="round"/>')
        o.append(f'<path d="M{-w * 0.8:.1f} {y0 - 1 * s:.1f} C{-w * 0.5:.1f} {y0 - h * 0.4:.1f} {-w * 0.2:.1f} {top + h * 0.25:.1f} {-1 * s:.1f} {top + 2 * s:.1f} '
                 f'C{-w * 0.15:.1f} {top + h * 0.5:.1f} {-w * 0.3:.1f} {y0 - h * 0.15:.1f} {-w * 0.45:.1f} {y0 + 1 * s:.1f} Z" fill="{lt}" opacity="0.55"/>')
        if snow:
            o.append(f'<path d="M{-w * 0.55:.1f} {y0 - h * 0.45:.1f} C{-w * 0.3:.1f} {top + h * 0.2:.1f} {-w * 0.1:.1f} {top:.1f} 0 {top:.1f} C{w * 0.1:.1f} {top:.1f} {w * 0.3:.1f} {top + h * 0.2:.1f} {w * 0.55:.1f} {y0 - h * 0.45:.1f} '
                     f'C{w * 0.3:.1f} {y0 - h * 0.38:.1f} {w * 0.1:.1f} {y0 - h * 0.5:.1f} 0 {y0 - h * 0.42:.1f} C{-w * 0.1:.1f} {y0 - h * 0.5:.1f} {-w * 0.3:.1f} {y0 - h * 0.38:.1f} {-w * 0.55:.1f} {y0 - h * 0.45:.1f} Z" fill="#fbfdff" stroke="#b8c8d8" stroke-width="1"/>')
    o.append('</g>')
    return "".join(o)


def comp_mountain(cid, w, h, pal=ROCK, snow=True, cap=0.34):
    """A rounded mountain: soft cubic slopes into a rounded peak, a shaded right flank, two creases, a two-layer snow
    cap with a scalloped hem (blue-grey under, cream on top), and a broad shadow at its foot."""
    lt, md, dk = pal
    hw = w / 2
    ridge = [(-hw, 4), (-hw * 0.84, -h * 0.26), (-hw * 0.6, -h * 0.62), (-hw * 0.32, -h * 0.9), (-hw * 0.06, -h * 1.0),
             (hw * 0.14, -h * 0.98), (hw * 0.4, -h * 0.86), (hw * 0.64, -h * 0.58), (hw * 0.86, -h * 0.24), (hw, 4)]
    body = smooth([(hw * 1.0, 14)] + ridge + [(-hw * 1.0, 14)])
    outline = smooth(ridge, closed=False)
    o = [f'<g id="{cid}">',
         f'<clipPath id="{cid}c"><path d="{body}"/></clipPath>',
         f'<ellipse cx="{hw * 0.12:.1f}" cy="{2:.1f}" rx="{hw * 1.05:.1f}" ry="{h * 0.08 + 6:.1f}" {SH} filter="url(#msoft)"/>',
         f'<path d="{body}" fill="url(#rockg)"/>',
         f'<g clip-path="url(#{cid}c)">',
         # shade flank
         f'<path d="M{hw * 0.05:.1f} {-h * 1.05:.1f} C{hw * 0.02:.1f} {-h * 0.62:.1f} {hw * 0.2:.1f} {-h * 0.3:.1f} {hw * 0.14:.1f} 0 L{hw * 1.1:.1f} 0 L{hw * 1.1:.1f} {-h * 1.1:.1f} Z" fill="{dk}" opacity="0.5"/>',
         # lit left slope
         f'<path d="M{-hw:.1f} 0 C{-hw * 0.6:.1f} {-h * 0.3:.1f} {-hw * 0.36:.1f} {-h * 0.78:.1f} {-hw * 0.12:.1f} {-h * 0.95:.1f} C{-hw * 0.3:.1f} {-h * 0.6:.1f} {-hw * 0.5:.1f} {-h * 0.3:.1f} {-hw * 0.55:.1f} 0 Z" fill="{lt}" opacity="0.55"/>',
         # creases
         f'<path d="M{-hw * 0.3:.1f} {-h * 0.55:.1f} C{-hw * 0.32:.1f} {-h * 0.38:.1f} {-hw * 0.22:.1f} {-h * 0.25:.1f} {-hw * 0.28:.1f} {-h * 0.1:.1f}" fill="none" stroke="{dk}" stroke-width="2.5" stroke-linecap="round" opacity="0.45"/>',
         f'<path d="M{hw * 0.42:.1f} {-h * 0.45:.1f} C{hw * 0.38:.1f} {-h * 0.3:.1f} {hw * 0.48:.1f} {-h * 0.18:.1f} {hw * 0.44:.1f} {-h * 0.05:.1f}" fill="none" stroke="{dk}" stroke-width="2.5" stroke-linecap="round" opacity="0.4"/>']
    if snow:
        y = -h * (1 - cap)
        hem = lambda dy, k: (f"M{-hw * 0.9:.1f} {y + dy:.1f} "
                             f"C{-hw * 0.55:.1f} {y + dy + h * 0.06:.1f} {-hw * 0.4:.1f} {y + dy - h * 0.05 * k:.1f} {-hw * 0.22:.1f} {y + dy + h * 0.05:.1f} "
                             f"S{hw * 0.02:.1f} {y + dy - h * 0.06 * k:.1f} {hw * 0.16:.1f} {y + dy + h * 0.06:.1f} "
                             f"S{hw * 0.42:.1f} {y + dy - h * 0.04:.1f} {hw * 0.9:.1f} {y + dy:.1f} L{hw:.1f} {-h * 1.1:.1f} L{-hw:.1f} {-h * 1.1:.1f} Z")
        o.append(f'<path d="{hem(h * 0.04, 1)}" fill="{SNOW[1]}"/>')
        o.append(f'<path d="{hem(0, 1.2)}" fill="{SNOW[0]}"/>')
        o.append(f'<path d="M{hw * 0.08:.1f} {-h * 1.02:.1f} C{hw * 0.06:.1f} {-h * 0.86:.1f} {hw * 0.16:.1f} {y + h * 0.04:.1f} {hw * 0.2:.1f} {y + h * 0.08:.1f} L{hw:.1f} {y:.1f} L{hw:.1f} {-h * 1.1:.1f} Z" fill="{SNOW[1]}" opacity="0.75"/>')
    o.append('</g>')
    o.append(f'<path d="{outline}" fill="none" stroke="{dk}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" opacity="0.8"/>')
    # a rock ledge on the lit side
    o.append(f'<path d="M{-hw * 0.5:.1f} {-h * 0.3:.1f} C{-hw * 0.4:.1f} {-h * 0.34:.1f} {-hw * 0.22:.1f} {-h * 0.33:.1f} {-hw * 0.12:.1f} {-h * 0.28:.1f}" fill="none" stroke="{lt}" stroke-width="3" stroke-linecap="round" opacity="0.8"/>')
    o.append('</g>')
    return "".join(o)


def comp_hill(cid, w, h, col=GRASS[1]):
    """A soft rolling hill: a cubic mound with a lit crown, a shaded foot and a shadow."""
    hw = w / 2
    body = f"M{-hw:.1f} 0 C{-hw * 0.6:.1f} {-h * 0.15:.1f} {-hw * 0.4:.1f} {-h:.1f} 0 {-h:.1f} S{hw * 0.6:.1f} {-h * 0.15:.1f} {hw:.1f} 0 Z"
    return (f'<g id="{cid}"><ellipse cx="{hw * 0.15:.1f}" cy="2" rx="{hw:.1f}" ry="{h * 0.16 + 4:.1f}" {SH} filter="url(#msoft)"/>'
            f'<path d="{body}" fill="{col}" stroke="#8aa45e" stroke-width="2"/>'
            f'<path d="M{-hw * 0.55:.1f} {-h * 0.45:.1f} C{-hw * 0.35:.1f} {-h * 0.9:.1f} {hw * 0.05:.1f} {-h * 0.98:.1f} {hw * 0.3:.1f} {-h * 0.72:.1f} '
            f'C{hw * 0.05:.1f} {-h * 0.8:.1f} {-hw * 0.3:.1f} {-h * 0.7:.1f} {-hw * 0.55:.1f} {-h * 0.45:.1f} Z" fill="#e3edb6" opacity="0.7"/>'
            f'<path d="M{-hw * 0.2:.1f} {-h * 0.05:.1f} C{hw * 0.1:.1f} {-h * 0.3:.1f} {hw * 0.5:.1f} {-h * 0.3:.1f} {hw * 0.85:.1f} {-h * 0.04:.1f}" fill="none" stroke="#8aa45e" stroke-width="3" stroke-linecap="round" opacity="0.4"/></g>')


def comp_details():
    """The micro details scattered over empty ground and water."""
    return "".join([
        # grass tuft
        '<g id="tuft"><path d="M-6 0 C-6 -5 -8 -9 -10 -11 M-1 0 C-1 -6 0 -11 1 -14 M4 0 C5 -5 7 -8 10 -10" fill="none" stroke="#7f9e57" stroke-width="2" stroke-linecap="round"/></g>',
        '<g id="tuft2"><path d="M-5 0 C-5 -4 -6 -7 -8 -9 M0 0 C0 -5 1 -9 2 -11 M4 0 C4 -3 6 -6 8 -7" fill="none" stroke="#99b56b" stroke-width="2" stroke-linecap="round"/></g>',
        # wildflowers (five petals round a warm centre)
        *[f'<g id="fl{k}"><path d="M0 0 C0 -3 1 -6 0 -9" fill="none" stroke="#7f9e57" stroke-width="1.6"/>'
          + "".join(f'<circle cx="{3.2 * math.cos(a * math.pi / 2.5):.1f}" cy="{-10 + 3.2 * math.sin(a * math.pi / 2.5):.1f}" r="2.4" fill="{c}"/>' for a in range(5))
          + '<circle cx="0" cy="-10" r="1.6" fill="#e6a94a"/></g>'
          for k, c in enumerate(["#fbf3e2", "#f6c6cf", "#f3dc8a", "#d4c3ec"])],
        # pebbles
        f'<g id="pebbles"><ellipse cx="2" cy="1" rx="9" ry="3" {SH}/><ellipse cx="-3" cy="-2" rx="6" ry="4" fill="#c9bfb0" stroke="#9e9080" stroke-width="1.2"/>'
        '<ellipse cx="5" cy="-1" rx="4" ry="3" fill="#d8d0c2" stroke="#9e9080" stroke-width="1.2"/><ellipse cx="-4" cy="-3.5" rx="2.5" ry="1.2" fill="#f1ebe0"/></g>',
        # stepping stone
        f'<g id="stone"><ellipse cx="1.5" cy="2" rx="10" ry="4.5" {SH}/><ellipse cx="0" cy="0" rx="10" ry="5.5" fill="#d1c8bb" stroke="#9e9080" stroke-width="1.4"/><ellipse cx="-2" cy="-1.5" rx="5" ry="2" fill="#efe9de"/></g>',
        # reeds at a water edge
        '<g id="reeds"><path d="M-4 0 C-4 -8 -6 -14 -8 -20 M0 0 C0 -9 1 -17 2 -24 M4 0 C5 -7 7 -12 10 -16" fill="none" stroke="#6f8f4c" stroke-width="2" stroke-linecap="round"/>'
        '<ellipse cx="2" cy="-23" rx="1.8" ry="4" fill="#9a6a44"/><ellipse cx="-7.5" cy="-19" rx="1.6" ry="3.4" fill="#9a6a44"/></g>',
        # water ripple and sea wave
        f'<g id="ripple"><path d="M-12 0 C-6 -4 6 -4 12 0" fill="none" stroke="{FOAM}" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>'
        f'<path d="M-6 5 C-2 3 2 3 6 5" fill="none" stroke="{FOAM}" stroke-width="2" stroke-linecap="round" opacity="0.55"/></g>',
        f'<g id="wave"><path d="M-22 0 C-16 -7 -8 -7 -2 0 S12 7 18 0" fill="none" stroke="#e4f3f2" stroke-width="3" stroke-linecap="round" opacity="0.8"/></g>',
        # lily pad
        '<g id="lily"><path d="M0 0 m-9 0 a9 5 0 1 0 18 0 a9 5 0 1 0 -18 0" fill="#8fb86a" stroke="#6f9a55" stroke-width="1.2"/><path d="M0 0 L8 -2" stroke="#6f9a55" stroke-width="1.2"/></g>',
        # tiny mushroom
        f'<g id="shroom"><ellipse cx="2" cy="1" rx="6" ry="2" {SH}/><path d="M-1.5 0 L-1 -5 L1 -5 L1.5 0 Z" fill="#f4ead8"/><path d="M-5 -5 C-5 -10 5 -10 5 -5 Z" fill="#d97a62" stroke="#a85a48" stroke-width="1"/>'
        '<circle cx="-1.5" cy="-7.5" r="1" fill="#fbefe0"/><circle cx="2" cy="-6.5" r="0.8" fill="#fbefe0"/></g>',
        # a small bush
        f'<g id="bush"><ellipse cx="4" cy="1" rx="14" ry="4" {SH} filter="url(#msoft)"/><path d="M-12 0 C-15 -8 -8 -14 -3 -11 C-1 -17 8 -16 9 -10 C15 -10 16 -2 12 0 Z" fill="#86ad63" stroke="#5f8447" stroke-width="1.6"/>'
        '<path d="M-6 -9 C-4 -12 0 -12 2 -10" fill="none" stroke="#b7d38a" stroke-width="2" stroke-linecap="round"/><circle cx="5" cy="-6" r="1.5" fill="#e88a7a"/><circle cx="-4" cy="-4" r="1.5" fill="#e88a7a"/></g>',
    ])


# ------------------------------------------------------------------ landmarks (the places, warmer and crisper)
def halo(d, x, y, rx, ry=None, col="#fff0c4", op=0.55):
    return glow(d, x, y, rx, col, op, ry or rx * 0.6)


def castle(d, cx, by, s=0.62):
    """Castle Whisperwood: warm cream stone, terracotta roofs with gold-tipped flags, lit windows."""
    st, st_dk, edge = "#f8e6c2", "#d2ad78", "#8a6440"
    roof, roof_dk = "#6f8fcf", "#4c68a4"
    o = [halo(d, cx, by - 50 * s, 160 * s, 120 * s, "#ffe6a8", 0.7),
         f'<g transform="translate({cx} {by}) scale({s})">',
         f'<ellipse cx="18" cy="6" rx="120" ry="18" {SH} filter="url(#msoft)"/>',
         # rocky knoll it stands on
         '<path d="M-130 10 C-100 -10 -50 -24 0 -24 S100 -10 130 10 Z" fill="#b8c886"/><path d="M-118 8 C-90 -14 -40 -22 0 -22 S90 -14 118 8" fill="none" stroke="#8aa45e" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<path d="M-72 -10 L-72 -66 C-72 -70 72 -70 72 -66 L72 -10 Z" fill="{st}" stroke="{edge}" stroke-width="4" stroke-linejoin="round"/>',
         f'<path d="M30 -66 L72 -66 L72 -10 L30 -10 Z" fill="{st_dk}" opacity="0.6"/>']
    for k in range(7):
        o.append(f'<path d="M{-70 + k * 21} -66 v-12 c0 -3 12 -3 12 0 v12" fill="{st}" stroke="{edge}" stroke-width="3"/>')
    for tx, th, tw in ((-78, 104, 19), (78, 104, 19), (0, 132, 22)):
        o.append(f'<path d="M{tx - tw} -8 L{tx - tw} {-th} C{tx - tw} {-th - 3} {tx + tw} {-th - 3} {tx + tw} {-th} L{tx + tw} -8 Z" fill="{st}" stroke="{edge}" stroke-width="4"/>')
        o.append(f'<path d="M{tx + tw * 0.3} {-th} L{tx + tw} {-th} L{tx + tw} -8 L{tx + tw * 0.3} -8 Z" fill="{st_dk}" opacity="0.6"/>')
        o.append(f'<path d="M{tx - tw - 7} {-th} C{tx - tw * 0.6} {-th - 16} {tx - 6} {-th - 36} {tx} {-th - 46} C{tx + 6} {-th - 36} {tx + tw * 0.6} {-th - 16} {tx + tw + 7} {-th} '
                 f'C{tx + tw * 0.4} {-th + 5} {tx - tw * 0.4} {-th + 5} {tx - tw - 7} {-th} Z" fill="{roof}" stroke="{roof_dk}" stroke-width="4" stroke-linejoin="round"/>')
        o.append(f'<path d="M{tx} {-th - 46} C{tx + 6} {-th - 36} {tx + tw * 0.6} {-th - 16} {tx + tw + 7} {-th} C{tx + tw * 0.5} {-th + 3} {tx + 8} {-th + 2} {tx + 4} {-th} C{tx + 6} {-th - 16} {tx + 3} {-th - 34} {tx} {-th - 46} Z" fill="{roof_dk}" opacity="0.45"/>')
        o.append(f'<path d="M{tx} {-th - 46} v-22" stroke="#7a5a3a" stroke-width="3" stroke-linecap="round"/>'
                 f'<path d="M{tx} {-th - 68} C{tx + 8} {-th - 72} {tx + 14} {-th - 62} {tx + 24} {-th - 64} C{tx + 16} {-th - 58} {tx + 8} {-th - 60} {tx} {-th - 56} Z" fill="#f2c25a" stroke="#c48f2e" stroke-width="1.5"/>')
        o.append(f'<path d="M{tx - 6} {-th + 40} v-10 c0 -8 12 -8 12 0 v10 Z" fill="#ffd98a" stroke="{edge}" stroke-width="2"/>')
    o.append(f'<path d="M-18 -8 v-26 c0 -22 36 -22 36 0 v26 Z" fill="#8a5a3a" stroke="#6a4028" stroke-width="3"/>'
             f'<path d="M0 -50 v42" stroke="#6a4028" stroke-width="2" opacity="0.6"/>'
             f'<path d="M-30 -4 C-14 0 14 0 30 -4" fill="none" stroke="{DIRT_EDGE}" stroke-width="6" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def goblin_den(d, gx, gy):
    """The Goblin Den: a grassy mound with a round glowing door, a crooked sign and a little fence."""
    return "".join([
        halo(d, gx, gy - 30, 120, 70),
        f'<ellipse cx="{gx + 16}" cy="{gy + 4}" rx="100" ry="14" {SH} filter="url(#msoft)"/>',
        f'<path d="M{gx - 92} {gy} C{gx - 70} {gy - 60} {gx - 30} {gy - 96} {gx + 4} {gy - 96} S{gx + 80} {gy - 52} {gx + 92} {gy} Z" fill="#9cc26a"/><path d="M{gx - 92} {gy} C{gx - 70} {gy - 60} {gx - 30} {gy - 96} {gx + 4} {gy - 96} S{gx + 80} {gy - 52} {gx + 92} {gy}" fill="none" stroke="#6f9446" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<path d="M{gx - 60} {gy - 50} C{gx - 40} {gy - 82} {gx - 6} {gy - 92} {gx + 22} {gy - 84} C{gx - 6} {gy - 80} {gx - 34} {gy - 70} {gx - 60} {gy - 50} Z" fill="#cfe39a" opacity="0.8"/>',
        f'<path d="M{gx - 26} {gy} v-22 c0 -32 52 -32 52 0 v22 Z" fill="#5a3e2a" stroke="#3e2a1c" stroke-width="4"/>',
        f'<path d="M{gx - 17} {gy} v-14 c0 -22 34 -22 34 0 v14 Z" fill="#f0a64e"/>',
        f'<circle cx="{gx + 9}" cy="{gy - 12}" r="2.5" fill="#7a4a22"/>',
        f'<path d="M{gx + 54} {gy - 2} C{gx + 52} {gy - 20} {gx + 50} {gy - 34} {gx + 46} {gy - 50}" fill="none" stroke="#8a5a34" stroke-width="6" stroke-linecap="round"/>',
        f'<path d="M{gx + 26} {gy - 64} h40 l9 10 l-9 10 h-40 Z" fill="#f3ddb4" stroke="#a37a4c" stroke-width="3" stroke-linejoin="round" transform="rotate(-12 {gx + 46} {gy - 54})"/>',
        f'<path d="M{gx - 82} {gy - 4} v-16 M{gx - 70} {gy - 2} v-16 M{gx - 58} {gy} v-14 M{gx - 86} {gy - 14} C{gx - 76} {gy - 16} {gx - 66} {gy - 13} {gx - 54} {gy - 10}" fill="none" stroke="#a07448" stroke-width="3.5" stroke-linecap="round"/>',
    ])


def frost_hollow(d, fx, fy):
    """Frost Hollow: an icy cave under a snowy hump, with icicles and a sparkle."""
    hump = f"M{fx - 82} {fy} C{fx - 64} {fy - 40} {fx - 34} {fy - 74} {fx} {fy - 74} S{fx + 64} {fy - 40} {fx + 82} {fy} Z"
    return "".join([
        halo(d, fx, fy - 30, 110, 60, "#eef6ff", 0.6),
        f'<ellipse cx="{fx + 14}" cy="{fy + 4}" rx="90" ry="12" {SH} filter="url(#msoft)"/>',
        f'<clipPath id="fhump"><path d="{hump}"/></clipPath>',
        f'<path d="{hump}" fill="#cfe2f0"/>',
        f'<g clip-path="url(#fhump)"><path d="M{fx - 90} {fy - 30} C{fx - 60} {fy - 40} {fx - 30} {fy - 24} {fx} {fy - 34} S{fx + 60} {fy - 26} {fx + 90} {fy - 34} V{fy - 120} H{fx - 90} Z" fill="#fbfdff"/>'
        f'<path d="M{fx + 20} {fy - 80} C{fx + 40} {fy - 50} {fx + 50} {fy - 20} {fx + 60} {fy} L{fx + 90} {fy} L{fx + 90} {fy - 80} Z" fill="#a9c6de" opacity="0.5"/></g>',
        f'<path d="{hump}" fill="none" stroke="#7d9fc0" stroke-width="4"/>',
        f'<path d="M{fx - 25} {fy} v-20 c0 -33 50 -33 50 0 v20 Z" fill="#6f98c4" stroke="#4d7299" stroke-width="4"/>',
        f'<path d="M{fx - 15} {fy} v-12 c0 -20 30 -20 30 0 v12 Z" fill="#d9ecff" opacity="0.85"/>',
        "".join(f'<path d="M{fx + k} {fy - 44 + abs(k) * 0.3:.0f} l3 9 l3 -9" fill="#f4fbff" stroke="#7d9fc0" stroke-width="1"/>' for k in (-18, -9, 0, 9)),
        sparkle(fx + 52, fy - 72, 12, "#ffffff"),
    ])


def belfry(d, bx, bb):
    """The Bat Belfry: a stone bell tower on a rocky knoll, a warm bell glinting in its arch, bats circling."""
    return "".join([
        halo(d, bx, bb - 60, 90, 90, "#f6e6c8", 0.5),
        f'<ellipse cx="{bx + 14}" cy="{bb + 20}" rx="66" ry="11" {SH} filter="url(#msoft)"/>',
        f'<path d="M{bx - 62} {bb + 20} C{bx - 44} {bb - 10} {bx - 20} {bb - 32} {bx} {bb - 32} S{bx + 40} {bb - 10} {bx + 52} {bb + 20} Z" fill="#a89a8c"/><path d="M{bx - 62} {bb + 20} C{bx - 44} {bb - 10} {bx - 20} {bb - 32} {bx} {bb - 32} S{bx + 40} {bb - 10} {bx + 52} {bb + 20}" fill="none" stroke="#7a6b5e" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<path d="M{bx - 40} {bb + 4} C{bx - 26} {bb - 14} {bx - 12} {bb - 22} {bx + 4} {bb - 24}" fill="none" stroke="#c9bcae" stroke-width="4" stroke-linecap="round"/>',
        f'<path d="M{bx - 18} {bb - 10} L{bx - 17} {bb - 90} L{bx + 17} {bb - 90} L{bx + 18} {bb - 10} Z" fill="#c4b8c8" stroke="#6e6080" stroke-width="4" stroke-linejoin="round"/>',
        f'<path d="M{bx + 5} {bb - 90} L{bx + 17} {bb - 90} L{bx + 18} {bb - 10} L{bx + 5} {bb - 10} Z" fill="#9a8ca8" opacity="0.6"/>',
        f'<path d="M{bx - 27} {bb - 88} C{bx - 16} {bb - 100} {bx - 5} {bb - 118} {bx} {bb - 130} C{bx + 5} {bb - 118} {bx + 16} {bb - 100} {bx + 27} {bb - 88} C{bx + 10} {bb - 84} {bx - 10} {bb - 84} {bx - 27} {bb - 88} Z" fill="#6a5f8e" stroke="#4a4068" stroke-width="4" stroke-linejoin="round"/>',
        f'<path d="M{bx - 9} {bb - 50} v-20 c0 -12 18 -12 18 0 v20 Z" fill="#3e3656"/><path d="M{bx - 6} {bb - 54} C{bx - 6} {bb - 66} {bx + 6} {bb - 66} {bx + 6} {bb - 54} Z" fill="#f2c25a"/>',
        "".join(f'<path d="M{vx - 10} {vy} C{vx - 7} {vy - 6} {vx - 3} {vy - 6} {vx} {vy} C{vx + 3} {vy - 6} {vx + 7} {vy - 6} {vx + 10} {vy}" fill="none" stroke="#4a4068" stroke-width="3" stroke-linecap="round"/>'
                for vx, vy in [(bx - 40, bb - 120), (bx + 36, bb - 132), (bx + 52, bb - 104)]),
    ])


def manor(d, mx, mb):
    """Grumblewick Manor: a tall crooked house on its own hill, every window dark but one."""
    return "".join([
        halo(d, mx, mb - 50, 110, 80, "#f3e2cc", 0.45),
        f'<ellipse cx="{mx + 24}" cy="{mb + 14}" rx="124" ry="16" {SH} filter="url(#msoft)"/>',
        f'<path d="M{mx - 120} {mb + 14} C{mx - 84} {mb - 40} {mx - 30} {mb - 64} {mx + 10} {mb - 60} S{mx + 98} {mb - 26} {mx + 118} {mb + 14} C{mx + 60} {mb + 30} {mx - 60} {mb + 30} {mx - 120} {mb + 14} Z" fill="{d.lin([(0, "#8fa06a"), (0.75, "#8fa06a"), (1, "#8fa06a", 0)])}"/>',
        f'<path d="M{mx - 104} {mb - 2} C{mx - 76} {mb - 40} {mx - 30} {mb - 64} {mx + 10} {mb - 60} S{mx + 86} {mb - 34} {mx + 104} {mb - 2}" fill="none" stroke="#6b7d4c" stroke-width="3" stroke-linecap="round"/>',
        f'<path d="M{mx - 34} {mb - 40} L{mx - 30} {mb - 130} L{mx + 32} {mb - 126} L{mx + 34} {mb - 40} Z" fill="#b9adc4" stroke="#5f5676" stroke-width="4" stroke-linejoin="round"/>',
        f'<path d="M{mx + 10} {mb - 128} L{mx + 32} {mb - 126} L{mx + 34} {mb - 40} L{mx + 12} {mb - 40} Z" fill="#8f82a0" opacity="0.6"/>',
        f'<path d="M{mx - 44} {mb - 126} C{mx - 24} {mb - 140} {mx - 6} {mb - 166} {mx + 6} {mb - 182} C{mx + 14} {mb - 164} {mx + 30} {mb - 142} {mx + 44} {mb - 124} C{mx + 14} {mb - 120} {mx - 14} {mb - 120} {mx - 44} {mb - 126} Z" fill="#5c5478" stroke="#40395a" stroke-width="4" stroke-linejoin="round"/>',
        f'<path d="M{mx + 18} {mb - 150} v-22 h10 v28" fill="#7a6e8e" stroke="#40395a" stroke-width="3"/>',
        f'<rect x="{mx - 22}" y="{mb - 112}" width="14" height="18" rx="5" fill="#4a4262"/><rect x="{mx + 8}" y="{mb - 112}" width="14" height="18" rx="5" fill="#ffd98a" stroke="#c48f2e" stroke-width="1.5"/>',
        glow(d, mx + 15, mb - 103, 30, "#ffd98a", 0.5),
        f'<rect x="{mx - 22}" y="{mb - 80}" width="14" height="18" rx="5" fill="#4a4262"/><rect x="{mx + 8}" y="{mb - 80}" width="14" height="18" rx="5" fill="#4a4262"/>',
        f'<path d="M{mx - 9} {mb - 40} v-16 c0 -12 18 -12 18 0 v16 Z" fill="#7a5038" stroke="#4e3222" stroke-width="2.5"/>',
    ])


def dam(d, vx, vy):
    """The Beaver Dam: a woven wall of sticks across the top of the east river, its still pond and the lodge."""
    o = [halo(d, vx, vy - 30, 110, 60, "#fbefd2", 0.45),
         f'<path d="{smooth(blob_pts(random.Random(4), vx - 6, vy - 46, 74, 30, 10, 0.06))}" fill="{WATER_EDGE}"/>',
         f'<path d="{smooth(blob_pts(random.Random(4), vx - 6, vy - 48, 66, 24, 10, 0.06))}" fill="{WATER}"/>',
         f'<use href="#ripple" transform="translate({vx - 36} {vy - 50})"/>',
         f'<ellipse cx="{vx + 28}" cy="{vy - 40}" rx="26" ry="6" {SH}/>',
         f'<path d="M{vx + 2} {vy - 42} C{vx + 2} {vy - 70} {vx + 44} {vy - 70} {vx + 44} {vy - 42} Z" fill="#9a7450" stroke="#6a4a2e" stroke-width="3"/>',
         f'<path d="M{vx + 8} {vy - 52} C{vx + 16} {vy - 55} {vx + 28} {vy - 55} {vx + 36} {vy - 52} M{vx + 12} {vy - 60} C{vx + 18} {vy - 63} {vx + 26} {vy - 63} {vx + 32} {vy - 60}" fill="none" stroke="#6a4a2e" stroke-width="2.5" stroke-linecap="round"/>',
         f'<ellipse cx="{vx + 8}" cy="{vy + 4}" rx="62" ry="9" {SH} filter="url(#msoft)"/>',
         f'<path d="M{vx - 54} {vy - 2} C{vx - 54} {vy - 22} {vx - 30} {vy - 26} {vx} {vy - 24} S{vx + 54} {vy - 22} {vx + 54} {vy - 2} C{vx + 30} {vy + 2} {vx - 30} {vy + 2} {vx - 54} {vy - 2} Z" fill="#8a6644" stroke="#5e4028" stroke-width="3.5"/>']
    for k in range(6):
        x = vx - 46 + k * 18
        y = vy - 16 + (k % 2) * 7
        o.append(f'<path d="M{x} {y} C{x + 8} {y - 3} {x + 16} {y + 2} {x + 24} {y - 1}" fill="none" stroke="#b58a5c" stroke-width="4" stroke-linecap="round"/>')
    # a little foam where the water spills over
    o.append(f'<path d="M{vx - 14} {vy + 2} C{vx - 8} {vy + 8} {vx + 6} {vy + 8} {vx + 14} {vy + 2}" fill="none" stroke="{FOAM}" stroke-width="4" stroke-linecap="round"/>')
    return "".join(o)


def dragon_peak(d, cx, base):
    """Dragon's Peak: the tallest mountain, warm and rosy, a glowing cave high up and a curl of smoke."""
    o = [f'<use href="#mpeak" transform="translate({cx - 26} {base})"/>',
         glow(d, cx, base - 116, 80, "#ffc77a", 0.6),
         f'<path d="M{cx - 20} {base - 102} C{cx - 20} {base - 132} {cx + 20} {base - 132} {cx + 20} {base - 102} Z" fill="#5a3a40" stroke="#8a5a50" stroke-width="3"/>',
         f'<path d="M{cx - 12} {base - 102} C{cx - 12} {base - 120} {cx + 12} {base - 120} {cx + 12} {base - 102} Z" fill="#ffb45a" opacity="0.85"/>',
         f'<path d="M{cx - 30} {base - 262} C{cx - 44} {base - 280} {cx - 22} {base - 296} {cx - 40} {base - 312} S{cx - 30} {base - 340} {cx - 50} {base - 356}" fill="none" stroke="#efe6ea" stroke-width="7" stroke-linecap="round" opacity="0.7"/>']
    return "".join(o)


# ------------------------------------------------------------------ small vignettes for the other places
def vignettes(d, winter=False):
    o = []
    use = lambda cid, x, y, s=1.0, flip=False: o.append(
        f'<use href="#{cid}" transform="translate({x:.0f} {y:.0f}) scale({-s if flip else s} {s})"/>')
    P = lambda fx, fy: (fx * W, fy * H)
    # Hatchling Camp: a striped tent and a campfire
    x, y = P(0.07, 0.55)
    o.append(halo(d, x, y - 10, 70, 40))
    o.append(f'<ellipse cx="{x + 10}" cy="{y + 30}" rx="44" ry="8" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 36} {y + 30} C{x - 24} {y + 4} {x - 10} {y - 16} {x} {y - 24} C{x + 10} {y - 16} {x + 24} {y + 4} {x + 36} {y + 30} Z" fill="#f4e6cc" stroke="#b5714f" stroke-width="3"/>'
             f'<path d="M{x - 18} {y + 30} C{x - 12} {y + 10} {x - 6} {y - 6} {x} {y - 24} C{x - 2} {y - 6} {x - 2} {y + 10} {x} {y + 30} Z" fill="#d9775c"/>'
             f'<path d="M{x + 18} {y + 30} C{x + 12} {y + 10} {x + 6} {y - 6} {x} {y - 24} C{x + 2} {y - 6} {x + 2} {y + 10} {x} {y + 30} Z" fill="#d9775c"/>'
             f'<path d="M{x - 7} {y + 30} C{x - 5} {y + 16} {x + 5} {y + 16} {x + 7} {y + 30} Z" fill="#7a4a38"/>')
    o.append(glow(d, x + 52, y + 22, 26, "#ffc46a", 0.6) +
             f'<path d="M{x + 44} {y + 30} l16 -4 M{x + 46} {y + 26} l14 4" stroke="#7a5038" stroke-width="3" stroke-linecap="round"/>'
             f'<path d="M{x + 52} {y + 26} C{x + 46} {y + 20} {x + 50} {y + 12} {x + 53} {y + 6} C{x + 56} {y + 12} {x + 59} {y + 18} {x + 52} {y + 26} Z" fill="#f3a04e"/>')
    # Mossbrook: three cottages beside the stream
    x, y = P(0.25, 0.38)
    for k, (dx, dy, wall, roof) in enumerate([(-40, 10, "#f6e6c6", "#d4805e"), (0, 0, "#f3dfc0", "#b9876a"), (32, 16, "#f6e6c6", "#c9705a")]):
        o.append(cottage(x + dx, y + dy + 36, 30, 22, wall, roof, lit=(k == 1)))
    # Pennywhistle Market: a busy little town, two cottages behind a row of striped stalls and bunting
    x, y = P(0.44, 0.70)
    o.append(halo(d, x, y + 6, 120, 60))
    o.append(cottage(x - 38, y + 4, 34, 26, "#f6e6c6", "#d4805e", lit=True) + cottage(x + 36, y + 2, 32, 26, "#f3dfc0", "#c9705a"))
    o.append(f'<path d="M{x - 66} {y + 12} C{x - 30} {y + 26} {x + 30} {y + 26} {x + 66} {y + 12}" fill="none" stroke="#8a6040" stroke-width="1.5"/>')
    for k in range(9):
        fx = x - 58 + k * 14.5
        fy = y + 14 + 10 * math.sin(math.pi * (k + 0.5) / 9)
        o.append(f'<path d="M{fx - 4:.1f} {fy:.1f} l4 8 l4 -8 Z" fill="{["#e7897a", "#e9c46a", "#8cbfa8", "#9ab8e0"][k % 4]}"/>')
    for k, (dx, c) in enumerate([(-60, "#e7897a"), (-30, "#e9c46a"), (0, "#8cbfa8"), (30, "#e7897a"), (60, "#9ab8e0")]):
        sx, sy = x + dx, y + 46 + (k % 2) * 4
        o.append(f'<ellipse cx="{sx + 6}" cy="{sy + 2}" rx="18" ry="4" {SH}/>'
                 f'<rect x="{sx - 12}" y="{sy - 14}" width="24" height="14" rx="2" fill="#e6c79a" stroke="#a37a4c" stroke-width="2"/>'
                 f'<path d="M{sx - 15} {sy - 14} C{sx - 12} {sy - 27} {sx + 12} {sy - 27} {sx + 15} {sy - 14} Z" fill="{c}" stroke="#9a5a48" stroke-width="2"/>'
                 f'<path d="M{sx - 5} {sy - 24} L{sx - 5} {sy - 14} M{sx + 5} {sy - 24} L{sx + 5} {sy - 14}" stroke="#fbf3e2" stroke-width="3"/>'
                 f'<circle cx="{sx - 5}" cy="{sy - 3}" r="2.5" fill="#e06a4a"/><circle cx="{sx + 3}" cy="{sy - 3}" r="2.5" fill="#f2b43a"/>')
    # Lantern Hollow: houses with lanterns strung between them
    x, y = P(0.62, 0.26)
    o.append(halo(d, x - 12, y + 28, 70, 40))
    o.append(cottage(x - 38, y + 42, 34, 28, "#f3dfc0", "#7a6aa0", lit=True) + cottage(x + 8, y + 36, 30, 26, "#f6e6c6", "#8a6ab0", lit=True))
    o.append(f'<path d="M{x - 12} {y + 4} C{x - 4} {y + 12} {x + 8} {y + 12} {x + 22} {y + 2}" fill="none" stroke="#7a5a3a" stroke-width="1.5"/>')
    for k in range(4):
        lx, ly = x - 8 + k * 9, y + 9 + (1 if k in (1, 2) else 0) * 2
        o.append(glow(d, lx, ly, 10, "#ffd27a", 0.7) + f'<circle cx="{lx}" cy="{ly}" r="3.2" fill="#ffc45a"/>')
    # Gloomwood Mine: a timbered mine mouth in the hillside with a cart track
    x, y = P(0.52, 0.11)
    o.append(halo(d, x, y + 20, 80, 46))
    o.append(f'<ellipse cx="{x + 14}" cy="{y + 40}" rx="48" ry="8" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 44} {y + 40} C{x - 30} {y + 6} {x - 10} {y - 4} {x + 6} {y - 4} S{x + 40} {y + 14} {x + 48} {y + 40} Z" fill="#b9a58c"/><path d="M{x - 44} {y + 40} C{x - 30} {y + 6} {x - 10} {y - 4} {x + 6} {y - 4} S{x + 40} {y + 14} {x + 48} {y + 40}" fill="none" stroke="#8a7458" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M{x - 14} {y + 40} v-22 c0 -16 28 -16 28 0 v22 Z" fill="#3e3230"/>'
             f'<path d="M{x - 17} {y + 40} v-26 M{x + 17} {y + 40} v-26 M{x - 20} {y + 12} C{x - 8} {y + 8} {x + 8} {y + 8} {x + 20} {y + 12}" fill="none" stroke="#8a5a34" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M{x - 6} {y + 42} C{x - 10} {y + 54} {x - 20} {y + 60} {x - 34} {y + 64} M{x + 6} {y + 42} C{x + 2} {y + 56} {x - 10} {y + 64} {x - 24} {y + 70}" fill="none" stroke="#8a7458" stroke-width="2.5"/>')
    # The Spider Caves: a dark rocky mouth draped in a silky web
    x, y = P(0.52, 0.46)
    o.append(f'<ellipse cx="{x + 14}" cy="{y + 40}" rx="50" ry="8" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 46} {y + 40} C{x - 40} {y + 4} {x - 14} {y - 10} {x + 4} {y - 8} S{x + 44} {y + 10} {x + 48} {y + 40} Z" fill="#a69a9e"/><path d="M{x - 46} {y + 40} C{x - 40} {y + 4} {x - 14} {y - 10} {x + 4} {y - 8} S{x + 44} {y + 10} {x + 48} {y + 40}" fill="none" stroke="#7a6c72" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M{x - 18} {y + 40} c0 -30 36 -30 36 0 Z" fill="#3a3040"/>'
             f'<path d="M{x} {y + 14} l-14 22 M{x} {y + 14} l14 22 M{x} {y + 14} v24 M{x - 9} {y + 27} C{x - 3} {y + 24} {x + 3} {y + 24} {x + 9} {y + 27} M{x - 13} {y + 34} C{x - 4} {y + 30} {x + 4} {y + 30} {x + 13} {y + 34}" fill="none" stroke="#f3eef6" stroke-width="1.5" opacity="0.9"/>')
    # Whispering Falls: a rounded rock cliff with a waterfall spilling into a foamy pool on the east river
    x, y = P(0.66, 0.56)
    o.append(f'<g transform="translate({x + 30} {y}) scale(1.25 1.45) translate({-x - 30} {-y})">')
    o.append(halo(d, x + 30, y - 10, 80, 50, "#eef8f4", 0.5))
    o.append(f'<ellipse cx="{x + 40}" cy="{y + 6}" rx="56" ry="9" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 18} {y + 4} C{x - 20} {y - 30} {x - 4} {y - 62} {x + 22} {y - 66} C{x + 40} {y - 76} {x + 70} {y - 64} {x + 78} {y - 40} C{x + 88} {y - 20} {x + 86} {y - 4} {x + 80} {y + 4} Z" fill="#bfaeb4"/><path d="M{x - 18} {y + 4} C{x - 20} {y - 30} {x - 4} {y - 62} {x + 22} {y - 66} C{x + 40} {y - 76} {x + 70} {y - 64} {x + 78} {y - 40} C{x + 88} {y - 20} {x + 86} {y - 4} {x + 80} {y + 4}" fill="none" stroke="#7e6a72" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M{x + 50} {y - 70} C{x + 70} {y - 60} {x + 82} {y - 34} {x + 80} {y + 4} L{x + 60} {y + 4} C{x + 64} {y - 26} {x + 60} {y - 50} {x + 50} {y - 70} Z" fill="#8e7a84" opacity="0.5"/>'
             f'<path d="M{x - 8} {y - 30} C{x + 2} {y - 44} {x + 14} {y - 52} {x + 26} {y - 54}" fill="none" stroke="#dccdd2" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M{x + 2} {y - 56} C{x + 10} {y - 64} {x + 30} {y - 68} {x + 46} {y - 64}" fill="none" stroke="#97b56c" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M{x + 22} {y - 60} C{x + 20} {y - 34} {x + 24} {y - 12} {x + 20} {y + 4} L{x + 38} {y + 4} C{x + 40} {y - 14} {x + 38} {y - 36} {x + 40} {y - 60} Z" fill="{WATER}" stroke="{WATER_EDGE}" stroke-width="1.5"/>'
             f'<path d="M{x + 27} {y - 54} C{x + 26} {y - 34} {x + 29} {y - 14} {x + 27} {y} M{x + 33} {y - 52} C{x + 34} {y - 32} {x + 32} {y - 14} {x + 34} {y}" fill="none" stroke="{FOAM}" stroke-width="2" opacity="0.85"/>'
             f'<ellipse cx="{x + 29}" cy="{y + 7}" rx="22" ry="6" fill="{FOAM}"/><circle cx="{x + 14}" cy="{y + 4}" r="4" fill="{FOAM}"/><circle cx="{x + 46}" cy="{y + 5}" r="3.5" fill="{FOAM}"/>'
             f'<path d="M{x - 14} {y - 22} C{x - 4} {y - 28} {x + 10} {y - 28} {x + 20} {y - 24} M{x + 40} {y - 30} C{x + 52} {y - 36} {x + 66} {y - 34} {x + 76} {y - 26}" fill="none" stroke="#8fae62" stroke-width="4" stroke-linecap="round"/>')
    o.append('</g>')
    o.append(f'<ellipse cx="{x + 30}" cy="{y + 12}" rx="40" ry="9" fill="{WATER}" stroke="{FOAM}" stroke-width="3"/><use href="#ripple" transform="translate({x + 30} {y + 12}) scale(0.7)"/>')
    # Fishers' Dock: a plank pier out from the north shore, with a moored boat
    x, y = P(0.73, 0.82)
    o.append(f'<path d="M{x - 18} {y - 64} C{x - 14} {y - 44} {x - 6} {y - 26} {x} {y - 12}" fill="none" stroke="#7a5236" stroke-width="13" stroke-linecap="round"/>'
             f'<path d="M{x - 18} {y - 64} C{x - 14} {y - 44} {x - 6} {y - 26} {x} {y - 12}" fill="none" stroke="#c99f6e" stroke-width="9" stroke-linecap="butt" stroke-dasharray="6 2"/>'
             f'<path d="M{x - 6} {y - 10} v8 M{x + 6} {y - 14} v8" stroke="#6a4a32" stroke-width="3" stroke-linecap="round"/>'
             f'<ellipse cx="{x + 44}" cy="{y - 6}" rx="24" ry="4" fill="{WATER_DEEP}" opacity="0.45"/>'
             f'<path d="M{x + 24} {y - 14} C{x + 28} {y - 2} {x + 60} {y - 2} {x + 64} {y - 14} Z" fill="#d48a5a" stroke="#9a5a38" stroke-width="2.5"/>'
             f'<path d="M{x + 44} {y - 14} v-26 l15 20 Z" fill="#fbf3e2" stroke="#b8a888" stroke-width="1.5"/>'
             f'<path d="M{x + 2} {y - 16} C{x + 12} {y - 20} {x + 20} {y - 18} {x + 26} {y - 13}" fill="none" stroke="#a08060" stroke-width="1.5"/>')
    # The Old Stone Bridge: a mossy arch across the west river
    x, y = P(0.30, 0.58)
    o.append(f'<ellipse cx="{x + 8}" cy="{y + 16}" rx="46" ry="7" {SH}/>'
             f'<path d="M{x - 44} {y + 10} C{x - 30} {y - 16} {x + 30} {y - 16} {x + 44} {y + 10} L{x + 30} {y + 14} C{x + 18} {y - 2} {x - 18} {y - 2} {x - 30} {y + 14} Z" fill="#d6c8b4" stroke="#9a8a74" stroke-width="3"/>'
             f'<path d="M{x - 36} {y + 4} C{x - 24} {y - 12} {x + 24} {y - 12} {x + 36} {y + 4}" fill="none" stroke="#97b56c" stroke-width="3" stroke-linecap="round" opacity="0.8"/>')
    o.append(halo(d, P(0.31, 0.86)[0], P(0.31, 0.86)[1] + 14, 90, 46))
    # The Sunken Crypt: a mossy stone mound with steps going down into the dark, and two broken pillars
    x, y = P(0.31, 0.86)
    o.append(f'<ellipse cx="{x + 10}" cy="{y + 32}" rx="54" ry="8" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 44} {y + 32} C{x - 36} {y + 6} {x - 14} {y - 2} {x} {y - 2} S{x + 38} {y + 6} {x + 46} {y + 32} Z" fill="#d2b994"/><path d="M{x - 44} {y + 32} C{x - 36} {y + 6} {x - 14} {y - 2} {x} {y - 2} S{x + 38} {y + 6} {x + 46} {y + 32}" fill="none" stroke="#9a7a58" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M{x - 30} {y + 14} C{x - 20} {y + 2} {x - 4} {y - 1} {x + 10} {y}" fill="none" stroke="#9cbc72" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
             f'<path d="M{x - 18} {y + 32} v-10 c0 -16 36 -16 36 0 v10 Z" fill="#3e3640"/>'
             f'<path d="M{x - 14} {y + 31} h28 M{x - 12} {y + 26} h24 M{x - 9} {y + 21} h18" stroke="#9a8e80" stroke-width="2.5" stroke-linecap="round"/>'
             f'<path d="M{x - 56} {y + 32} v-30 l4 -4 l3 3 l3 -5 v36 Z" fill="#ddd3c3" stroke="#8a7e6e" stroke-width="2" stroke-linejoin="round"/>'
             f'<path d="M{x + 46} {y + 34} v-18 l3 -3 l4 4 l3 -2 v19 Z" fill="#ddd3c3" stroke="#8a7e6e" stroke-width="2" stroke-linejoin="round"/>')
    # Hermit's Hill: a lone hill with a tiny round door and a curl of chimney smoke
    x, y = P(0.40, 0.22)
    o.append(halo(d, x, y + 20, 90, 50))
    o.append(f'<use href="#hillbig" transform="translate({x} {y + 40}) scale(1.45 1.35)"/>'
             f'<path d="M{x - 11} {y + 40} v-10 c0 -16 22 -16 22 0 v10 Z" fill="#d07a40" stroke="#8a4e2a" stroke-width="2.5"/><circle cx="{x + 5}" cy="{y + 32}" r="2" fill="#f2c25a"/>'
             f'<path d="M{x + 22} {y + 4} v-10 h6 v12" fill="#a8988a"/><path d="M{x + 25} {y - 8} C{x + 20} {y - 18} {x + 32} {y - 22} {x + 26} {y - 32}" fill="none" stroke="#f1ece6" stroke-width="4" stroke-linecap="round" opacity="0.7"/>')
    # Fairy Ring: a circle of little mushrooms with a glow in the middle
    x, y = P(0.15, 0.82)
    o.append(glow(d, x, y + 20, 70, "#f6eab0", 0.7))
    for k in range(9):
        a = k / 9 * 2 * math.pi
        use("shroom", x + 30 * math.cos(a), y + 22 + 12 * math.sin(a), 1.2)
    # Sleepy Meadow: a drift of extra flowers
    x, y = P(0.14, 0.20)
    rr = random.Random(21)
    for _ in range(0 if winter else 22):
        use(f"fl{rr.randrange(4)}", x + rr.uniform(-60, 60), y + rr.uniform(10, 50), 1.1)
    # Inkwell Cellars: a squat hut with ink barrels by its door
    x, y = P(0.84, 0.15)
    o.append(halo(d, x, y + 26, 70, 34))
    o.append(f'<ellipse cx="{x + 8}" cy="{y + 58}" rx="50" ry="8" {SH} filter="url(#msoft)"/>')
    o.append(f'<path d="M{x - 46} {y + 44} C{x - 40} {y + 34} {x + 40} {y + 32} {x + 54} {y + 42} C{x + 50} {y + 52} {x + 20} {y + 58} {x - 2} {y + 56} C{x - 24} {y + 56} {x - 44} {y + 52} {x - 46} {y + 44} Z" fill="#b8a8a0" stroke="#7e6e68" stroke-width="2.5"/>'
             f'<path d="M{x - 40} {y + 48} C{x - 20} {y + 54} {x + 20} {y + 54} {x + 46} {y + 46}" fill="none" stroke="#7e6e68" stroke-width="3" stroke-linecap="round" opacity="0.6"/>')
    o.append(cottage(x - 12, y + 40, 32, 22, "#d8cbbd", "#5c5478"))
    for bx in (x + 26, x + 38):
        o.append(f'<ellipse cx="{bx + 2}" cy="{y + 41}" rx="7" ry="2" {SH}/><rect x="{bx - 6}" y="{y + 26}" width="12" height="15" rx="4" fill="#4a4262" stroke="#2e2a40" stroke-width="1.5"/>'
                 f'<path d="M{bx - 6} {y + 31} h12 M{bx - 6} {y + 36} h12" stroke="#8a7e9a" stroke-width="1.5"/>')
    # The Undercroft: the castle's cellar, a grassy stone mound with a lit arched door and steps down to it
    x, y = P(0.20, 0.07)
    o.append(halo(d, x, y + 22, 70, 36))
    o.append(f'<ellipse cx="{x + 10}" cy="{y + 44}" rx="56" ry="9" {SH} filter="url(#msoft)"/>'
             f'<path d="M{x - 48} {y + 44} C{x - 40} {y + 14} {x - 18} {y + 2} {x} {y + 2} S{x + 40} {y + 14} {x + 48} {y + 44} Z" fill="#d8c8a6"/>'
             f'<path d="M{x - 48} {y + 44} C{x - 40} {y + 14} {x - 18} {y + 2} {x} {y + 2} S{x + 40} {y + 14} {x + 48} {y + 44}" fill="none" stroke="#9a8462" stroke-width="3" stroke-linecap="round"/>'
             f'<path d="M{x - 36} {y + 22} C{x - 24} {y + 8} {x - 6} {y + 4} {x + 12} {y + 6}" fill="none" stroke="#9cbc72" stroke-width="6" stroke-linecap="round"/>'
             f'<path d="M{x - 16} {y + 44} v-12 c0 -20 32 -20 32 0 v12 Z" fill="#f0a64e" stroke="#7a5236" stroke-width="3"/>'
             f'<path d="M{x - 10} {y + 44} v-8 c0 -12 20 -12 20 0 v8 Z" fill="#ffd98a"/>'
             f'<path d="M{x - 20} {y + 48} h40 M{x - 24} {y + 53} h48" stroke="#b8a888" stroke-width="4" stroke-linecap="round"/>')
    return "".join(o)


def cottage(x, base, w, h, wall, roof, lit=False):
    """A small cottage: soft walls, a rounded roof with eaves, a door and a window, and a shadow."""
    hw = w / 2
    win = "#ffe39a" if lit else "#cfe2ea"
    return (f'<ellipse cx="{x + 6:.0f}" cy="{base + 2:.0f}" rx="{w * 0.75:.0f}" ry="{h * 0.2 + 2:.0f}" {SH} filter="url(#msoft)"/>'
            f'<path d="M{x - hw:.1f} {base:.1f} L{x - hw:.1f} {base - h:.1f} L{x + hw:.1f} {base - h:.1f} L{x + hw:.1f} {base:.1f} Z" fill="{wall}" stroke="#a37a4c" stroke-width="2"/>'
            f'<path d="M{x + hw * 0.4:.1f} {base - h:.1f} L{x + hw:.1f} {base - h:.1f} L{x + hw:.1f} {base:.1f} L{x + hw * 0.4:.1f} {base:.1f} Z" fill="#c9ad86" opacity="0.5"/>'
            f'<path d="M{x - hw - 5:.1f} {base - h + 2:.1f} C{x - hw * 0.5:.1f} {base - h - w * 0.3:.1f} {x - 3:.1f} {base - h - w * 0.55:.1f} {x:.1f} {base - h - w * 0.58:.1f} '
            f'C{x + 3:.1f} {base - h - w * 0.55:.1f} {x + hw * 0.5:.1f} {base - h - w * 0.3:.1f} {x + hw + 5:.1f} {base - h + 2:.1f} Z" fill="{roof}" stroke="#7a4a38" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M{x - 4:.1f} {base:.1f} v-8 c0 -5 8 -5 8 0 v8 Z" fill="#8a5a3a"/>'
            f'<rect x="{x + hw * 0.35:.1f}" y="{base - h * 0.75:.1f}" width="{w * 0.2:.1f}" height="{w * 0.2:.1f}" rx="1.5" fill="{win}" stroke="#a37a4c" stroke-width="1.2"/>')


# ------------------------------------------------------------------ the map
LAND = [(70, 130), (300, 40), (760, 70), (1200, 30), (1650, 60), (1880, 200), (1900, 600), (1860, 960),
        (1500, 1040), (1000, 1030), (560, 1040), (200, 980), (50, 760), (30, 420)]
WEST_RIVER = [(318, 132), (330, 200), (372, 262), (450, 330), (520, 420), (548, 520), (580, 630), (630, 712), (700, 790),
              (790, 830), (860, 850), (950, 868), (1040, 900), (1120, 920), (1200, 930)]
EAST_RIVER = [(1212, 130), (1232, 200), (1224, 262), (1250, 332), (1278, 400), (1262, 470), (1284, 556), (1306, 630), (1296, 702),
              (1328, 780), (1364, 860), (1390, 940)]
LAKE_C = (1400, 922)


def river(d, pts, wid, r):
    """A winding river: earthy bank, foamy shore edge, water, a lighter current, and ripples and foam flecks."""
    path = smooth(pts, closed=False)
    o = [f'<path d="{path}" fill="none" stroke="#a9b57e" stroke-width="{wid + 18}" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>',
         f'<path d="{path}" fill="none" stroke="{FOAM}" stroke-width="{wid + 7}" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<path d="{path}" fill="none" stroke="{WATER_EDGE}" stroke-width="{wid + 2}" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>',
         f'<path d="{path}" fill="none" stroke="{WATER}" stroke-width="{wid - 2}" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<path d="{path}" fill="none" stroke="{WATER_DEEP}" stroke-width="{wid * 0.35:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.25"/>']
    samples = catmull(pts, 10)
    for i, (x, y, nx, ny) in enumerate(samples):
        if i % 5 == 1 and r.random() < 0.7:  # a soft glint near one bank, following the flow
            j = min(i + 2, len(samples) - 1)
            off = r.choice((-1, 1)) * wid * r.uniform(0.18, 0.3)
            ax, ay = x + nx * off, y + ny * off
            bx, by = samples[j][0] + nx * off, samples[j][1] + ny * off
            o.append(f'<path d="M{ax:.1f} {ay:.1f} Q{(ax + bx) / 2 + nx * -2:.1f} {(ay + by) / 2 + ny * -2:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="#d6f0f0" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
        if r.random() < 0.32:
            for side in ((-1,) if r.random() < 0.5 else (1,)) if r.random() < 0.5 else (-1, 1):
                off = side * (wid / 2 + 2)
                o.append(f'<circle cx="{x + nx * off:.1f}" cy="{y + ny * off:.1f}" r="{r.uniform(1.6, 3.2):.1f}" fill="{FOAM}" opacity="0.9"/>')
        if i % 9 == 4:
            a = math.degrees(math.atan2(ny, nx)) + 90
            o.append(f'<use href="#ripple" transform="translate({x:.0f} {y:.0f}) rotate({a:.0f}) scale(0.7)"/>')
        if i % 7 == 2 and r.random() < 0.6:
            side = r.choice((-1, 1))
            off = side * (wid / 2 + 10)
            o.append(f'<use href="#reeds" transform="translate({x + nx * off:.0f} {y + ny * off + 6:.0f}) scale(0.8)"/>')
    return "".join(o)


WINTER = dict(SEA=("#a9cfd6", "#86b4c4"), SAND="#e9e4d8", SAND_EDGE="#cfc6b2", GRASS=("#f6f9fc", "#e0e9f2", "#c6d5e4"),
              MEADOW="#ffffff", FOREST_FLOOR="#b9cadb", DIRT="#d9dce2", DIRT_EDGE="#b9c2ce", WATER="#a6d0e1", WATER_DEEP="#7fb2ca",
              WATER_EDGE="#5a8aa8", LEAF=[("#6f8f86", "#87a49a", "#fbfdff"), ("#748f82", "#8ea89a", "#fbfdff"), ("#6a8a84", "#829e98", "#fbfdff")],
              PINE=[("#4f7466", "#5f8676", "#f4f8fb"), ("#567868", "#688a78", "#f4f8fb")])


WINTER_SWAPS = {"#9cc26a": "#c3d2e0", "#cfe39a": "#f4f8fb", "#6f9446": "#8a6e58", "#8fa06a": "#e3eaf0", "#6b7d4c": "#a9bccb",
                "#b8c886": "#eef3f7", "#8aa45e": "#8a7464", "#a9b57e": "#d3dde4", "#b2cc7e": "#eef3f7", "#b9d184": "#e6eef4",
                "#e3edb6": "#ffffff", "#8fb86a": "#dceaf0", "#cfe2f0": "#a9c6e0", "#d8eaf2": "#b4d2e2", "#d3dc8e": "#c3d2e0", "#6f9a55": "#b8cfda", "#97b56c": "#e8eef2", "#9cbc72": "#e8eef2"}


def scene_world_map(winter=False):
    """The kingdom map. [winter] paints it under snow natively (snowy fields, snow-crowned trees, icy water, no
    flowers) rather than washing the summer painting, so it stays crisp and warm-lit."""
    if not winter:
        return _world_map(False)
    saved = {k: globals()[k] for k in WINTER}
    globals().update(WINTER)
    try:
        svg = _world_map(True)
    finally:
        globals().update(saved)
    # the landmarks' own grassy knolls, banks and lily pads go under snow too
    for summer, snow in WINTER_SWAPS.items():
        svg = svg.replace(summer, snow)
    return svg


def _world_map(winter):
    d = Doc(900)
    r = d.r
    # --- shared defs: filters, gradients, components
    d.defs.append('<filter id="msoft" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="3"/></filter>')
    d.defs.append(f'<filter id="mottle" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.009" numOctaves="3" seed="5"/>'
                  f'<feColorMatrix values="0 0 0 0 {0.55 if winter else 0.35}  0 0 0 0 {0.65 if winter else 0.45}  0 0 0 0 {0.8 if winter else 0.2}  0 0 0 2.2 -1.0"/></filter>')
    d.defs.append('<filter id="fleck" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="9"/>'
                  '<feColorMatrix values="0 0 0 0 0.98  0 0 0 0 0.96  0 0 0 0 0.86  0 0 0 3 -1.9"/></filter>')
    d.defs.append(f'<linearGradient id="rockg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ROCK[0]}"/><stop offset="1" stop-color="{ROCK[1]}"/></linearGradient>')
    d.defs.append('<linearGradient id="peakg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9b8b8"/><stop offset="1" stop-color="#b08a96"/></linearGradient>')
    trees = []
    for k, leaf in enumerate(LEAF):
        trees.append(comp_tree(random.Random(30 + k), f"tree{k}", leaf))
    for k, pal in enumerate(PINE):
        trees.append(comp_pine(f"pine{k}", pal, snow=winter))
    d.defs.append("".join(trees))
    d.defs.append(comp_mountain("mt0", 260, 190) + comp_mountain("mt1", 300, 220) + comp_mountain("mt2", 230, 160, cap=0.4)
                  + comp_mountain("mtn", 180, 120, ("#d2c4d8", "#b6a6c4", "#9686a8")))
    d.defs.append(comp_mountain("mpeak", 270, 322, ("#e6c6c2", "#c49aa2", "#94707e"), cap=0.28).replace("url(#rockg)", "url(#peakg)"))
    hills = comp_hill("hill", 150, 46) + comp_hill("hillbig", 130, 56, "#d3dc8e")
    details = comp_details()
    if winter:
        hills = hills.replace(GRASS[1], "#eef3f7").replace("#b9d184", "#e6eef4").replace("#8aa45e", "#b3c4d2").replace("#e3edb6", "#ffffff")
        details = details.replace("#7f9e57", "#9aa79e").replace("#99b56b", "#aab4ac").replace("#86ad63", "#7f9e90").replace("#5f8447", "#5f7f72").replace("#b7d38a", "#ffffff")
    d.defs.append(hills)
    d.defs.append(details)

    # --- sea, beach, land
    d.add(f'<rect width="{W}" height="{H}" fill="{d.rad([(0, SEA[0]), (1, SEA[1])], cx=0.5, cy=0.5, r=0.75)}"/>')
    for _ in range(26):
        x, y = r.uniform(0, W), r.uniform(0, H)
        if 60 < x < 1860 and 40 < y < 1020:
            continue
        d.add(f'<use href="#wave" transform="translate({x:.0f} {y:.0f}) scale({r.uniform(0.8, 1.3):.2f})"/>')
    land = smooth(LAND)
    d.add(f'<path d="{land}" fill="none" stroke="{FOAM}" stroke-width="44" stroke-linejoin="round" opacity="0.5"/>')
    d.add(f'<path d="{land}" fill="none" stroke="{FOAM}" stroke-width="34" stroke-linejoin="round" stroke-dasharray="3 9 14 7" stroke-linecap="round"/>')
    d.add(f'<path d="{land}" fill="{SAND}" stroke="{SAND_EDGE}" stroke-width="20" stroke-linejoin="round"/>')
    inner_pts = [(x + (960 - x) * 0.025, y + (540 - y) * 0.04) for x, y in LAND]
    inner = smooth(inner_pts)
    clip = d.clip(inner)
    d.add(f'<path d="{inner}" fill="{d.rad([(0, GRASS[0]), (0.6, GRASS[1]), (1, GRASS[2])], cx=0.45, cy=0.45, r=0.7)}"/>')
    d.add(f'<g clip-path="{clip}">')
    # terrain zones: soft mottling, sunny meadows, darker forest floors, ochre foothills and a marsh
    d.add(f'<rect width="{W}" height="{H}" filter="url(#mottle)" opacity="0.28"/>')
    for cx, cy, rx, ry in [(300, 230, 200, 110), (760, 520, 220, 120), (980, 300, 160, 80), (560, 900, 150, 70), (1080, 720, 140, 60)]:
        d.add(f'<path d="{smooth(blob_pts(r, cx, cy, rx, ry, 11, 0.18))}" fill="{d.rad([(0, MEADOW, 0.9), (1, MEADOW, 0)])}"/>')
    for cx, cy, rx, ry in [(300, 880, 300, 120), (230, 560, 190, 250), (700, 330, 170, 100), (1110, 200, 220, 70), (1000, 800, 180, 90)]:
        d.add(f'<path d="{smooth(blob_pts(r, cx, cy, rx, ry, 12, 0.16))}" fill="{d.rad([(0, FOREST_FLOOR, 0.75), (0.7, FOREST_FLOOR, 0.45), (1, FOREST_FLOOR, 0)])}"/>')
    d.add(f'<path d="{smooth(blob_pts(r, 1640, 420, 330, 380, 12, 0.12))}" fill="{d.rad([(0, "#e4e0e8" if winter else "#d8c99a", 0.75), (1, "#e4e0e8" if winter else "#d8c99a", 0)])}"/>')
    d.add(f'<path d="{smooth(blob_pts(r, 1020, 600, 210, 110, 12, 0.18))}" fill="{d.rad([(0, "#c3d3de" if winter else "#8fa66a", 0.8), (1, "#c3d3de" if winter else "#8fa66a", 0)])}"/>')
    d.add(f'<rect width="{W}" height="{H}" filter="url(#fleck)" opacity="0.35"/>')
    d.add('</g>')
    # beach pebbles and shells along the shore
    for x, y, nx, ny in catmull(LAND + [LAND[0]], 6)[::5]:
        d.add(f'<use href="#pebbles" transform="translate({x + (960 - x) * 0.012:.0f} {y + (540 - y) * 0.02:.0f}) scale(0.7)"/>')

    # dirt footpaths along the always-open roads (the game draws its own road lines on top)
    P = lambda fx, fy: (fx * W, fy * H)
    roads = [("camp", "meadow"), ("camp", "mossbrook"), ("meadow", "mossbrook"), ("mossbrook", "old_bridge"), ("old_bridge", "pennywhistle"),
             ("sunken_crypt", "pennywhistle"), ("pennywhistle", "fishers_dock"), ("gloomwood_mine", "lantern_hollow"),
             ("lantern_hollow", "whispering_falls"), ("whispering_falls", "fishers_dock"), ("fishers_dock", "lair_manor")]
    at = {"camp": (0.07, 0.55), "meadow": (0.14, 0.20), "mossbrook": (0.25, 0.38), "old_bridge": (0.30, 0.58), "pennywhistle": (0.44, 0.70),
          "sunken_crypt": (0.31, 0.86), "fishers_dock": (0.73, 0.82), "gloomwood_mine": (0.52, 0.11), "lantern_hollow": (0.62, 0.26),
          "whispering_falls": (0.66, 0.56), "lair_manor": (0.92, 0.72)}
    for a, b in roads:
        (x0, y0), (x1, y1) = P(*at[a]), P(*at[b])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        bend = r.uniform(-0.012, 0.012)
        c = (mx - dy * bend, my + dx * bend)
        p = f"M{x0:.0f} {y0:.0f} Q{c[0]:.0f} {c[1]:.0f} {x1:.0f} {y1:.0f}"
        if winter:
            d.add(f'<path d="{p}" fill="none" stroke="#b4c4d6" stroke-width="16" stroke-linecap="round" opacity="0.55" filter="url(#msoft)"/>'
                  f'<path d="{p}" fill="none" stroke="#dbe5ef" stroke-width="8" stroke-linecap="round" opacity="0.9"/>')
            continue
        d.add(f'<path d="{p}" fill="none" stroke="{DIRT_EDGE}" stroke-width="15" stroke-linecap="round" opacity="0.55"/>'
              f'<path d="{p}" fill="none" stroke="{DIRT}" stroke-width="10" stroke-linecap="round" opacity="0.85"/>'
              f'<path d="{p}" fill="none" stroke="#efdcb8" stroke-width="2" stroke-linecap="round" stroke-dasharray="2 16" opacity="0.9"/>')

    # rivers and the lake
    d.add(f'<ellipse cx="318" cy="128" rx="48" ry="22" fill="{FOAM}"/><ellipse cx="318" cy="128" rx="44" ry="19" fill="{WATER_EDGE}" opacity="0.55"/>'
          f'<ellipse cx="318" cy="127" rx="40" ry="16" fill="{WATER}"/><use href="#ripple" transform="translate(312 126) scale(0.8)"/>')
    d.add(river(d, WEST_RIVER, 34, r))
    d.add(river(d, EAST_RIVER, 28, r))
    lake = blob_pts(random.Random(3), LAKE_C[0], LAKE_C[1], 330, 96, 14, 0.08)
    lp = smooth(lake)
    d.add(f'<path d="{lp}" fill="#a9b57e" stroke="#a9b57e" stroke-width="22" stroke-linejoin="round" opacity="0.8"/>')
    d.add(f'<path d="{lp}" fill="{FOAM}" stroke="{FOAM}" stroke-width="10" stroke-linejoin="round"/>')
    d.add(f'<path d="{lp}" fill="{d.rad([(0, "#b3e0e6"), (0.6, WATER), (1, WATER_DEEP)], cx=0.5, cy=0.45, r=0.6)}" stroke="{WATER_EDGE}" stroke-width="3" stroke-opacity="0.5"/>')
    for x, y, nx, ny in catmull(lake + [lake[0]], 8):
        if r.random() < 0.55:
            k = r.uniform(4, 9)
            d.add(f'<circle cx="{x - nx * k:.1f}" cy="{y - ny * k:.1f}" r="{r.uniform(1.6, 3.4):.1f}" fill="{FOAM}" opacity="0.9"/>')
    if winter:
        d.add(f'<path d="{lp}" fill="none" stroke="#f4f9fc" stroke-width="26" stroke-linejoin="round" opacity="0.85"/>')
        ri = random.Random(77)  # its own dice, so the winter map keeps the summer map's layout
        for _ in range(12):
            fx, fy = LAKE_C[0] + ri.uniform(-260, 260), LAKE_C[1] + ri.uniform(-50, 50)
            d.add(f'<path d="{smooth(blob_pts(ri, fx, fy, ri.uniform(14, 30), ri.uniform(6, 11), 7, 0.2))}" fill="#f4f9fc" stroke="#9fc0d4" stroke-width="1.5" opacity="0.95"/>')
    for k in range(0 if winter else 9):
        d.add(f'<use href="#ripple" transform="translate({1150 + k * 62 + r.uniform(-12, 12):.0f} {900 + (k % 3) * 22 + r.uniform(-6, 6):.0f}) scale({r.uniform(0.9, 1.4):.2f})"/>')
    for x, y in [(1150, 960), (1180, 950), (1640, 880), (1665, 895), (1290, 975)]:
        d.add(f'<use href="#lily" transform="translate({x} {y})"/>')
    for x, y, nx, ny in catmull(lake + [lake[0]], 4)[::4]:
        if y < LAKE_C[1] - 40 and 1240 < x < 1560:
            continue  # keep the dock and the falls side open
        d.add(f'<use href="#reeds" transform="translate({x + nx * -8:.0f} {y + ny * -8 + 6:.0f}) scale(0.85)"/>')

    # stepping stones across the west river near the bridge's road, and below the falls
    for x, y in [(468, 352), (482, 362), (497, 370)]:
        d.add(f'<use href="#stone" transform="translate({x} {y}) scale(0.9)"/>')

    # rolling hills (background scenery: softer, no halo)
    for cx, cy in [(780, 270), (840, 290), (760, 1000), (820, 1010), (720, 610), (790, 622), (980, 380), (1090, 440)]:
        d.add(f'<use href="#hill" transform="translate({cx} {cy}) scale({r.uniform(0.7, 1.0):.2f})"/>')

    # swamp pools with reeds (between the Spider Caves and the Falls)
    for _ in range(11):
        x, y = 1010 + r.uniform(-140, 160), 610 + r.uniform(-60, 60)
        rx, ry = r.uniform(20, 46), r.uniform(9, 16)
        d.add(f'<path d="{smooth(blob_pts(r, x, y, rx + 4, ry + 3, 9, 0.15))}" fill="{"#b9cbd6" if winter else "#7f9a62"}" opacity="0.8"/>'
              f'<path d="{smooth(blob_pts(r, x, y, rx, ry, 9, 0.15))}" fill="{"#d8eaf2" if winter else "#7fa79a"}"/>'
              f'<path d="M{x - rx * 0.5:.0f} {y - ry * 0.2:.0f} C{x - rx * 0.2:.0f} {y - ry * 0.5:.0f} {x + rx * 0.2:.0f} {y - ry * 0.5:.0f} {x + rx * 0.4:.0f} {y - ry * 0.2:.0f}" fill="none" stroke="#c7e0d6" stroke-width="2" stroke-linecap="round" opacity="0.8"/>')
        if r.random() < 0.7:
            d.add(f'<use href="#reeds" transform="translate({x + rx * 0.8:.0f} {y + 4:.0f}) scale(0.8)"/>')
        if r.random() < 0.5:
            d.add(f'<use href="#lily" transform="translate({x - rx * 0.3:.0f} {y + 2:.0f}) scale(0.7)"/>')

    # mountains (east), back to front; the dragon's peak stands tallest
    for cx, base, mid in [(1560, 230, "mt2"), (1690, 240, "mt2"), (1500, 330, "mt0"), (1720, 360, "mt1"), (1480, 560, "mt2"),
                          (1600, 560, "mt1")]:
        d.add(f'<use href="#{mid}" transform="translate({cx} {base})"/>')
    d.add(dragon_peak(d, 1790, 588))
    # the rocky ridge the Gloomwood Mine is dug into
    d.add('<use href="#mtn" transform="translate(1046 196) scale(1.25 0.9)"/><use href="#mtn" transform="translate(950 186) scale(0.95 0.75)"/>')
    # Windy Pass: a little track over the saddle between the peaks, with wind swirls
    wx, wy = 1498, 410
    d.add(f'<path d="M{wx - 70} {wy + 60} C{wx - 40} {wy + 30} {wx - 20} {wy + 6} {wx} {wy} S{wx + 50} {wy - 20} {wx + 80} {wy - 44}" fill="none" stroke="{DIRT_EDGE}" stroke-width="12" stroke-linecap="round" opacity="0.8"/>'
          f'<path d="M{wx - 70} {wy + 60} C{wx - 40} {wy + 30} {wx - 20} {wy + 6} {wx} {wy} S{wx + 50} {wy - 20} {wx + 80} {wy - 44}" fill="none" stroke="{DIRT}" stroke-width="7" stroke-linecap="round"/>')
    for k, (sx, sy) in enumerate([(wx - 50, wy - 40), (wx + 30, wy - 70), (wx + 60, wy + 10)]):
        d.add(f'<path d="M{sx} {sy} C{sx + 14} {sy - 8} {sx + 30} {sy - 6} {sx + 34} {sy + 2} C{sx + 36} {sy + 10} {sx + 24} {sy + 12} {sx + 20} {sy + 4}" fill="none" stroke="#fbf7ee" stroke-width="3" stroke-linecap="round" opacity="0.9"/>')
    # foothill boulders
    for _ in range(14):
        x, y = r.uniform(1420, 1860), r.uniform(600, 700)
        d.add(f'<use href="#pebbles" transform="translate({x:.0f} {y:.0f}) scale({r.uniform(1.2, 1.8):.2f})"/>')

    # forests: varied leafy trees and pines, sorted back to front so lower trees overlap higher ones
    keep_clear = [(1212, 110, 110, 90), (173, 335, 100, 90), (134, 594, 70, 50), (288, 886, 115, 75), (595, 929, 90, 60),
                  (480, 410, 70, 50), (845, 756, 70, 45), (1000, 150, 140, 90), (998, 497, 60, 50), (1190, 281, 85, 65),
                  (518, 150, 110, 80), (384, 76, 40, 30), (768, 300, 135, 125), (1267, 600, 60, 50), (845, 756, 130, 85)]
    placed = []
    for cx, cy, rx, ry, n, kinds in [(300, 880, 280, 90, 46, ("pine0", "pine1", "tree0", "tree2")),
                                     (240, 560, 160, 220, 34, ("pine0", "pine1", "pine0", "tree1")),
                                     (700, 330, 150, 80, 20, ("tree0", "tree1", "tree2", "pine1")),
                                     (1110, 190, 200, 50, 22, ("pine0", "pine1", "tree2")),
                                     (1000, 800, 160, 70, 20, ("tree0", "tree1", "pine0"))]:
        for _ in range(n):
            x, y = cx + r.uniform(-rx, rx), cy + r.uniform(-ry, ry)
            if any(abs(x - kx) < kw and abs(y - ky) < kh for kx, ky, kw, kh in keep_clear):
                continue
            placed.append((y, x, r.choice(kinds), r.uniform(0.85, 1.25), r.random() < 0.5))
    # lone trees and bushes dotted in open country
    for _ in range(26):
        x, y = r.uniform(140, 1400), r.uniform(140, 1000)
        if any(abs(x - kx) < kw and abs(y - ky) < kh for kx, ky, kw, kh in keep_clear) or (1100 < x and y > 800):
            continue
        placed.append((y, x, r.choice(("bush", "bush", "tree1", "tree2")), r.uniform(0.8, 1.1), r.random() < 0.5))
    def wet(x, y):
        for rv, wid in ((WEST_RIVER, 34), (EAST_RIVER, 28)):
            if min((x - px) ** 2 + (y - py) ** 2 for px, py, _, _ in catmull(rv, 4)) < (wid / 2 + 26) ** 2:
                return True
        return (x - LAKE_C[0]) ** 2 / 350 ** 2 + (y - LAKE_C[1]) ** 2 / 116 ** 2 < 1
    placed = [p for p in placed if not wet(p[1], p[0])]
    for y, x, kind, s, flip in sorted(placed):
        d.add(f'<use href="#{kind}" transform="translate({x:.0f} {y:.0f}) scale({-s if flip else s:.2f} {s:.2f})"/>')

    # micro details over open ground: tufts, wildflowers, pebbles, mushrooms
    def open_ground(x, y):
        if any(abs(x - kx) < kw and abs(y - ky) < kh for kx, ky, kw, kh in keep_clear):
            return False
        if x > 1400 and y < 700:
            return False  # mountains
        if (x - LAKE_C[0]) ** 2 / 360 ** 2 + (y - LAKE_C[1]) ** 2 / 120 ** 2 < 1:
            return False
        for rv, wid in ((WEST_RIVER, 34), (EAST_RIVER, 28)):
            if min((x - px) ** 2 + (y - py) ** 2 for px, py, _, _ in catmull(rv, 4)) < (wid + 14) ** 2:
                return False
        return True
    n = 0
    while n < 230:
        x, y = r.uniform(110, 1820), r.uniform(110, 1000)
        if not open_ground(x, y):
            continue
        n += 1
        kind = r.choices(["tuft", "tuft2", "fl0", "fl1", "fl2", "fl3", "pebbles", "shroom"], [5, 5, 2, 2, 2, 2, 2, 1])[0]
        if winter and kind.startswith(("fl", "shroom")):
            kind = "tuft2"
        d.add(f'<use href="#{kind}" transform="translate({x:.0f} {y:.0f}) scale({r.uniform(0.8, 1.2):.2f})" opacity="0.85"/>')

    # the places: warmer, crisper landmarks
    d.add(vignettes(d, winter))
    d.add(castle(d, 518, 196))
    d.add(goblin_den(d, 173, 360))
    d.add(frost_hollow(d, 1390, 150))
    d.add(manor(d, 1766, 780))
    d.add(belfry(d, 1824, 212))
    d.add(dam(d, 1212, 138))

    # compass rose
    cx, cy = 118, 952
    d.add(f'<ellipse cx="{cx + 8}" cy="{cy + 10}" rx="60" ry="56" {SH} filter="url(#msoft)"/>'
          f'<circle cx="{cx}" cy="{cy}" r="56" fill="#f8ecd2" stroke="#b89868" stroke-width="5"/>'
          f'<circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="#d9c49a" stroke-width="2" stroke-dasharray="4 6"/>')
    for a, c, e in [(0, "#d4705a", "#a94f40"), (90, "#8a7058", "#6a5440"), (180, "#8a7058", "#6a5440"), (270, "#8a7058", "#6a5440")]:
        d.add(f'<path d="M0 -46 C2 -29 6 -11 8 0 C3 2 -3 2 -8 0 C-6 -11 -2 -29 0 -46 Z" fill="{c}" stroke="{e}" stroke-width="2" stroke-linejoin="round" transform="translate({cx} {cy}) rotate({a})"/>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#f2c25a" stroke="#c48f2e" stroke-width="2"/>')
    # a little boat on the sea
    d.add('<ellipse cx="1868" cy="1046" rx="30" ry="5" fill="#5e98a8" opacity="0.4"/>'
          '<path d="M1840 1036 C1846 1050 1890 1050 1896 1036 Z" fill="#d48a5a" stroke="#9a5a38" stroke-width="2.5"/>'
          '<path d="M1868 1036 v-34 l20 26 Z" fill="#fbf3e2" stroke="#b8a888" stroke-width="1.5"/>')
    # warm sunlight from the top left, over everything
    d.add(f'<rect width="{W}" height="{H}" fill="{d.rad([(0, "#fff4d6", 0.2), (1, "#fff4d6", 0)], cx=0.2, cy=0.1, r=0.8)}"/>')
    return d.svg(grain=0.08, vignette=0.15)
