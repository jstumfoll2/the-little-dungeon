"""The new cast for Ruby's Quest, the Ink Shadow finale and Book Two (see the storyline document).

Same contract and house style as cast.py and creatures.py: one 240x260 SVG per character, split into
shadow, body, eyes and mouths, plus the moving parts cast.rig() knows about (tail, arm, wings), which the
app swings. Each moving part tucks its root under the body, so nothing opens up when it moves.
"""
import re

from cast import INK, S, cheeks, eyes, fit, grad, ground_shadow, layers_of, mouth, person, rig
from creatures import fox
from props import dark, light, mix

o = INK
GOBLIN = "#8fcf5a"


def sleeve(path, color, w=20, hand=None, skin="url(#skin)"):
    """An arm for an arm layer: an outlined sleeve along [path] that starts at the shoulder (151, 161), so it reads as
    joined to the body however it swings, ending in an outlined hand at [hand]."""
    out = (f'<path d="{path}" stroke="{INK}" stroke-width="{w + 7}" stroke-linecap="round" fill="none"/>'
           f'<path d="{path}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')
    if hand:
        out += f'<circle cx="{hand[0]}" cy="{hand[1]}" r="11" fill="{skin}" {S(INK, 3.5)}/>'
    return out


# ---------------------------------------------------------------- people

def _person(spec, extra="", extra_under="", arm=None, drop_right_hand=False, tf=None):
    """A townsperson from cast.person, with [extra] drawn over the body, [extra_under] under it, and an optional
    [arm] layer that replaces the resting right hand."""
    defs, body, hy = person(spec)
    if drop_right_hand:
        w_bot = {"slim": 52, "round": 66, "tall": 56}[spec.get("build", "round")]
        hand = f'<circle cx="{120 + w_bot - 8}" cy="214" r="11" fill="url(#skin)" {S(o, 3.5)}/>'
        assert hand in body, "right hand not found"
        body = body.replace(hand, "")
    body = extra_under + body + extra
    eye = eyes(103, 137, hy + 2, pupil=spec.get("pupil", "#2a170b"))
    mth = mouth(120, hy + (33 if (spec.get("beard") or spec.get("moustache")) else 30), 14 if spec.get("beard") else 16)
    if tf is None:
        tf = fit(0.84) if spec.get("hat") in ("wizard", "tophat") else (fit(0.92) if spec.get("hat") in ("helmet", "chef") or spec.get("prop") in ("spear", "staff") else None)
    return rig(defs, body, eye, mth, tf=tf, arm=arm)


def nurse_maud():
    """Ruby's old nurse, in the castle kitchen: round, grey bun, spectacles, a starched apron with a heart on its pocket,
    a nurse's cap with a red cross, and a little bottle of tummy medicine in the pocket."""
    spec = dict(skin="fair", robe="#7a8fc8", trim="#ffffff", hair="#d8d8e0", hairstyle="bun", glasses="#8a6a4a", apron="#fffaf0", build="round")
    _, _, hy = person(spec)
    cap = (f'<path d="M84 {hy - 40} C92 {hy - 62} 148 {hy - 62} 156 {hy - 40} C140 {hy - 46} 100 {hy - 46} 84 {hy - 40} Z" fill="#fff" {S(o, 3.5)}/>'
           f'<path d="M96 {hy - 46} C106 {hy - 50} 134 {hy - 50} 144 {hy - 46}" stroke="#7a8fc8" stroke-width="3" fill="none"/>'
           f'<path d="M116 {hy - 60} h8 v5 h5 v8 h-5 v5 h-8 v-5 h-5 v-8 h5 Z" fill="#e23b3b" {S(o, 2)}/>')
    pocket = (f'<rect x="102" y="198" width="36" height="28" rx="5" fill="#fff" {S(o, 3)}/>'
              f'<path d="M120 220 C108 212 110 202 120 208 C130 202 132 212 120 220 Z" fill="#e0567a"/>'
              f'<rect x="126" y="186" width="9" height="16" rx="3" fill="#9ad4ff" {S(o, 2)}/>')
    return _person(spec, extra=cap + pocket)


def guard_tam():
    """A castle guard: tall, castle-blue tabard with a gold tower, helmet, and a spear gripped in the moving arm."""
    spec = dict(skin="tan", robe="#3a6ac8", trim="#ffd34d", hair="#3a2a1c", hairstyle="short", hat="helmet", build="tall")
    tower = f'<path d="M110 196 v-18 h6 v6 h8 v-6 h6 v18 Z" fill="#ffd34d" {S(o, 2.5)}/>'
    arm = (f'<path d="M190 244 L200 78" {S("#7a4a26", 6)}/><path d="M201 62 L210 90 L190 89 Z" fill="#c9ced6" {S(o, 4)}/>'
           + sleeve("M151 163 C164 172 176 184 186 196", "#3a6ac8", 20, (190, 198)))
    return _person(spec, extra=tower, arm=arm, drop_right_hand=True, tf=fit(0.92))


