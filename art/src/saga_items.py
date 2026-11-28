"""Clothing, special items and magic effects for the new stories (see the storyline document).

- Clothing follows gear.py: drawn once in the hero's 300x300 frame, so it is both the overlay laid over the hero
  (`gear_<id>`) and, shrunk, its bag icon (`item_<id>`).
- Items follow items.py: 160x160 icons with a soft shadow (`item_<id>`).
- Effects are transparent pictures the app lays over a scene or a character and animates (`fx_<id>`): it drifts,
  pulses, spins or falls them, so each is drawn centred with room to move.
"""
import math

import gear
from gear import G, S
from items import icon
from props import dark, doc, light, sparkle, star

INK = "#3d2a1c"


# ================================================================ clothing (hero frame: head ~(164, 97), body x 120..198 y 160..250)

def woolly_hat():
    """A knitted winter hat with a folded brim and a pompom, for the Winter Market. The ribs are clipped inside the hat
    so none pokes out, and the pompom sits low enough to stay inside the frame once worn."""
    c = "#3fae9a"
    dome = "M94 90 C86 22 242 22 234 90 C212 80 188 76 164 76 C140 76 116 80 94 90 Z"
    ribs = "".join(f'<path d="M{104 + k * 15} 88 V24" stroke="{dark(c, 0.3)}" stroke-width="3" opacity="0.6"/>' for k in range(9))
    return G("g", c) + f'<clipPath id="hatclip"><path d="{dome}"/></clipPath>', (
        f'<path d="{dome}" fill="url(#g)"/><g clip-path="url(#hatclip)">{ribs}</g><path d="{dome}" fill="none" {S()}/>'
        f'<path d="M94 86 C112 76 216 76 234 86 L234 100 C212 90 116 90 94 100 Z" fill="#e8f6f2" {S(INK, 3.5)}/>'
        f'<circle cx="164" cy="40" r="13" fill="#fff" {S()}/><circle cx="160" cy="36" r="4" fill="#fff" opacity="0.9"/>'
    ), (86, 12, 156, 92)


def paper_crown():
    """A paper party crown from the Storybook Ball, cut from a page with little drawings on it."""
    return G("g", "#fff3b0"), (
        f'<path d="M106 88 L110 42 L132 64 L164 30 L196 64 L218 42 L222 88 C194 80 134 80 106 88 Z" fill="url(#g)" {S()}/>'
        f'<circle cx="164" cy="58" r="8" fill="#e0567a" {S(INK, 2.5)}/><circle cx="130" cy="74" r="5" fill="#3a8ad6"/><circle cx="198" cy="74" r="5" fill="#3fae52"/>'
        f'<path d="M114 84 C142 78 186 78 214 84" stroke="#c9b27a" stroke-width="3" fill="none"/>'
    ), (96, 24, 136, 70)


def snow_coat():
    """A puffy red winter vest with white fur trim and toggles: sleeveless, so the hero's own sleeves show, and as
    narrow as the hero's body so the back hand stays in view."""
    c = "#d6453a"
    puffs = "".join(f'<path d="M142 {y} C156 {y + 8} 176 {y + 8} 196 {y}" stroke="{dark(c, 0.25)}" stroke-width="3" fill="none" opacity="0.7"/>' for y in (190, 210, 228))
    return G("g", c, "radial"), (
        f'<path d="M140 168 C154 158 178 158 198 170 C206 196 206 220 202 238 C176 246 158 246 142 238 C138 220 138 196 140 168 Z" fill="url(#g)" {S()}/>{puffs}'
        f'<path d="M142 164 C154 178 174 178 188 164 C186 156 144 156 142 164 Z" fill="#fbf6ee" {S(INK, 3.5)}/>'
        f'<path d="M140 234 C158 244 178 244 202 234 L202 244 C178 254 158 254 140 244 Z" fill="#fbf6ee" {S(INK, 3.5)}/>'
        f'<path d="M166 178 L166 236" stroke="{dark(c, 0.35)}" stroke-width="4"/>'
        + "".join(f'<rect x="158" y="{y}" width="16" height="6" rx="3" fill="#c9a46a" {S(INK, 2)}/>' for y in (190, 206, 222))
    ), (110, 152, 100, 116)


