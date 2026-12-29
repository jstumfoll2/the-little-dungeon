"""The house finish every picture gets on its way out of build.py (see polish()).

The art modules draw shapes; this pass gives them one cohesive, cozy look without every module
having to remember the rules:

1. Palette: scenes and characters are graded (picture buttons, items and learning objects are not, see graded()) toward a warm pastel / earthy range. Very saturated primaries are
   softened, near-blacks become deep warm browns, and everything takes a faint warm cast. Hues are kept,
   so the six learning colours (red, orange, yellow, green, blue, purple) still read and name correctly.
2. Outlines: a dark ink stroke around a filled shape becomes a deeper shade of that shape's own fill
   (a "coloured line"), so there are no harsh near-black outlines. Detail lines with no fill (mouths,
   brows, cracks) keep a soft warm brown.
3. Shadows: flat black ground ellipses become soft, edge-faded rgba(20, 40, 20, 0.2) pools.
4. Paper: sprites get a very light paper grain inside their own silhouette (scenes already get theirs
   from Doc.svg()).
"""
import colorsys
import re
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
Q = lambda tag: f"{{{SVG_NS}}}{tag}"

SHAPES = {Q(t) for t in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line")}
SHADOW_RGB = "rgb(20,40,20)"  # written as rgb() so the palette grade leaves it exact
DETAIL_LINE = "#5e4c42"  # soft warm brown for unfilled detail lines


# ------------------------------------------------------------------------------ colour maths
def _rgb(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02x}" for v in rgb)


def _lum(c):
    r, g, b = _rgb(c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


WARM = _rgb("#f6dfbf")
_grade_cache = {}


def grade(c: str) -> str:
    """The warm pastel / earthy grade for one hex colour."""
    key = c.lower()
    if key in _grade_cache:
        return _grade_cache[key]
    r, g, b = _rgb(c)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    # soften loud saturation (keeps the hue, so learning colours still name correctly)
    if s > 0.5:
        s = 0.5 + (s - 0.5) * 0.55
    # near-black and very dark greys become deep warm browns / tinted darks
    if l < 0.16:
        if s < 0.08:
            h, s = 0.06, 0.18  # a neutral black becomes a very deep warm brown
        l = max(l, 0.07)
    # pure white becomes a warm cream white
    if l > 0.97:
        l = 0.965
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    # a faint warm cast over everything with some light in it
    t = 0.07 * min(1.0, l * 1.6)
    out = _hex((r + (WARM[0] - r) * t, g + (WARM[1] - g) * t, b + (WARM[2] - b) * t))
    _grade_cache[key] = out
    return out


EDGE_WARM = _rgb("#5a3a2a")
EDGE_WHITE = "#5e4c42"


def edge_of(fill: str) -> str:
    """The coloured outline for a filled shape: a deeper shade of the fill, warmed toward brown so pinks never
    turn violet and yellows never turn olive. Whites and very pale fills get a neutral warm grey-brown."""
    r, g, b = _rgb(fill)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l > 0.82 or (l > 0.7 and s < 0.2):
        return EDGE_WHITE
    if 0.1 < h < 0.2:
        h = 0.085  # yellow / gold edges go amber
    l2 = max(0.13, min(l * 0.52, l - 0.28))
    s2 = min(0.7, s * 1.0 + 0.06) if s > 0.04 else 0.18
    if s <= 0.04:
        h = 0.07
    er, eg, eb = colorsys.hls_to_rgb(h, l2, s2)
    t = 0.3
    return _hex((er + (EDGE_WARM[0] - er) * t, eg + (EDGE_WARM[1] - eg) * t, eb + (EDGE_WARM[2] - eb) * t))


HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")


def _is_ink(c):
    return c and c.startswith("#") and _lum(c) < 0.2


# ------------------------------------------------------------------------------ the pass
def _style_props(el):
    """Read presentation attributes (style="" wins)."""
    props = {k: v for k, v in el.attrib.items()}
    st = el.get("style")
    if st:
        for part in st.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                props[k.strip()] = v.strip()
    return props


def _gradient_colours(root):
    """id -> the middle stop colour of every gradient, so url() fills can give an outline colour."""
    out = {}
    for tag in ("linearGradient", "radialGradient"):
        for g in root.iter(Q(tag)):
            stops = [s.get("stop-color") or _style_props(s).get("stop-color") for s in g.iter(Q("stop"))]
            stops = [s for s in stops if s and s.startswith("#")]
            if stops and g.get("id"):
                out[g.get("id")] = stops[len(stops) // 2]
    return out


def _solid(fill, grads):
    if not fill or fill in ("none", "transparent"):
        return None
    if fill.startswith("url(#"):
        return grads.get(fill[5:-1])
    if fill.startswith("#"):
        return fill
    return None


def _outlines(el, grads, inherited_fill, inherited_stroke):
    props = _style_props(el)
    fill = props.get("fill", inherited_fill)
    stroke = props.get("stroke", inherited_stroke)
    if el.tag in SHAPES and stroke and _is_ink(stroke):
        solid = _solid(fill, grads)
        if solid and _lum(solid) > 0.08:
            new = edge_of(solid)
        else:
            # an unfilled dark line is a detail line (mouth, brow, crack): a neutral ink becomes soft warm brown, but a
            # coloured or thick stroke is a thing in its own right (an ink stream, a dark rope) and keeps its colour
            try:
                wide = float(props.get("stroke-width", "1")) > 10
            except ValueError:
                wide = False
            rr, gg, bb = _rgb(stroke)
            neutral = colorsys.rgb_to_hls(rr, gg, bb)[2] < 0.35
            new = DETAIL_LINE if (fill in (None, "none") and neutral) else None
        if new:
            if "stroke" in el.attrib:
                el.set("stroke", new)
            else:
                el.set("stroke", new)  # inherited from a group: give the shape its own
            st = el.get("style")
            if st and "stroke:" in st:
                el.set("style", re.sub(r"stroke:\s*[^;]+", f"stroke:{new}", st))
    for ch in list(el):
        _outlines(ch, grads, fill, stroke)


def _shadows(root, defs):
    """Flat dark ground ellipses -> soft green-brown pools with a faded edge."""
    used = False
    for el in root.iter(Q("ellipse")):
        fill = el.get("fill", "")
        op = el.get("opacity")
        if not (fill.startswith("#") and _lum(fill) < 0.2 and op and not el.get("stroke") and not el.get("filter")):
            continue
        try:
            rx, ry, o = float(el.get("rx")), float(el.get("ry")), float(op)
        except (TypeError, ValueError):
            continue
        if ry > rx * 0.45 or o > 0.45:
            continue  # not a ground shadow (a dark hole, a pupil...)
        el.set("fill", "url(#lds)")
        el.set("opacity", f"{min(1.0, max(0.75, o * 5)):.2f}")
        el.set("rx", f"{rx * 1.08:.1f}")
        used = True
    if used:
        defs.append(ET.fromstring(
            f'<radialGradient xmlns="{SVG_NS}" id="lds"><stop offset="0" stop-color="{SHADOW_RGB}" stop-opacity="0.24"/>'
            f'<stop offset="0.6" stop-color="{SHADOW_RGB}" stop-opacity="0.2"/>'
            f'<stop offset="1" stop-color="{SHADOW_RGB}" stop-opacity="0"/></radialGradient>'))


def _paper(root, defs, w, h):
    """A light paper grain inside the sprite's own silhouette."""
    defs.append(ET.fromstring(
        f'<filter xmlns="{SVG_NS}" id="ppr" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse" '
        f'color-interpolation-filters="sRGB">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="11" result="n"/>'
        f'<feColorMatrix in="n" values="0 0 0 0 0.36  0 0 0 0 0.24  0 0 0 0 0.14  0 0 0 1.4 -0.55" result="g"/>'
        f'<feComposite in="g" in2="SourceAlpha" operator="in" result="gm"/>'
        f'<feComponentTransfer in="gm" result="gs"><feFuncA type="linear" slope="0.08"/></feComponentTransfer>'
        f'<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="gs"/></feMerge></filter>'))
    keep = {Q("defs"), Q("style")}
    body = [ch for ch in list(root) if ch.tag not in keep]
    g = ET.Element(Q("g"), {"filter": "url(#ppr)"})
    for ch in body:
        root.remove(ch)
        g.append(ch)
    root.append(g)


TAG = re.compile(r"<[a-zA-Z][^<>]*>")
ATTR = re.compile(r'\s([a-zA-Z_:][-a-zA-Z0-9_:.]*)="[^"]*"')


def _dedupe(svg):
    """Drop repeated attributes inside one tag, keeping the first, as the browser does when it renders."""
    def fix(m):
        tag, seen = m.group(0), set()
        def keep(a):
            if a.group(1) in seen:
                return ""
            seen.add(a.group(1))
            return a.group(0)
        return ATTR.sub(keep, tag)
    return TAG.sub(fix, svg)


def polish(svg: str, sprite: bool, grade_colours: bool = True, paper: bool = True) -> str:
    """Apply the house finish to one SVG document (see the module docstring)."""
    try:
        root = ET.fromstring(svg)
    except ET.ParseError:
        root = ET.fromstring(_dedupe(svg))
    defs = root.find(Q("defs"))
    if defs is None:
        defs = ET.Element(Q("defs"))
        root.insert(0, defs)
    grads = _gradient_colours(root)
    _outlines(root, grads, None, None)
    _shadows(root, defs)
    if sprite and paper:
        vb = [float(v) for v in root.get("viewBox").split()]
        _paper(root, defs, vb[2], vb[3])
    out = ET.tostring(root, encoding="unicode")
    # the palette grade runs over every hex colour in the text (attributes, styles, stops). Picture buttons and
    # the learning objects (doors, gems, coins, keys, potions, items) keep their clean, nameable colours.
    if not grade_colours:
        return out
    return HEX.sub(lambda m: grade(m.group(0)), out)


GRADED = ("scene_", "npc_", "monster_", "animal_", "hero_", "dragon_", "goblin", "ruby", "kid", "small_", "wizard", "shadow")


BUTTONS = ("talk_", "hub_", "choice_")


def papered(name: str) -> bool:
    """Picture buttons stay clean and crisp (no paper grain on their white symbols)."""
    return not name.startswith(BUTTONS)


def graded(name: str) -> bool:
    """Scenes and characters take the palette grade; buttons, items, gear, effects and props keep pure colours."""
    return name.startswith(GRADED)