def sir_dash():
    """The knight who gallops into camp shouting that the princess is gone: silver tunic, a gold-trimmed helmet with a
    tall red plume (so he never looks like the guard), a shield, and the message he carries, a rolled scroll with a red
    seal, held up in the moving arm."""
    spec = dict(skin="rosy", robe="#b8c2cf", trim="#e23b3b", hair="#c98a32", hairstyle="short", hat="helmet", build="tall")
    _, _, hy = person(spec)
    plume = (f'<path d="M120 {hy - 74} C116 {hy - 98} 140 {hy - 108} 162 {hy - 96} C148 {hy - 92} 136 {hy - 86} 126 {hy - 72} Z" fill="#e23b3b" {S(o, 3.5)}/>'
             f'<path d="M124 {hy - 80} C130 {hy - 92} 140 {hy - 98} 154 {hy - 98}" stroke="#ff8a8a" stroke-width="3" fill="none" stroke-linecap="round"/>'
             f'<path d="M72 {hy - 14} C100 {hy - 22} 140 {hy - 22} 168 {hy - 14}" stroke="#ffd34d" stroke-width="7" fill="none" stroke-linecap="round"/>')
    shield = (f'<path d="M58 176 C58 168 90 166 92 176 L90 214 C86 230 64 230 60 214 Z" fill="#e23b3b" {S(o)}/>'
              f'<path d="M75 178 v40 M62 196 h28" stroke="#ffd34d" stroke-width="5"/>')
    scroll = (f'<rect x="168" y="132" width="20" height="48" rx="8" fill="#f6ead0" {S(o, 3)} transform="rotate(20 178 156)"/>'
              f'<circle cx="182" cy="160" r="6" fill="#c7354a" {S(o, 2)}/>')
    arm = sleeve("M151 163 C162 166 170 170 176 176", "#b8c2cf", 20) + scroll + f'<circle cx="178" cy="178" r="11" fill="url(#skin)" {S(o, 3.5)}/>'
    return _person(spec, extra=plume + shield, arm=arm, drop_right_hand=True)


def herald_pim():
    """The race herald: striped tabard, bandana, and a long golden trumpet with a big bell and a hanging flag, raised
    to the lips."""
    spec = dict(skin="brown", robe="#e2753a", trim="#ffd34d", hair="#2a1c10", hairstyle="curly", hat="bandana", hatcolor="#3fae52", build="slim")
    stripes = "".join(f'<path d="M{104 + k * 10} 150 L{100 + k * 12} 240" stroke="#ffd34d" stroke-width="4" opacity="0.8"/>' for k in range(4))
    # a long side-on trumpet raised to the lips: mouthpiece at the mouth (120, hy + 30), a straight tube with a loop
    # running out to the right, a wide bell at the end, and a square banner hanging from the tube
    my = 121
    tube = f"M128 {my} L210 {my - 12}"
    horn = (f'<path d="M176 {my - 6} L206 {my - 10} L208 {my + 22} L178 {my + 26} Z" fill="#3fae52" {S(o, 3)}/>'
            + "".join(f'<path d="M{180 + k * 7} {my + 25 - k} l0 7" stroke="#ffd34d" stroke-width="3" stroke-linecap="round"/>' for k in range(4))
            + f'<path d="M192 {my + 2} l3 6 6 1 -5 4 2 6 -6 -3 -6 3 2 -6 -5 -4 6 -1 Z" fill="#ffd34d"/>'
            f'<path d="{tube}" stroke="{o}" stroke-width="12" stroke-linecap="round"/><path d="{tube}" stroke="#f2c230" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M150 {my - 3} C148 {my - 22} 172 {my - 26} 174 {my - 7}" stroke="{o}" stroke-width="10" fill="none"/>'
            f'<path d="M150 {my - 3} C148 {my - 22} 172 {my - 26} 174 {my - 7}" stroke="#f2c230" stroke-width="5" fill="none"/>'
            f'<rect x="124" y="{my - 6}" width="8" height="12" rx="3" fill="#c98a12" {S(o, 2.5)}/>'
            f'<path d="M206 {my - 18} L232 {my - 36} L234 {my + 10} L208 {my - 4} Z" fill="#ffd34d" {S(o, 3.5)}/>'
            f'<ellipse cx="233" cy="{my - 13}" rx="5" ry="23" fill="#c98a12" {S(o, 3)}/>'
            f'<path d="M212 {my - 17} L226 {my - 28}" stroke="#fff6c2" stroke-width="3" stroke-linecap="round"/>')
    arm = sleeve(f"M151 163 C160 152 164 140 164 {my + 6}", "#e2753a", 20) + horn + f'<circle cx="164" cy="{my - 2}" r="11" fill="url(#skin)" {S(o, 3.5)}/>'
    # the trumpet arm is part of the body, not a swinging layer, so the mouthpiece stays at the lips
    return _person(spec, extra=stripes + arm, drop_right_hand=True)