def race_bib():
    """The number bib racers wear in the Great Race: a white cloth square pinned to the chest. The number itself is
    drawn by the app over the blank circle, so one picture serves every racer."""
    return G("g", "#fbf6ee"), (
        f'<path d="M136 180 L184 180 L186 232 L134 232 Z" fill="url(#g)" {S()}/>'
        f'<circle cx="160" cy="207" r="17" fill="#fff" stroke="#3a8ad6" stroke-width="4.5"/>'
        f'<path d="M136 187 L184 187" stroke="#e23b3b" stroke-width="4.5"/><path d="M135 226 L185 226" stroke="#e23b3b" stroke-width="4.5"/>'
        f'<circle cx="141" cy="184" r="3" fill="#c9ced6" {S(INK, 1.5)}/><circle cx="179" cy="184" r="3" fill="#c9ced6" {S(INK, 1.5)}/>'
    ), (126, 172, 68, 68)


def snow_boots():
    """Fur-topped snow boots."""
    g, b = gear._boots("#7a5a8a", "#fbf6ee", shaft=246)
    fur = ('<path d="M118 250 C128 240 148 240 158 250 C148 260 128 260 118 250 Z M154 250 C164 240 184 240 194 250 C184 260 164 260 154 250 Z" '
           f'fill="#fbf6ee" {S(INK, 3)}/>')
    return g, b + fur, (110, 234, 100, 56)


GEAR = {"woolly_hat": woolly_hat, "paper_crown": paper_crown, "snow_coat": snow_coat, "race_bib": race_bib, "snow_boots": snow_boots}
gear.WORN_ON_HEAD.update({woolly_hat: (-12, 1.08, 1.08), paper_crown: (-10, 1.0, 1.0)})


# ================================================================ special items

def tapestry_thread():
    """A spool of golden thread from Ruby's torn tapestry, glowing a little."""
    return icon(G("w", "#a8703a") + G("t", "#ffd34d", "radial"), (
        '<circle cx="80" cy="80" r="62" fill="#ffe680" opacity="0.25"/>'
        f'<rect x="44" y="34" width="72" height="14" rx="5" fill="url(#w)" {S()}/><rect x="44" y="112" width="72" height="14" rx="5" fill="url(#w)" {S()}/>'
        f'<rect x="52" y="46" width="56" height="68" fill="url(#t)" {S()}/>'
        + "".join(f'<path d="M52 {54 + k * 9} L108 {58 + k * 9}" stroke="#c98a12" stroke-width="2.5" opacity="0.7"/>' for k in range(7))
        + f'<path d="M108 94 C130 96 136 116 124 132 C116 140 128 146 138 140" stroke="#ffd34d" stroke-width="5" fill="none" stroke-linecap="round"/>'
        + sparkle(130, 40, 10)
    ))


def mural_card():
    """One picture card from the Undercroft mural: a rounded tile with a small scene (the app shows a set of them to
    put in order). This plain one shows a sunrise, so 'first' reads at a glance."""
    return icon(G("c", "#f2e4c2"), (
        f'<rect x="28" y="28" width="104" height="104" rx="14" fill="url(#c)" {S()}/>'
        f'<rect x="38" y="38" width="84" height="84" rx="8" fill="#9fd3f2"/><path d="M38 96 Q80 80 122 96 V122 H38 Z" fill="#8fc462"/>'
        f'<circle cx="80" cy="96" r="18" fill="#ffd34d" {S("#e8a020", 3)}/>'
        + "".join(f'<path d="M{80 + 28 * math.cos(a):.0f} {96 - 28 * math.sin(a):.0f} l{8 * math.cos(a):.0f} {-8 * math.sin(a):.0f}" stroke="#e8a020" stroke-width="4" stroke-linecap="round"/>' for a in (0.5, 1.1, 1.57, 2.0, 2.6))
    ))


def letter_sign():
    """One of the signs Grubnik stole: a wooden signpost board with a picture spot and a letter spot, both blank so
    the app can draw any letter and its picture (B and a bridge, and so on). No words."""
    return icon(G("b", "#c99a5a"), (
        f'<path d="M76 150 L76 96" stroke="#7a4e2a" stroke-width="12" stroke-linecap="round"/>'
        f'<path d="M22 40 H124 L144 70 L124 100 H22 Z" fill="url(#b)" {S()}/>'
        f'<path d="M30 50 H120" stroke="#a8784a" stroke-width="3" opacity="0.6"/><path d="M30 90 H120" stroke="#a8784a" stroke-width="3" opacity="0.6"/>'
        f'<circle cx="54" cy="70" r="20" fill="#fbf2dc" {S(INK, 3)}/><rect x="86" y="52" width="36" height="36" rx="6" fill="#fbf2dc" {S(INK, 3)}/>'
        # the bag icon shows a sample (an apple and its letter); in the game the app draws the real pair over the spots
        f'<circle cx="54" cy="73" r="11" fill="#e23b3b" {S(INK, 2.5)}/><path d="M54 62 C54 58 58 56 62 56" stroke="#4a7a2a" stroke-width="3" fill="none"/>'
        f'<path d="M94 82 L104 58 L114 82 M98 74 H110" stroke="#3a6ac8" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    ))


def berry_pie():
    """The baker's pie that keeps vanishing from the windowsill."""
    return icon(G("p", "#e8b860", "radial") + G("f", "#b8324a"), (
        f'<ellipse cx="80" cy="112" rx="62" ry="22" fill="#c98a4a" {S()}/>'
        f'<path d="M20 104 C20 76 140 76 140 104 C140 120 110 128 80 128 C50 128 20 120 20 104 Z" fill="url(#p)" {S()}/>'
        + "".join(f'<path d="M{36 + k * 22} 90 L{44 + k * 22} 118" stroke="#c98a4a" stroke-width="7" stroke-linecap="round"/>' for k in range(5))
        + "".join(f'<path d="M30 {94 + k * 9} L130 {94 + k * 9}" stroke="#c98a4a" stroke-width="6" stroke-linecap="round" opacity="0.9"/>' for k in range(3))
        + f'<circle cx="62" cy="99" r="5" fill="url(#f)"/><circle cx="98" cy="108" r="5" fill="url(#f)"/><circle cx="82" cy="90" r="4" fill="url(#f)"/>'
        + "".join(f'<path d="M{60 + k * 18} 70 C{54 + k * 18} 60 {66 + k * 18} 52 {60 + k * 18} 42" stroke="#fff" stroke-width="4" fill="none" opacity="0.7" stroke-linecap="round"/>' for k in range(3))
    ))


def red_scarf():
    """Clue one: a long red knitted scarf, looped round once with both fringed ends hanging down."""
    return icon(G("s", "#e23b3b"), (
        f'<ellipse cx="80" cy="62" rx="44" ry="22" fill="none" stroke="{INK}" stroke-width="26"/>'
        f'<ellipse cx="80" cy="62" rx="44" ry="22" fill="none" stroke="#e23b3b" stroke-width="18"/>'
        + "".join(f'<path d="M{44 + k * 12} {48 + (k % 2) * 2} v8" stroke="#fff" stroke-width="3" opacity="0.6"/>' for k in range(7))
        + f'<path d="M58 76 L44 130 L66 132 L76 82 Z" fill="url(#s)" {S()}/><path d="M86 80 L100 134 L120 128 L102 76 Z" fill="url(#s)" {S()}/>'
        f'<path d="M48 116 L68 118 M96 116 L116 112" stroke="#fff" stroke-width="5" opacity="0.7"/>'
        + "".join(f'<path d="M{46 + k * 5} 131 l-1 9" stroke="#e23b3b" stroke-width="3" stroke-linecap="round"/>' for k in range(4))
        + "".join(f'<path d="M{102 + k * 5} {133 - k * 1.5} l1 9" stroke="#e23b3b" stroke-width="3" stroke-linecap="round"/>' for k in range(4))
    ))


def thief_mask():
    """Clue three: the black mask with eye holes, dropped in the Bakery Cellars."""
    return icon(G("m", "#3a3046"), (
        f'<path d="M18 74 C40 50 66 54 80 66 C94 54 120 50 142 74 C146 96 128 108 104 104 C92 102 86 96 80 90 C74 96 68 102 56 104 C32 108 14 96 18 74 Z" fill="url(#m)" {S()}/>'
        f'<ellipse cx="52" cy="80" rx="15" ry="10" fill="#f2e4c2" {S(INK, 3)}/><ellipse cx="108" cy="80" rx="15" ry="10" fill="#f2e4c2" {S(INK, 3)}/>'
        f'<path d="M18 74 C8 70 4 84 10 92 M142 74 C152 70 156 84 150 92" stroke="#3a3046" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="44" cy="62" rx="10" ry="4" fill="#fff" opacity="0.3"/>'
    ))


def gold_medal():
    """The race medal every racer gets."""
    return icon(G("r", "#3a8ad6") + G("g", "#ffd34d", "radial"), (
        f'<path d="M50 20 L72 70 L88 70 L66 20 Z" fill="url(#r)" {S()}/><path d="M110 20 L88 70 L72 70 L94 20 Z" fill="#e23b3b" {S()}/>'
        f'<circle cx="80" cy="100" r="36" fill="url(#g)" {S()}/>'
        f'<circle cx="80" cy="100" r="26" fill="none" stroke="#c98a12" stroke-width="3"/>'
        + star(80, 100, 16, 7, attrs='fill="#fff3b0" stroke="#c98a12" stroke-width="2.5"') + sparkle(118, 80, 9)
    ))


def friend_ribbon():
    """The ribbon from the friend you stopped to help in the Great Race: a rosette with a heart."""
    return icon(G("r", "#e0567a", "radial"), (
        f'<path d="M62 96 L44 146 L62 136 L72 150 L80 104 Z M98 96 L116 146 L98 136 L88 150 L80 104 Z" fill="#e0567a" {S()}/>'
        + "".join(f'<circle cx="{80 + 30 * math.cos(a):.1f}" cy="{74 + 30 * math.sin(a):.1f}" r="14" fill="#ff9ac8" {S(INK, 3)}/>' for a in [k * math.pi / 5 for k in range(10)])
        + f'<circle cx="80" cy="74" r="26" fill="url(#r)" {S()}/>'
        f'<path d="M80 88 C60 74 66 56 80 66 C94 56 100 74 80 88 Z" fill="#fff" {S(INK, 2.5)}/>'
    ))


def gift_box():
    """A Winter Market gift, wrapped with a big bow."""
    return icon(G("b", "#3fae52") + G("l", "#4fbf62"), (
        f'<rect x="30" y="70" width="100" height="70" rx="6" fill="url(#b)" {S()}/>'
        f'<rect x="24" y="54" width="112" height="24" rx="6" fill="url(#l)" {S()}/>'
        f'<rect x="72" y="54" width="16" height="86" fill="#e23b3b" {S(INK, 3)}/>'
        f'<path d="M80 54 C60 30 40 36 48 50 C52 58 68 56 80 54 Z M80 54 C100 30 120 36 112 50 C108 58 92 56 80 54 Z" fill="#e23b3b" {S()}/>'
        f'<circle cx="80" cy="54" r="8" fill="#ff6a6a" {S(INK, 3)}/>'
    ))


def snowflake_charm():
    """The Moon Wolf's thank-you: a glowing snowflake that lights the right path once."""
    arms = ""
    for k in range(6):
        a = k * math.pi / 3
        x, y = 80 + 50 * math.cos(a), 80 + 50 * math.sin(a)
        arms += f'<path d="M80 80 L{x:.1f} {y:.1f}" stroke="#7fc8f0" stroke-width="9" stroke-linecap="round"/><path d="M80 80 L{x:.1f} {y:.1f}" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
        for t in (0.55,):
            bx, by = 80 + 50 * t * math.cos(a), 80 + 50 * t * math.sin(a)
            for d in (-0.7, 0.7):
                arms += f'<path d="M{bx:.1f} {by:.1f} l{14 * math.cos(a + d):.1f} {14 * math.sin(a + d):.1f}" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    return icon("", '<circle cx="80" cy="80" r="64" fill="#cfeaff" opacity="0.45"/>' + arms + f'<circle cx="80" cy="80" r="10" fill="#fff" {S("#4a8ac0", 3)}/>')


def shadow_page():
    """What is left of the Ink Shadow after the rival ending: one small, smudged page, which the hero keeps."""
    return icon(G("p", "#efe6d0"), (
        f'<path d="M44 34 L112 30 L120 124 L50 130 Z" fill="url(#p)" {S()}/>'
        f'<path d="M60 100 C50 80 70 60 90 70 C110 66 116 92 100 104 C92 116 70 116 60 100 Z" fill="#3a2d66" opacity="0.8"/>'
        f'<circle cx="76" cy="86" r="5" fill="#fff8d0"/><circle cx="94" cy="86" r="5" fill="#fff8d0"/>'
        f'<ellipse cx="62" cy="50" rx="8" ry="4" fill="#3a2d66" opacity="0.5"/>'
    ))


def ball_cake():
    """The baker's cake for the Storybook Ball: three tiers, pink icing and a candle."""
    return icon(G("c", "#fff0d6") + G("i", "#ff9ac8"), (
        f'<rect x="28" y="96" width="104" height="40" rx="8" fill="url(#c)" {S()}/>'
        f'<rect x="42" y="66" width="76" height="34" rx="8" fill="url(#c)" {S()}/>'
        f'<rect x="56" y="40" width="48" height="30" rx="8" fill="url(#c)" {S()}/>'
        + "".join(f'<path d="M{x0} {y} C{x0 + 10} {y + 12} {x0 + 18} {y} {x0 + 26} {y + 10}" stroke="url(#i)" stroke-width="8" fill="none" stroke-linecap="round"/>' for x0, y in ((32, 100), (64, 100), (96, 100), (46, 70), (78, 70), (60, 44)))
        + f'<rect x="76" y="20" width="8" height="22" rx="3" fill="#7fc8f0" {S(INK, 2.5)}/><path d="M80 6 C88 14 86 20 80 20 C74 20 72 14 80 6 Z" fill="#ffb020" {S(INK, 2)}/>'
    ))


def dragon_eggshell():
    """Half of the baby dragon's eggshell, found at Dragon's Peak in the last story: speckled, with a zigzag edge."""
    return icon(G("e", "#bfe3c8", "radial"), (
        f'<path d="M28 84 L40 70 L52 86 L66 66 L80 84 L94 64 L108 84 L120 68 L132 84 C134 120 112 140 80 140 C48 140 26 120 28 84 Z" fill="url(#e)" {S()}/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#6fae8a" opacity="0.7"/>' for x, y, r in ((50, 106, 6), (90, 118, 5), (110, 98, 4), (70, 96, 3.5)))
        + f'<ellipse cx="54" cy="94" rx="8" ry="14" fill="#fff" opacity="0.45" transform="rotate(-20 54 94)"/>' + sparkle(128, 44, 10)
    ))


def yarn_ball():
    """Knitter Nan's ball of yarn, for her stripe-stripe-dot pattern."""
    return icon(G("y", "#e0567a", "radial"), (
        f'<circle cx="76" cy="84" r="46" fill="url(#y)" {S()}/>'
        + "".join(f'<path d="M{40 + k * 10} {54 + k * 2} C{60 + k * 6} {80} {60 + k * 6} {100} {44 + k * 12} {120}" stroke="#b8324a" stroke-width="3" fill="none" opacity="0.6"/>' for k in range(5))
        + f'<path d="M118 100 C138 110 140 134 120 140" stroke="#e0567a" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'<path d="M104 34 L140 22 M108 40 L144 34" stroke="#c9a46a" stroke-width="5" stroke-linecap="round"/>'
    ))


def castle_key():
    """The big gold key Ruby gives the hero to the Undercroft door."""
    return icon(G("k", "#ffd34d"), (
        f'<circle cx="52" cy="60" r="28" fill="url(#k)" {S()}/><circle cx="52" cy="60" r="11" fill="#f2e4c2" {S(INK, 3)}/>'
        f'<path d="M74 76 L130 120" stroke="{INK}" stroke-width="16" stroke-linecap="round"/><path d="M74 76 L130 120" stroke="#ffd34d" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M110 104 L100 118 M122 114 L112 128" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M110 104 L100 118 M122 114 L112 128" stroke="#ffd34d" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M44 44 L50 40" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="0.8"/>'
    ))


ITEMS = {
    "tapestry_thread": tapestry_thread, "mural_card": mural_card, "letter_sign": letter_sign, "berry_pie": berry_pie,
    "red_scarf": red_scarf, "thief_mask": thief_mask, "gold_medal": gold_medal, "friend_ribbon": friend_ribbon,
    "gift_box": gift_box, "snowflake_charm": snowflake_charm, "shadow_page": shadow_page, "ball_cake": ball_cake,
    "dragon_eggshell": dragon_eggshell, "yarn_ball": yarn_ball, "castle_key": castle_key,
}


# ================================================================ magic effects (transparent, centred, room to move)

def fx(w, h, body, defs=""):
    return doc(w, h, defs, body)


def ink_cloud():
    """One of the Shadow's ink clouds the friends' pictures clear: a puffy dark cloud with a few drips. The app
    drifts and shrinks it away."""
    puffs = [(84, 120, 46), (130, 104, 54), (172, 126, 42), (120, 142, 50), (60, 140, 32), (196, 146, 30)]
    return fx(240, 240, "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#c)"/>' for x, y, r in puffs)
              + "".join(f'<ellipse cx="{x}" cy="{y}" rx="5" ry="8" fill="#2a1f50"/>' for x, y in ((90, 190), (140, 200), (176, 182)))
              + '<ellipse cx="110" cy="96" rx="22" ry="10" fill="#fff" opacity="0.12"/>',
              '<radialGradient id="c" cx="0.4" cy="0.3" r="0.8"><stop offset="0" stop-color="#5a4a8a"/><stop offset="1" stop-color="#241a48"/></radialGradient>')


def ink_splash():
    """A splat of ink where a page went missing: a soft round puddle with rounded lobes and a few flung drops, so it
    reads as spilled ink, not a star. The app pops it in with a quick scale."""
    blobs = [(120, 120, 56)] + [(120 + 58 * math.cos(a), 120 + 54 * math.sin(a), rr)
                                for a, rr in ((0.2, 24), (1.1, 20), (2.0, 26), (2.9, 19), (3.8, 25), (4.7, 21), (5.5, 23))]
    drops = [(0.6, 104, 10), (2.4, 102, 8), (4.2, 100, 11), (5.9, 104, 7)]
    allc = blobs + [(120 + d * math.cos(a), 120 + d * math.sin(a), s_) for a, d, s_ in drops]
    edge = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_ + 4}" fill="#120a2a"/>' for x, y, r_ in allc)
    fill = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_}" fill="#2a1f50"/>' for x, y, r_ in allc)
    return fx(240, 240, edge + fill + '<ellipse cx="100" cy="100" rx="20" ry="10" fill="#6a5a9a" opacity="0.5" transform="rotate(-25 100 100)"/>'
              '<circle cx="146" cy="88" r="5" fill="#6a5a9a" opacity="0.5"/>')