def knitter_nan():
    """The knitter at the Winter Market: a shawl, a woolly hat, and in the moving arm a soft striped scarf hanging from
    two needles held in a shallow V, with the yarn trailing down."""
    spec = dict(skin="rosy", robe="#8a5ab8", trim="#ffffff", hair="#f2f2f8", hairstyle="short", build="round")
    _, _, hy = person(spec)
    defs_clip = f'<clipPath id="nanhat"><path d="M72 {hy - 14} C68 {hy - 80} 172 {hy - 80} 168 {hy - 14} Z"/></clipPath>'
    hat = (f'<defs>{defs_clip}</defs><path d="M72 {hy - 14} C68 {hy - 80} 172 {hy - 80} 168 {hy - 14} C150 {hy - 26} 90 {hy - 26} 72 {hy - 14} Z" fill="#3fae9a" {S(o)}/>'
           f'<g clip-path="url(#nanhat)">' + "".join(f'<path d="M{80 + k * 16} {hy - 20} v-50" stroke="#2f8a7a" stroke-width="3" opacity="0.7"/>' for k in range(6)) + '</g>'
           f'<path d="M72 {hy - 14} C68 {hy - 80} 172 {hy - 80} 168 {hy - 14}" fill="none" {S(o)}/>'
           f'<circle cx="120" cy="{hy - 72}" r="14" fill="#fff" {S(o, 3.5)}/>')
    shawl = (f'<path d="M70 150 C90 168 150 168 170 150 L178 176 C150 196 90 196 62 176 Z" fill="#e0567a" {S(o, 3.5)}/>'
             + "".join(f'<path d="M{70 + k * 13} {178 + (k % 2) * 4} l-3 12" stroke="#e0567a" stroke-width="3" stroke-linecap="round"/>' for k in range(9)))
    # the knitting: two needles crossing at the hand, and a soft striped scarf hanging from them with a wavy, fringed end
    stripes = "".join(f'<path d="M136 {y} C150 {y + 4} 166 {y - 4} 180 {y}" stroke="{c}" stroke-width="5" fill="none"/>'
                      for y, c in ((212, "#e0567a"), (222, "#fff"), (232, "#e0567a")))
    knit = (f'<clipPath id="nanknit"><path d="M138 198 C150 202 166 202 178 198 C182 214 176 228 180 244 C172 250 164 242 158 248 C150 252 144 244 136 246 C140 230 134 214 138 198 Z"/></clipPath>'
            f'<path d="M138 198 C150 202 166 202 178 198 C182 214 176 228 180 244 C172 250 164 242 158 248 C150 252 144 244 136 246 C140 230 134 214 138 198 Z" fill="#3fae9a" {S(o, 3)}/>'
            f'<g clip-path="url(#nanknit)">{stripes}</g>'
            + "".join(f'<path d="M{140 + k * 8} {246 + (k % 2) * 2} l-1 8" stroke="#3fae9a" stroke-width="3" stroke-linecap="round"/>' for k in range(6))
            + f'<path d="M132 200 L182 186 M136 186 L184 202" stroke="#c9a46a" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="182" cy="186" r="4" fill="#e0567a" {S(o, 1.5)}/><circle cx="136" cy="186" r="4" fill="#e0567a" {S(o, 1.5)}/>'
            f'<path d="M178 230 C190 236 192 248 200 250" stroke="#e0567a" stroke-width="3" fill="none"/>')
    arm = sleeve("M151 163 C160 174 162 184 158 194", "#8a5ab8", 20) + knit + f'<circle cx="158" cy="194" r="11" fill="url(#skin)" {S(o, 3.5)}/>'
    return _person(spec, extra=shawl + hat, arm=arm, drop_right_hand=True)


def tinker_dob():
    """Suspect one at Pennywhistle: a tinker with a tool belt (hammer and spanner) and a long red scarf (the thief wore a red scarf too)."""
    spec = dict(skin="tan", robe="#6a8a4a", trim="#c9a46a", hair="#5a3320", hairstyle="wild", prop="bag", build="slim")
    _, _, hy = person(spec)
    scarf = (f'<path d="M86 {hy + 44} C100 {hy + 56} 140 {hy + 56} 154 {hy + 44} L156 {hy + 60} C140 {hy + 72} 100 {hy + 72} 84 {hy + 60} Z" fill="#e23b3b" {S(o, 3.5)}/>'
             f'<path d="M136 {hy + 62} L150 {hy + 118} L132 {hy + 116} L126 {hy + 66} Z" fill="#e23b3b" {S(o, 3.5)}/>'
             f'<path d="M134 {hy + 116} l-2 10 M141 {hy + 117} l0 10 M148 {hy + 118} l2 10" stroke="#e23b3b" stroke-width="3" stroke-linecap="round"/>')
    tools = (f'<path d="M70 214 C96 222 144 222 170 214" stroke="#6b4a32" stroke-width="9" fill="none" stroke-linecap="round"/>'
             f'<path d="M88 214 L84 252" stroke="#8a5a32" stroke-width="7" stroke-linecap="round"/>'
             f'<rect x="72" y="204" width="30" height="14" rx="3" fill="#9aa4b0" transform="rotate(-6 87 211)" {S(o, 3)}/>'
             f'<path d="M108 218 L104 250" stroke="#9aa4b0" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M98 252 C98 262 112 262 112 252 L108 256 L102 256 Z" fill="#9aa4b0" {S(o, 2.5)}/>')
    return _person(spec, extra=scarf + tools)


def juggler_jo():
    """Suspect three at Pennywhistle: a market juggler in a black eye mask (the thief wore a mask too), a two-colour
    jester cap and three juggling balls."""
    spec = dict(skin="fair", robe="#e0567a", trim="#ffd34d", hair="#c98a32", hairstyle="short", build="slim")
    _, _, hy = person(spec)
    mask = (f'<path d="M84 {hy - 6} C98 {hy - 16} 112 {hy - 12} 120 {hy - 4} C128 {hy - 12} 142 {hy - 16} 156 {hy - 6} '
            f'C158 {hy + 8} 146 {hy + 16} 132 {hy + 12} C126 {hy + 10} 122 {hy + 6} 120 {hy + 4} C118 {hy + 6} 114 {hy + 10} 108 {hy + 12} '
            f'C94 {hy + 16} 82 {hy + 8} 84 {hy - 6} Z" fill="#2a2030" {S(o, 3)}/>')
    cap = (f'<path d="M78 {hy - 32} C80 {hy - 62} 118 {hy - 72} 120 {hy - 40} Z" fill="#3a8ad6" {S(o, 3.5)}/>'
           f'<path d="M120 {hy - 40} C122 {hy - 72} 160 {hy - 62} 162 {hy - 32} Z" fill="#ffd34d" {S(o, 3.5)}/>'
           f'<path d="M78 {hy - 32} C70 {hy - 46} 62 {hy - 40} 64 {hy - 28} M162 {hy - 32} C170 {hy - 46} 178 {hy - 40} 176 {hy - 28}" stroke="{o}" stroke-width="3" fill="none"/>'
           f'<circle cx="64" cy="{hy - 26}" r="7" fill="#ffd34d" {S(o, 2.5)}/><circle cx="176" cy="{hy - 26}" r="7" fill="#3a8ad6" {S(o, 2.5)}/>'
           f'<path d="M76 {hy - 30} C100 {hy - 40} 140 {hy - 40} 164 {hy - 30}" stroke="{o}" stroke-width="4" fill="none"/>')
    balls = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" {S(o, 2.5)}/>' for x, y, c in ((176, 150, "#e23b3b"), (196, 128, "#3fae52"), (210, 156, "#3a8ad6")))
    return _person(spec, extra=mask + cap + balls)


def lady_plume():
    """Suspect two: a grand lady with a big feathered hat (the thief had a feather too)."""
    spec = dict(skin="brown", robe="#3a9a9a", trim="#ffd34d", hair="#2a1c10", hairstyle="long", build="tall")
    _, _, hy = person(spec)
    hat = (f'<ellipse cx="120" cy="{hy - 30}" rx="74" ry="14" fill="#5a3a8a" {S(o)}/>'
           f'<path d="M84 {hy - 32} C86 {hy - 70} 154 {hy - 70} 156 {hy - 32} Z" fill="#6a4a9a" {S(o)}/>'
           f'<path d="M86 {hy - 40} L154 {hy - 40}" stroke="#ffd34d" stroke-width="7"/>'
           f'<path d="M150 {hy - 46} C176 {hy - 96} 214 {hy - 110} 226 {hy - 96} C206 {hy - 90} 182 {hy - 70} 158 {hy - 40} Z" fill="#ffb3d0" {S(o, 3.5)}/>'
           f'<path d="M156 {hy - 46} C178 {hy - 80} 200 {hy - 94} 220 {hy - 98}" stroke="#e0567a" stroke-width="3" fill="none"/>')
    return _person(spec, extra=hat, tf=fit(0.9))


# ---------------------------------------------------------------- goblins

def _ears(cx, y, span, size, skin, inner="#ff9ab0"):
    l = f'M{cx - span} {y} C{cx - span - size} {y - size * 0.5} {cx - span - size * 1.4} {y - size * 0.2} {cx - span - size * 1.6} {y - size * 0.35} C{cx - span - size} {y + size * 0.35} {cx - span - size * 0.4} {y + size * 0.4} {cx - span} {y + size * 0.3} Z'
    r = f'M{cx + span} {y} C{cx + span + size} {y - size * 0.5} {cx + span + size * 1.4} {y - size * 0.2} {cx + span + size * 1.6} {y - size * 0.35} C{cx + span + size} {y + size * 0.35} {cx + span + size * 0.4} {y + size * 0.4} {cx + span} {y + size * 0.3} Z'
    il = f'M{cx - span - 4} {y + 2} C{cx - span - size * 0.8} {y - size * 0.2} {cx - span - size * 1.1} {y - size * 0.1} {cx - span - size * 1.3} {y - size * 0.2} C{cx - span - size * 0.8} {y + size * 0.2} {cx - span - size * 0.3} {y + size * 0.22} {cx - span - 4} {y + size * 0.18} Z'
    ir = f'M{cx + span + 4} {y + 2} C{cx + span + size * 0.8} {y - size * 0.2} {cx + span + size * 1.1} {y - size * 0.1} {cx + span + size * 1.3} {y - size * 0.2} C{cx + span + size * 0.8} {y + size * 0.2} {cx + span + size * 0.3} {y + size * 0.22} {cx + span + 4} {y + size * 0.18} Z'
    return (f'<path d="{l}" fill="url(#{skin})" {S(o)}/><path d="{r}" fill="url(#{skin})" {S(o)}/>'
            f'<path d="{il}" fill="{inner}" opacity="0.8"/><path d="{ir}" fill="{inner}" opacity="0.8"/>')