def page_glow():
    """The warm glow around a page coming back to life; the app pulses it."""
    return fx(240, 240, '<circle cx="120" cy="120" r="110" fill="url(#g)"/>'
              + "".join(sparkle(120 + 84 * math.cos(a), 120 + 84 * math.sin(a), 10 + (k % 2) * 5) for k, a in enumerate([j * math.pi / 4 for j in range(8)])),
              '<radialGradient id="g"><stop offset="0" stop-color="#fff6c2" stop-opacity="0.95"/><stop offset="0.5" stop-color="#ffd77a" stop-opacity="0.5"/>'
              '<stop offset="1" stop-color="#ffd77a" stop-opacity="0"/></radialGradient>')


def friend_beam():
    """A beam of light from a friend's picture toward the Ink Shadow, in the finale. Wide and soft, pointing right;
    the app turns and stretches it."""
    return fx(480, 160, '<path d="M10 70 L470 20 L470 140 L10 90 Z" fill="url(#b)"/>'
              '<path d="M10 76 L470 56 L470 104 L10 84 Z" fill="url(#core)"/>'
              + "".join(sparkle(x, y, s) for x, y, s in ((140, 70, 9), (260, 52, 12), (360, 104, 10), (410, 74, 11))),
              '<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffe680" stop-opacity="0.9"/>'
              '<stop offset="0.8" stop-color="#ffd0f0" stop-opacity="0.35"/><stop offset="1" stop-color="#ffd0f0" stop-opacity="0"/></linearGradient>'
              '<linearGradient id="core" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fffbe6" stop-opacity="0.9"/><stop offset="0.85" stop-color="#fffbe6" stop-opacity="0.5"/><stop offset="1" stop-color="#fffbe6" stop-opacity="0"/></linearGradient>')