def grubnik():
    """Grubnik, King of the Goblins: round and grumpy-shy, a too-big crown, a purple robe with a white fur collar,
    and a sceptre made from a stolen signpost in his moving arm."""
    defs = grad("gk", GOBLIN) + grad("gr", "#7a3fb8", "lin") + grad("gf", "#fbf6ee")
    body = (
        f'<path d="M50 246 C46 196 66 152 96 142 C110 138 130 138 144 142 C174 152 194 196 190 246 Z" fill="url(#gr)" {S(o)}/>'
        f'<path d="M56 236 L184 236" stroke="#ffd34d" stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M120 150 L120 236" stroke="{dark("#7a3fb8", 0.3)}" stroke-width="4"/>'
        f'<circle cx="120" cy="176" r="5" fill="#ffd34d" {S(o, 2)}/><circle cx="120" cy="200" r="5" fill="#ffd34d" {S(o, 2)}/>'
        f'<path d="M76 152 C90 136 150 136 164 152 C170 168 150 176 120 172 C90 176 70 168 76 152 Z" fill="url(#gf)" {S(o, 3.5)}/>'
        + "".join(f'<path d="M{86 + k * 14} {156 + (k % 2) * 6} l3 6" stroke="#2a2a2a" stroke-width="3" stroke-linecap="round"/>' for k in range(6))
        + f'<ellipse cx="86" cy="246" rx="20" ry="8" fill="url(#gk)" {S(o, 3.5)}/><ellipse cx="154" cy="246" rx="20" ry="8" fill="url(#gk)" {S(o, 3.5)}/>'
        f'<circle cx="62" cy="208" r="13" fill="url(#gk)" {S(o, 3.5)}/>'
        + _ears(120, 96, 46, 40, "gk")
        + f'<ellipse cx="120" cy="100" rx="54" ry="50" fill="url(#gk)" {S(o)}/>'
        f'<path d="M110 100 C104 120 110 132 124 130 C134 128 134 118 128 110" fill="{dark(GOBLIN, 0.1)}" {S(o, 3)}/>'
        f'{cheeks(84, 156, 120, "#ff9a9a", 9, 5)}'
        # the crown is too big, and slips to one side
        f'<g transform="rotate(-10 120 52)"><path d="M74 66 L78 20 L98 44 L120 12 L142 44 L162 20 L166 66 C140 58 100 58 74 66 Z" fill="#ffd34d" {S(o)}/>'
        f'<circle cx="120" cy="40" r="7" fill="#e23b3b" {S(o, 2.5)}/><circle cx="96" cy="56" r="4" fill="#3a9ad6"/><circle cx="144" cy="56" r="4" fill="#3fae52"/></g>'
        f'<path d="M84 80 C92 74 102 72 110 76 M156 80 C148 74 138 72 130 76" stroke="{o}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    )
    # arm from the shoulder; the sceptre is a short signpost with a heart picture, held low so it clears his ear,
    # his crown and the edge of the frame at both ends of its swing
    arm = (f'<path d="M178 226 L194 160" stroke="{o}" stroke-width="12" stroke-linecap="round"/><path d="M178 226 L194 160" stroke="#8a5a32" stroke-width="7" stroke-linecap="round"/>'
           f'<path d="M180 138 h34 l10 12 l-10 12 h-34 Z" fill="#e9d2a8" {S(o, 3.5)}/>'
           f'<path d="M197 158 C188 152 190 142 197 146 C204 142 206 152 197 158 Z" fill="#e0567a" {S(o, 1.5)}/>'
           + sleeve("M151 163 C164 172 174 186 178 200", "#7a3fb8", 24, (182, 204), "url(#gk)"))
    eo, ec = eyes(98, 142, 100, r=9, white=True, pupil="#2a4a1c")
    calm = f'<path d="M104 140 C112 134 128 134 136 140" stroke="{o}" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M112 137 L114 144 L118 138 Z" fill="#fff" {S(o, 1.5)}/>'
    talk = f'<ellipse cx="120" cy="142" rx="14" ry="11" fill="#7a1f22" {S(o, 3)}/><path d="M110 134 L113 142 L117 135 Z" fill="#fff"/><ellipse cx="120" cy="148" rx="7" ry="3" fill="#ff7b8a"/>'
    return rig(defs, body, (eo, ec), (calm, talk), arm=arm, shadow=ground_shadow(rx=72))


def snig():
    """Snig, Grubnik's nephew and the little goblin from the first dungeon, so he wears that goblin's brown tunic, big
    round head and long ears: a patched tunic, a satchel of
    stolen letters, and a waving arm."""
    defs = grad("sk", GOBLIN) + grad("st", "#b5835a", "lin")
    body = (
        f'<path d="M80 244 C76 210 86 180 98 170 C110 164 130 164 142 170 C154 180 164 210 160 244 Z" fill="url(#st)" {S(o)}/>'
        f'<rect x="102" y="208" width="18" height="14" fill="#e8b84a" {S(o, 2)}/>'
        f'<path d="M92 172 L156 222" stroke="#6b4a32" stroke-width="5"/>'
        f'<path d="M146 214 h26 v24 h-26 Z" fill="#7a4e2a" {S(o, 3.5)}/><path d="M146 214 h26 l-4 9 h-18 Z" fill="#5a3a1c" {S(o, 2.5)}/>'
        f'<ellipse cx="100" cy="246" rx="15" ry="7" fill="url(#sk)" {S(o, 3)}/><ellipse cx="140" cy="246" rx="15" ry="7" fill="url(#sk)" {S(o, 3)}/>'
        f'<circle cx="84" cy="214" r="10" fill="url(#sk)" {S(o, 3.5)}/>'
        + _ears(120, 104, 50, 44, "sk")
        + f'<ellipse cx="120" cy="108" rx="56" ry="52" fill="url(#sk)" {S(o)}/>'
        f'<path d="M100 58 C104 46 112 44 116 50 M126 56 C132 44 140 46 138 56" stroke="{o}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="120" cy="116" rx="7" ry="5" fill="{dark(GOBLIN, 0.15)}"/>'
        f'{cheeks(84, 156, 126, "#ff9a9a", 7, 4)}'
    )
    arm = sleeve("M146 178 C156 168 164 158 168 144", GOBLIN, 15, (168, 140), "url(#sk)")
    return rig(defs, body, eyes(98, 142, 102, r=12, white=True, pupil="#3a2410"), mouth(120, 136, 14), arm=arm,
               tf=fit(0.96), shadow=ground_shadow(rx=46))


# ---------------------------------------------------------------- foxes

def masked_thief():
    """Rascal in disguise, the pie thief of Pennywhistle: a black mask, a red scarf, and a
    stolen pie in his moving arm. Built on Rascal's own painting so the child can spot it's him."""
    svg = fox()
    mask = (f'<path d="M66 92 C84 78 104 82 120 92 C136 82 156 78 174 92 C176 106 164 116 146 112 C134 110 126 104 120 100 '
            f'C114 104 106 110 94 112 C76 116 64 106 66 92 Z" fill="#2a2030" {S(o, 3)}/>'
            '')
    scarf = (f'<path d="M84 152 C100 166 140 166 156 152 L160 168 C140 182 100 182 80 168 Z" fill="#e23b3b" {S(o, 3.5)}/>'
             f'<path d="M96 170 L84 212 L102 210 L108 174 Z" fill="#e23b3b" {S(o, 3.5)}/>')
    feather = f'<path d="M164 56 C176 30 196 22 206 28 C194 36 182 48 170 64 Z" fill="#ffb3d0" {S(o, 3)}/>'
    # the pink feather tucked behind the right ear, with its quill line, so it reads as a feather
    feather = (f'<path d="M154 66 C164 40 184 26 198 26 C192 44 178 60 160 74 Z" fill="#ffb3d0" {S(o, 3)}/>'
               f'<path d="M150 78 C164 58 178 42 194 30" stroke="#c0507a" stroke-width="3" fill="none" stroke-linecap="round"/>')
    # the body group ends right before the eye-open group
    svg = svg.replace('</g>\n<g id="eye-open">', mask + scarf + '</g>\n<g id="eye-open">', 1)
    svg = svg.replace('<g id="body">', '<g id="body">' + feather, 1)
    # closed eyes are drawn light, so a blink shows against the black mask
    a = svg.index('<g id="eye-closed">'); b = svg.index('</g>', a)
    svg = svg[:a] + svg[a:b].replace(f'stroke="{INK}"', 'stroke="#fff1d6"') + svg[b:]
    # a round pie seen from above and a little in front: crust rim, lattice top and berries all face the viewer
    px, py = 186, 196
    pie = (f'<ellipse cx="{px}" cy="{py + 6}" rx="34" ry="24" fill="#c98a4a" {S(o, 3.5)}/>'
           f'<ellipse cx="{px}" cy="{py}" rx="34" ry="24" fill="#b8324a" {S(o, 3.5)}/>'
           f'<clipPath id="pietop"><ellipse cx="{px}" cy="{py}" rx="30" ry="20"/></clipPath><g clip-path="url(#pietop)">'
           + "".join(f'<path d="M{px - 30 + k * 15} {py - 24} V{py + 24}" stroke="#e8b860" stroke-width="6"/>' for k in range(5))
           + "".join(f'<path d="M{px - 36} {py - 12 + k * 12} H{px + 36}" stroke="#e8b860" stroke-width="6"/>' for k in range(3))
           + f'</g><ellipse cx="{px}" cy="{py}" rx="34" ry="24" fill="none" stroke="#e8b860" stroke-width="6"/>'
           f'<ellipse cx="{px}" cy="{py}" rx="37" ry="27" fill="none" {S(o, 3)}/>')
    arm = sleeve("M151 163 C160 180 164 196 166 214", "#f08a35", 20) + pie + f'<circle cx="166" cy="216" r="12" fill="#f08a35" {S(o, 3.5)}/>'
    return svg.replace('<g id="eye-open">', f'<g id="arm">{arm}</g>\n<g id="eye-open">', 1)


def fox_cubs():
    """Rascal's two hungry cubs, sitting together; their tails wag as one layer."""
    orange, cream = "#f39a4a", "#fff1d6"
    defs = grad("cb", orange) + grad("cc", cream)

    def cub(cx, by, s):
        return (f'<g transform="translate({cx} {by}) scale({s}) translate(-120 -244)">'
                f'<path d="M84 244 C80 210 92 184 104 176 C114 170 126 170 136 176 C148 184 160 210 156 244 Z" fill="url(#cb)" {S(o)}/>'
                f'<ellipse cx="120" cy="222" rx="20" ry="22" fill="url(#cc)" {S(o, 3)}/>'
                f'<path d="M80 118 L72 66 L106 96 Z M160 118 L168 66 L134 96 Z" fill="url(#cb)" {S(o)}/>'
                f'<path d="M82 108 L78 80 L98 98 Z M158 108 L162 80 L142 98 Z" fill="#3a2418"/>'
                f'<path d="M70 136 C68 100 94 90 120 90 C146 90 172 100 170 136 C168 158 148 170 120 170 C92 170 72 158 70 136 Z" fill="url(#cb)" {S(o)}/>'
                f'<path d="M72 140 C88 148 104 152 120 152 C136 152 152 148 168 140 C164 160 146 172 120 172 C94 172 76 160 72 140 Z" fill="url(#cc)" {S(o, 3)}/>'
                f'<ellipse cx="120" cy="144" rx="8" ry="6" fill="#2a1c14"/>'
                f'{cheeks(88, 152, 146, "#ff9a9a", 7, 4)}</g>')

    def tail(cx, by, s):
        return (f'<g transform="translate({cx} {by}) scale({s}) translate(-120 -244)">'
                f'<path d="M150 238 C196 234 206 196 190 168 C186 196 176 210 148 214 Z" fill="url(#cb)" {S(o)}/>'
                f'<path d="M190 172 C202 184 202 204 194 220 C190 206 188 190 190 172 Z" fill="url(#cc)" {S(o, 3)}/></g>')

    # the tails root under the right cub's back; both sit within the wag pivot's reach
    body = cub(74, 248, 0.9) + cub(160, 248, 0.94)
    t = tail(74, 248, 0.9) + tail(150, 248, 0.94)

    def two_eyes(open_):
        out = ""
        for cx, s in ((74, 0.9), (160, 0.94)):
            e_o, e_c = eyes(104, 136, 128, r=7.5, pupil="#2a1c14")
            out += f'<g transform="translate({cx} 248) scale({s}) translate(-120 -244)">{e_o if open_ else e_c}</g>'
        return out

    def two_mouths(talk):
        out = ""
        for cx, s in ((74, 0.9), (160, 0.94)):
            m_c, m_t = mouth(120, 160, 14)
            out += f'<g transform="translate({cx} 248) scale({s}) translate(-120 -244)">{m_t if talk else m_c}</g>'
        return out

    return rig(defs, body, (two_eyes(True), two_eyes(False)), (two_mouths(False), two_mouths(True)), tail=t,
               shadow=ground_shadow(rx=104))


# ---------------------------------------------------------------- the Ink Shadow, and what it becomes

def ink_shadow(scary=False):
    """The Ink Shadow as the child finally meets it: a tall, soft shape of spilled ink that floats, with a blank torn
    page where its heart should be (it is a page that never got a story). Drooping wispy arms are the two wing
    layers, with a ragged hem of drips.

    [scary] is how it looks when first met in the finale: a little scary but not too much (decided Nov 28). It is
    taller, with spiky wisps on its head, clawed arm tips, glowing amber eyes under a frown and a purple aura. The
    plain version is the same creature once the child learns its story: sad, with big wet eyes and a tear."""
    defs = ('<radialGradient id="ik" cx="0.42" cy="0.28" r="0.9"><stop offset="0" stop-color="#6a5a9a"/>'
            '<stop offset="0.6" stop-color="#3a2d66"/><stop offset="1" stop-color="#1e1640"/></radialGradient>'
            '<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf2"/><stop offset="1" stop-color="#e8dcc0"/></linearGradient>'
            '<radialGradient id="aura" cx="0.5" cy="0.5" r="0.5"><stop offset="0.55" stop-color="#8a5ad6" stop-opacity="0.2"/><stop offset="1" stop-color="#8a5ad6" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="eyeglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff3a0"/><stop offset="0.6" stop-color="#ffc040"/><stop offset="1" stop-color="#e88a10"/></radialGradient>')
    edge = "#120a2a"
    top = 26 if scary else 40
    head = (f'C186 {top + 34} 196 160 182 222' if not scary else f'C130 32 140 22 150 10 C150 30 150 42 160 52 C168 44 176 38 186 34 C180 56 178 70 180 84 C194 120 194 172 182 222')
    left = (f'C44 160 54 74 120 {top}' if not scary else f'C46 172 46 120 60 84 C62 70 60 56 54 34 C64 38 72 44 80 52 C90 42 90 30 90 10 C100 22 110 32 120 {top}')
    body = (
        (f'<ellipse cx="120" cy="130" rx="118" ry="128" fill="url(#aura)"/>' if scary else "")
        + f'<path d="M58 222 {left} {head} C172 214 166 236 154 224 C146 242 134 222 126 238 '
        f'C116 222 104 242 94 226 C84 238 72 216 58 222 Z" fill="url(#ik)" {S(edge)}/>'
        f'<ellipse cx="96" cy="84" rx="12" ry="26" fill="#fff" opacity="0.12" transform="rotate(24 96 84)"/>'
        # the blank page on its chest, with a torn edge
        f'<path d="M98 150 L142 146 L146 196 L136 192 L130 200 L120 194 L112 202 L104 196 Z" fill="url(#pg)" {S(edge, 3)}/>'
        f'<path d="M134 146 L142 146 L142 156 Z" fill="#cfc2a4" {S(edge, 2)}/>'
        # drips under the hem
        + "".join(f'<path d="M{x - 6} {y} C{x - 6} {y + 8} {x - 3} {y + 14} {x} {y + 18} C{x + 3} {y + 14} {x + 6} {y + 8} {x + 6} {y} Z" fill="#1e1640"/>'
                  for x, y in [(76, 222), (126, 232), (160, 222)])
    )
    claw = lambda x, y, d: (f'<path d="M{x} {y} l{-6 * d} 12 M{x + 6 * d} {y + 2} l{-2 * d} 13 M{x + 12 * d} {y} l{2 * d} 12" '
                            f'stroke="{edge}" stroke-width="5" stroke-linecap="round"/>' if scary else f'<circle cx="{x + 4 * d}" cy="{y + 4}" r="5" fill="#2a1f50"/>')
    wl = (f'<path d="M70 118 C40 128 30 160 36 192 C42 204 52 200 52 188 C50 164 58 146 76 138 Z" fill="url(#ik)" {S(edge)}/>' + claw(40, 194, 1))
    wr = (f'<path d="M170 118 C200 128 210 160 204 192 C198 204 188 200 188 188 C190 164 182 146 164 138 Z" fill="url(#ik)" {S(edge)}/>' + claw(200, 194, -1))
    if scary:
        eo = (f'<path d="M80 100 C84 88 112 88 116 104 C108 120 86 118 80 100 Z" fill="url(#eyeglow)" {S(edge, 3)}/>'
              f'<path d="M160 100 C156 88 128 88 124 104 C132 120 154 118 160 100 Z" fill="url(#eyeglow)" {S(edge, 3)}/>'
              f'<circle cx="100" cy="104" r="6" fill="#3a1a08"/><circle cx="140" cy="104" r="6" fill="#3a1a08"/>'
              f'<path d="M80 86 C90 84 104 86 114 92 M160 86 C150 84 136 86 126 92" stroke="#8a7ac8" stroke-width="5" fill="none" stroke-linecap="round"/>')
        ec = f'<path d="M80 104 C90 110 106 110 116 104 M124 104 C134 110 150 110 160 104" stroke="#ffc040" stroke-width="5" fill="none" stroke-linecap="round"/>'
        calm = f'<path d="M100 142 C108 134 114 140 120 134 C126 140 132 134 140 142" stroke="#fff8d0" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        talk = f'<ellipse cx="120" cy="142" rx="14" ry="11" fill="#120a2a" stroke="#fff8d0" stroke-width="4"/>'
    else:
        eo = (f'<ellipse cx="98" cy="108" rx="18" ry="22" fill="#fff8d0" {S(edge, 3)}/><ellipse cx="142" cy="108" rx="18" ry="22" fill="#fff8d0" {S(edge, 3)}/>'
              f'<circle cx="100" cy="114" r="10" fill="#1e1640"/><circle cx="144" cy="114" r="10" fill="#1e1640"/>'
              f'<circle cx="104" cy="109" r="4" fill="#fff"/><circle cx="148" cy="109" r="4" fill="#fff"/>'
              # sad brows and one tear
              f'<path d="M80 82 C88 88 100 88 110 82 M130 82 C140 88 152 88 160 82" stroke="#8a7ac8" stroke-width="4" fill="none" stroke-linecap="round"/>'
              f'<path d="M86 130 C82 140 84 146 88 146 C92 146 94 140 86 130 Z" fill="#9ad4ff" {S("#4a6a9a", 1.5)}/>')
        ec = f'<path d="M80 112 C88 122 108 122 116 112 M124 112 C132 122 152 122 160 112" stroke="#fff8d0" stroke-width="5" fill="none" stroke-linecap="round"/>'
        calm = f'<path d="M108 140 C116 134 124 134 132 140" stroke="#fff8d0" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
        talk = f'<ellipse cx="120" cy="140" rx="10" ry="9" fill="#120a2a" stroke="#fff8d0" stroke-width="4"/>'
    return rig(defs, body, (eo, ec), (calm, talk), wings=(wl, wr), shadow=ground_shadow(rx=60, op=0.12))


def page_sprite():
    """What the Ink Shadow becomes when the child gives it a story: a little floating page full of bright doodles of
    the adventures (a sun, a heart, a lantern, a wave), with paper flaps for arms."""
    defs = '<linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf2"/><stop offset="1" stop-color="#f0e2c0"/></linearGradient>'
    body = (
        f'<path d="M66 60 L160 56 L180 76 L176 214 L70 218 Z" fill="url(#pp)" {S(o)}/>'
        f'<path d="M160 56 L160 78 L180 76 Z" fill="#e2d2aa" {S(o, 3)}/>'
        + "".join(f'<path d="M80 {176 + k * 12} h{70 - k * 14}" stroke="#c9b890" stroke-width="3" stroke-linecap="round"/>' for k in range(3))
        # doodles
        + f'<circle cx="88" cy="78" r="9" fill="#ffd34d" {S(o, 2)}/>' + "".join(f'<path d="M{88 + 15 * c} {78 + 15 * s} l{4 * c} {4 * s}" stroke="#e8a020" stroke-width="3" stroke-linecap="round"/>' for c, s in [(1, 0), (-1, 0), (0, 1), (0, -1)])
        + f'<path d="M152 172 C138 162 140 150 152 156 C164 150 166 162 152 172 Z" fill="#e2574c" {S(o, 2)}/>'
        f'<rect x="76" y="154" width="12" height="16" rx="3" fill="#ffd77a" {S(o, 2)}/>'
        f'<path d="M100 168 q8 -8 16 0 q8 8 16 0" stroke="#3a8ad6" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
        f'{cheeks(94, 150, 128, "#ff9a9a", 8, 5)}'
    )
    wl = f'<path d="M74 130 C52 124 38 136 36 152 C50 148 60 150 72 158 Z" fill="url(#pp)" {S(o, 3.5)}/>'
    wr = f'<path d="M172 130 C194 124 206 136 208 152 C194 148 184 150 172 158 Z" fill="url(#pp)" {S(o, 3.5)}/>'
    return rig(defs, body, eyes(104, 140, 112, r=8), mouth(122, 134, 16), wings=(wl, wr), shadow=ground_shadow(rx=46, op=0.1))


PEOPLE = {
    "nurse_maud": nurse_maud, "guard_tam": guard_tam, "sir_dash": sir_dash, "herald_pim": herald_pim,
    "knitter_nan": knitter_nan, "tinker_dob": tinker_dob, "lady_plume": lady_plume, "juggler_jo": juggler_jo,
    "grubnik": grubnik, "snig": snig, "fox_cubs": fox_cubs, "ink_shadow": ink_shadow, "page_sprite": page_sprite,
}
MONSTERS = {"masked_thief": masked_thief, "ink_shadow": lambda: ink_shadow(scary=True)}


def sprites() -> dict:
    out = {}
    for pid, fn in PEOPLE.items():
        svg = fn()
        out[f"npc_{pid}"] = (svg, layers_of(svg))
    for mid, fn in MONSTERS.items():
        svg = fn()
        out[f"monster_{mid}_big" if mid == "ink_shadow" else f"monster_{mid}"] = (svg, layers_of(svg))
    return out