def sparkle_burst():
    """A burst of stars for a big success; the app spins it slowly and fades it."""
    body = '<circle cx="120" cy="120" r="40" fill="#fff6c2" opacity="0.7"/>'
    for k in range(10):
        a = k * math.pi / 5
        d = 70 if k % 2 else 92
        body += star(120 + d * math.cos(a), 120 + d * math.sin(a), 14 if k % 2 else 18, 6 if k % 2 else 8,
                     attrs=f'fill="{["#ffd34d", "#ff9ac8", "#7fd4ff"][k % 3]}" stroke="{INK}" stroke-width="2.5"')
    body += star(120, 120, 30, 13, attrs=f'fill="#fff3b0" stroke="#c98a12" stroke-width="3"')
    return fx(240, 240, body)


def scorch_marks():
    """The baby dragon's trail of little scorch marks in the snow, in the last story: each is a blackened, ragged
    splotch with orange embers still glowing and a curl of smoke, so it reads as 'something warm passed here'. The
    app lays several along the path and fades them in one by one."""
    body = ""
    for k, (x, y) in enumerate(((44, 176), (96, 150), (146, 166), (196, 140))):
        pts = []
        for j in range(12):
            a = j * math.pi / 6
            rr = (24 if j % 2 else 15)
            pts.append(f"{x + rr * math.cos(a):.0f} {y + rr * 0.55 * math.sin(a):.0f}")
        body += f'<path d="M{" L".join(pts)} Z" fill="#3a2a24" stroke="#1e1410" stroke-width="3" stroke-linejoin="round" opacity="0.85"/>'
        body += f'<ellipse cx="{x}" cy="{y}" rx="9" ry="4" fill="#ff8a2a"/><circle cx="{x - 10}" cy="{y + 3}" r="2.5" fill="#ffd34d"/><circle cx="{x + 9}" cy="{y - 2}" r="2.5" fill="#ffd34d"/>'
        body += f'<path d="M{x} {y - 8} C{x - 10} {y - 22} {x + 8} {y - 28} {x} {y - 44} C{x - 6} {y - 52} {x + 4} {y - 58} {x + 2} {y - 64}" stroke="#b8b0b0" stroke-width="5" fill="none" opacity="0.55" stroke-linecap="round"/>'
    return fx(240, 240, body)


def confetti():
    """Confetti for the Storybook Ball and the end of the race; the app lets it fall."""
    r = __import__("random").Random(7)
    body = ""
    for _ in range(46):
        x, y = r.uniform(16, 224), r.uniform(16, 224)
        c = r.choice(["#e23b3b", "#ffd34d", "#3a8ad6", "#3fae52", "#e0567a", "#8a5ad6"])
        a = r.uniform(0, 180)
        body += (f'<rect x="{x - 6:.0f}" y="{y - 3:.0f}" width="12" height="6" rx="2" fill="{c}" transform="rotate({a:.0f} {x:.0f} {y:.0f})"/>'
                 if r.random() < 0.7 else f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="{c}"/>')
    return fx(240, 240, body)


def heart_pop():
    """A small heart that floats up when a friendship ending is chosen."""
    from props import heart_d
    return fx(240, 240, f'<circle cx="120" cy="116" r="80" fill="#ffc2d6" opacity="0.35"/><path d="{heart_d(120, 120, 54)}" fill="url(#h)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
              '<ellipse cx="96" cy="96" rx="12" ry="7" fill="#fff" opacity="0.7" transform="rotate(-30 96 96)"/>' + sparkle(186, 60, 12) + sparkle(54, 176, 9),
              '<radialGradient id="h" cx="0.38" cy="0.3" r="0.85"><stop offset="0" stop-color="#ffb3cc"/><stop offset="0.55" stop-color="#f0567a"/><stop offset="1" stop-color="#c0304e"/></radialGradient>')


def snowfall():
    """A see-through layer of falling snow for winter scenes, tiled across the screen and slid down by the app. Its
    top and bottom edges match, so it loops without a seam."""
    r = __import__("random").Random(11)
    flakes = ""
    for _ in range(90):
        x, y, s = r.uniform(0, 960), r.uniform(0, 540), r.uniform(3, 9)
        for dy in (0, -540, 540):
            yy = y + dy
            if -10 < yy < 550:
                flakes += f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{s:.1f}" fill="#fff" opacity="{0.55 + s / 30:.2f}"/>'
    return fx(960, 540, flakes)


FX = {"ink_cloud": ink_cloud, "ink_splash": ink_splash, "page_glow": page_glow, "friend_beam": friend_beam,
      "sparkle_burst": sparkle_burst, "scorch_marks": scorch_marks, "confetti": confetti, "heart_pop": heart_pop,
      "snowfall": snowfall}


def sprites() -> dict:
    out = {}
    for gid, fn in GEAR.items():
        out[f"gear_{gid}"] = (gear.overlay(fn), None)
        out[f"item_{gid}"] = (gear.icon(fn), None)
    for k, fn in ITEMS.items():
        out[f"item_{k}"] = (fn(), None)
    for k, fn in FX.items():
        out[f"fx_{k}"] = (fn(), None)
    return out
