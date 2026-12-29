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


# ---------------------------------------------------------------- picture cards the stories hand the child

def _card(inner, bg="#9fd3f2", defs=""):
    """A picture card like the mural card: a cream rounded tile with a small scene inside, clipped to its window."""
    return icon(G("c", "#f2e4c2") + defs, (
        f'<rect x="28" y="28" width="104" height="104" rx="14" fill="url(#c)" {S()}/>'
        f'<clipPath id="win"><rect x="38" y="38" width="84" height="84" rx="8"/></clipPath>'
        f'<g clip-path="url(#win)"><rect x="38" y="38" width="84" height="84" fill="{bg}"/>{inner}</g>'
        f'<rect x="38" y="38" width="84" height="84" rx="8" fill="none" stroke="#8a6a4a" stroke-width="3"/>'
    ))


def tapestry_castle():
    """Ruby's Quest: the first remembered picture for the torn tapestry, the castle."""
    return _card(f'<path d="M38 112 Q80 102 122 112 V122 H38 Z" fill="#8fc462"/>'
                 f'<path d="M58 110 V74 h12 v8 h10 v-8 h10 v8 h10 v-8 h12 V110 Z" fill="#efe6d4" {S(INK, 3)}/>'
                 f'<path d="M54 76 L64 56 L74 76 Z M96 76 L106 56 L116 76 Z" fill="#3a62a8" {S(INK, 3)}/>'
                 f'<path d="M74 110 v-14 a6 6 0 0 1 12 0 v14 Z" fill="#4a3424"/>')


def tapestry_dragon():
    """The second remembered picture: the great red dragon, drawn like the dragon on the egg card (neck, horned head,
    bat wing, spiky tail), with a little puff of fire."""
    tail = (f'<path d="M64 108 C52 112 44 104 44 94" stroke="{INK}" stroke-width="11" fill="none" stroke-linecap="round"/>'
            f'<path d="M64 108 C52 112 44 104 44 94" stroke="#e23b3b" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<path d="M40 94 L44 84 L49 94 Z" fill="#ffd34d" {S(INK, 2)}/>')
    body = f'<ellipse cx="76" cy="104" rx="22" ry="13" fill="#e23b3b" {S(INK, 3)}/>'
    wing = (f'<path d="M70 98 L62 64 L74 74 L80 58 L88 74 L98 66 L90 98 Z" fill="#ff9a3a" {S(INK, 3)}/>'
            f'<path d="M70 96 L74 76 M80 96 L80 62 M88 96 L94 70" stroke="#c8621a" stroke-width="2"/>')
    neck = (f'<path d="M92 100 C100 94 100 84 96 78" stroke="{INK}" stroke-width="15" fill="none" stroke-linecap="round"/>'
            f'<path d="M92 100 C100 94 100 84 96 78" stroke="#e23b3b" stroke-width="9" fill="none" stroke-linecap="round"/>')
    head = (f'<ellipse cx="102" cy="72" rx="13" ry="10" fill="#e23b3b" {S(INK, 3)}/>'
            f'<path d="M94 64 l-2 -9 l7 5 Z M101 62 l1 -9 l5 7 Z" fill="#fff1c8" {S(INK, 2)}/>'
            f'<circle cx="104" cy="70" r="3" fill="{INK}"/><circle cx="105" cy="69" r="1" fill="#fff"/>')
    fire = '<path d="M114 74 C120 70 121 76 118 78 C122 79 120 84 115 81 Z" fill="#ffb020"/>'
    return _card(tail + body + wing + neck + head + fire, bg="#fde6b8")


def tapestry_crown():
    """The third remembered picture: the crown of Whisperwood."""
    return _card(f'<path d="M50 104 L54 66 L68 84 L80 58 L92 84 L106 66 L110 104 Z" fill="#ffd34d" {S(INK, 3.5)}/>'
                 f'<circle cx="80" cy="92" r="7" fill="#e0567a" {S(INK, 2.5)}/><circle cx="62" cy="96" r="4" fill="#3a8ad6"/><circle cx="98" cy="96" r="4" fill="#3fae52"/>', bg="#b8a0d8")


def tapestry_shadow():
    """What the mended tapestry shows at the end of Ruby's Quest: the Ink Shadow (the same ghost shape as the finale's
    cards) sinking away into a jagged crack in the floor, with motion lines."""
    floor = '<rect x="38" y="98" width="84" height="24" fill="#8a8090"/>'
    crack = '<path d="M58 98 L66 106 L60 112 L70 122 L92 122 L86 112 L96 106 L102 98 Z" fill="#17101f"/>'
    clip = '<clipPath id="above"><rect x="38" y="38" width="84" height="66"/></clipPath>'
    body = f'<g clip-path="url(#above)">{_shade(80, 88, 1.15)}</g>'
    lines = '<path d="M54 60 v14 M106 60 v14 M60 46 v10 M100 46 v10" stroke="#5a4a7a" stroke-width="3" stroke-linecap="round"/>'
    return _card(floor + crack + clip + body + lines, bg="#cfc4b0")


def _shade(x, y, s=1.0, eyes="sad"):
    """A small Ink Shadow for the finale's story cards."""
    e = (f'<circle cx="{x - 7 * s:.0f}" cy="{y - 4 * s:.0f}" r="{5 * s:.0f}" fill="#fff8d0"/><circle cx="{x + 7 * s:.0f}" cy="{y - 4 * s:.0f}" r="{5 * s:.0f}" fill="#fff8d0"/>'
         f'<circle cx="{x - 6 * s:.0f}" cy="{y - 2 * s:.0f}" r="{2.5 * s:.1f}" fill="#1e1640"/><circle cx="{x + 8 * s:.0f}" cy="{y - 2 * s:.0f}" r="{2.5 * s:.1f}" fill="#1e1640"/>')
    m = (f'<path d="M{x - 5 * s:.0f} {y + 9 * s:.0f} q{5 * s:.0f} {-5 * s:.0f} {10 * s:.0f} 0" stroke="#fff8d0" stroke-width="2.5" fill="none" stroke-linecap="round"/>' if eyes == "sad"
         else f'<path d="M{x - 6 * s:.0f} {y + 6 * s:.0f} q{6 * s:.0f} {6 * s:.0f} {12 * s:.0f} 0" stroke="#fff8d0" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    return (f'<path d="M{x - 18 * s:.0f} {y + 22 * s:.0f} C{x - 22 * s:.0f} {y - 6 * s:.0f} {x - 14 * s:.0f} {y - 24 * s:.0f} {x} {y - 24 * s:.0f} '
            f'C{x + 14 * s:.0f} {y - 24 * s:.0f} {x + 22 * s:.0f} {y - 6 * s:.0f} {x + 18 * s:.0f} {y + 22 * s:.0f} '
            f'L{x + 10 * s:.0f} {y + 16 * s:.0f} L{x} {y + 24 * s:.0f} L{x - 10 * s:.0f} {y + 16 * s:.0f} Z" fill="#3a2d66" {S("#120a2a", 3)}/>' + e + m)


def story_blank():
    """The finale's order puzzle, card 1: first it was a blank page."""
    return _card(f'<path d="M58 50 L100 48 L104 110 L60 112 Z" fill="#fffdf2" {S(INK, 3)}/><path d="M92 48 L100 48 L100 58 Z" fill="#e2d2aa"/>', bg="#d8d0e8")


def story_lonely():
    """Card 2: then it was lonely, all on its own."""
    return _card(_shade(80, 84, 1.2) + f'<path d="M68 84 c-5 9 -4 14 1 14 c5 0 6 -5 -1 -14 Z" fill="#cfeeff" {S(INK, 1.5)}/>', bg="#9a9ac4")


def story_eating():
    """Card 3: then it ate the Storybook's pages."""
    pages = "".join(f'<rect x="{x}" y="{y}" width="16" height="20" rx="2" fill="#fffdf2" {S(INK, 2)} transform="rotate({a} {x + 8} {y + 10})"/>' for x, y, a in ((44, 48, -20), (98, 46, 18), (42, 92, 14), (102, 90, -12)))
    bitten = (f'<path d="M72 100 L90 98 L92 116 C88 112 84 118 80 113 C76 118 72 112 70 116 Z" fill="#fffdf2" {S(INK, 2)} transform="rotate(-6 80 106)"/>')
    return _card(pages + _shade(80, 86, 1.1) + f'<ellipse cx="80" cy="96" rx="11" ry="7" fill="#120a2a"/>' + bitten, bg="#b8a8d8")


def _baby(x, y, s=1.0):
    """The baby dragon on the story cards: round green body, wing nub, tail, a little snout and a yellow horn."""
    def t(v):
        return f"{v * s:.0f}"
    return (f'<path d="M{x - 10 * s:.0f} {y + 22 * s:.0f} q{t(-14)} {t(2)} {t(-12)} {t(-10)}" stroke="#4fae4a" stroke-width="{5 * s:.1f}" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{x - 2 * s:.0f}" cy="{y + 18 * s:.0f}" rx="{t(14)}" ry="{t(12)}" fill="#6fcf6a" {S(INK, 2.5)}/>'
            f'<path d="M{x - 10 * s:.0f} {y + 12 * s:.0f} l{t(-10)} {t(-8)} l{t(4)} {t(12)} Z" fill="#a8e6a0" {S(INK, 2)}/>'
            f'<circle cx="{x}" cy="{y}" r="{t(11)}" fill="#6fcf6a" {S(INK, 2.5)}/>'
            f'<ellipse cx="{x + 9 * s:.0f}" cy="{y + 3 * s:.0f}" rx="{t(6)}" ry="{t(4.5)}" fill="#8fdc88" {S(INK, 2)}/><circle cx="{x + 11 * s:.0f}" cy="{y + 2 * s:.0f}" r="1.2" fill="{INK}"/>'
            f'<circle cx="{x + 2 * s:.0f}" cy="{y - 3 * s:.0f}" r="{2.5 * s:.1f}" fill="{INK}"/><path d="M{x - 8 * s:.0f} {y - 9 * s:.0f} l{t(3)} {t(-7)} l{t(4)} {t(6)} Z" fill="#ffd34d" {S(INK, 1.5)}/>')


def story_friend():
    """Card 4: then it met you, and it became a friend (a heart between the Shadow and the baby dragon)."""
    dragon = _baby(102, 82)
    heart = f'<path d="M80 66 C72 58 72 50 80 54 C88 50 88 58 80 66 Z" fill="#e0567a" {S(INK, 2)}/>'
    return _card(_shade(60, 92, 1.0, "happy") + dragon + heart, bg="#ffe9b6")



def _egg(x, y, s=1.0, crack=False):
    """The baby dragon's speckled green egg, for the Lost Baby Dragon's story cards."""
    body = (f'<path d="M{x} {y - 26 * s:.0f} C{x + 18 * s:.0f} {y - 26 * s:.0f} {x + 22 * s:.0f} {y + 2 * s:.0f} {x + 20 * s:.0f} {y + 10 * s:.0f} '
            f'C{x + 18 * s:.0f} {y + 24 * s:.0f} {x - 18 * s:.0f} {y + 24 * s:.0f} {x - 20 * s:.0f} {y + 10 * s:.0f} '
            f'C{x - 22 * s:.0f} {y + 2 * s:.0f} {x - 18 * s:.0f} {y - 26 * s:.0f} {x} {y - 26 * s:.0f} Z" fill="#bfe3c8" {S(INK, 3)}/>')
    dots = "".join(f'<circle cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{r * s:.1f}" fill="#6fae8a"/>' for dx, dy, r in ((-8, -6, 3.5), (8, 4, 3), (-2, 12, 2.5), (10, -14, 2)))
    shine = f'<ellipse cx="{x - 9 * s:.0f}" cy="{y - 12 * s:.0f}" rx="{3 * s:.0f}" ry="{6 * s:.0f}" fill="#fff" opacity="0.6"/>'
    cr = (f'<path d="M{x - 19 * s:.0f} {y - 2 * s:.0f} l{7 * s:.0f} {-7 * s:.0f} l{6 * s:.0f} {8 * s:.0f} l{7 * s:.0f} {-9 * s:.0f} l{6 * s:.0f} {8 * s:.0f} l{7 * s:.0f} {-7 * s:.0f} l{6 * s:.0f} {6 * s:.0f}" '
          f'stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/>') if crack else ""
    return body + dots + shine + cr


def story_egg_snow():
    """The Lost Baby Dragon's order puzzle, card 1: long ago, a small egg all alone in a wide field of snow."""
    flakes = "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#fff"/>' for x, y in ((48, 52), (70, 46), (104, 56), (114, 76), (52, 74), (92, 44), (62, 62)))
    drifts = (f'<path d="M38 96 Q60 86 80 94 Q102 84 122 94 V122 H38 Z" fill="#fbfdff" {S("#b8cce0", 2)}/>'
              f'<path d="M44 112 q8 -4 16 0 M96 114 q8 -4 16 0" stroke="#c8d8ea" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    return _card(drifts + _egg(80, 98, 0.62) + flakes, bg="#9fc0e0")


def story_egg_hatch():
    """Card 2: the great red dragon (head and horns like the tapestry dragon) curled right round the egg, which cracks."""
    glow = '<circle cx="84" cy="80" r="30" fill="#fff1b0" opacity="0.7"/>'
    back = f'<ellipse cx="84" cy="102" rx="34" ry="13" fill="#c42a30" {S(INK, 3)}/>'
    front = (f'<path d="M50 100 C52 120 116 120 118 100" stroke="{INK}" stroke-width="17" fill="none" stroke-linecap="round"/>'
             f'<path d="M50 100 C52 120 116 120 118 100" stroke="#e23b3b" stroke-width="11" fill="none" stroke-linecap="round"/>'
             f'<path d="M66 116 l3 -7 l3 7 M86 118 l3 -7 l3 7 M104 114 l3 -7 l3 6" fill="#ffd34d" {S(INK, 1.5)}/>')
    head = (f'<path d="M50 100 C44 90 44 80 50 74" stroke="{INK}" stroke-width="15" fill="none" stroke-linecap="round"/>'
            f'<path d="M50 100 C44 90 44 80 50 74" stroke="#e23b3b" stroke-width="9" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="56" cy="68" rx="15" ry="11" fill="#e23b3b" {S(INK, 3)}/>'
            f'<path d="M48 60 l-2 -10 l7 6 Z M56 58 l1 -10 l5 8 Z" fill="#fff1c8" {S(INK, 2)}/>'
            f'<circle cx="60" cy="66" r="3.2" fill="{INK}"/><circle cx="61" cy="65" r="1" fill="#fff"/>'
            f'<path d="M64 73 q3 2 6 0" stroke="{INK}" stroke-width="2" fill="none"/>')
    rays = f'<path d="M96 46 l4 -7 M112 56 l7 -4 M80 42 v-7" stroke="#ffb020" stroke-width="3" stroke-linecap="round"/>'
    wing = f'<path d="M100 104 L110 84 L114 92 L120 86 L118 106 Z" fill="#ff9a3a" {S(INK, 2.5)}/>'
    return _card(glow + back + _egg(86, 86, 0.78, crack=True) + front + wing + head + rays, bg="#fde6b8")


def _hero(x, y, h):
    """The hero (the knight as the hero screen draws it), smiling, [h] tall with its feet near ([x], [y])."""
    import re
    import heroes
    svg = heroes.sprites()["hero_knight"][0]
    for layer in ("shadow", "eye-closed", "mouth-calm", "mouth-talk", "gear"):
        svg = svg.replace(f'<g id="{layer}"', f'<g id="{layer}" display="none"', 1)
    svg = re.sub(r'id="([a-zA-Z-]+)"', r'id="h_\1"', svg)
    svg = re.sub(r'url\(#([a-zA-Z-]+)\)', r'url(#h_\1)', svg)
    return svg.replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="300" height="300">',
                       f'<svg x="{x - h / 2:.0f}" y="{y - h * 0.95:.0f}" width="{h}" height="{h}" viewBox="0 0 300 300">', 1)


def _egg_half(x, y, s=1.0):
    """Half of the old cracked eggshell, zigzag edge up."""
    def t(v):
        return f"{v * s:.0f}"
    return (f'<path d="M{x - 9 * s:.0f} {y} l{t(3)} {t(-8)} l{t(4)} {t(6)} l{t(4)} {t(-7)} l{t(4)} {t(7)} l{t(3)} {t(-5)} '
            f'C{x + 11 * s:.0f} {y + 10 * s:.0f} {x + 5 * s:.0f} {y + 9 * s:.0f} {x} {y + 9 * s:.0f} C{x - 6 * s:.0f} {y + 9 * s:.0f} {x - 10 * s:.0f} {y + 6 * s:.0f} {x - 9 * s:.0f} {y} Z" fill="#bfe3c8" {S(INK, 2)}/>'
            f'<circle cx="{x - 2 * s:.0f}" cy="{y + 4 * s:.0f}" r="{1.8 * s:.1f}" fill="#6fae8a"/>')


def story_dragon_home():
    """Card 3: the baby dragon home with the hero at camp: snug in its woven basket bed, the old eggshell beside it."""
    tent = (f'<path d="M100 98 L120 54 L140 98 Z" fill="#d8763a" {S(INK, 3)}/>'
            f'<path d="M120 98 L114 80 L126 80 Z" fill="#4a3424"/>')
    ground = '<path d="M38 100 Q80 92 122 100 V122 H38 Z" fill="#8fc462"/>'
    shell = _egg_half(104, 95, 1.1)
    handle = '<path d="M64 98 C64 72 106 72 106 98" stroke="#8a5a2a" stroke-width="4" fill="none"/>'
    basket = (f'<path d="M62 98 H112 C109 113 100 120 85 120 C70 120 61 113 60 98 Z" fill="#c98a4a" {S(INK, 3)}/>'
              + "".join(f'<path d="M{62 + k * 8} 102 C{64 + k * 8} 108 {64 + k * 8} 114 {62 + k * 8} 118" stroke="#8a5a2a" stroke-width="2" fill="none"/>' for k in range(6))
              + f'<path d="M58 98 C66 92 104 92 112 98 C112 103 106 104 102 101 C92 106 78 106 68 101 C64 104 58 103 58 98 Z" fill="#e0567a" {S(INK, 2)}/>')
    heart = f'<path d="M96 60 C88 52 88 44 96 48 C104 44 104 52 96 60 Z" fill="#e0567a" {S(INK, 2)}/>'
    return _card(ground + tent + handle + _baby(84, 76, 0.85) + basket + shell + _hero(54, 122, 46) + heart, bg="#ffe9b6")


def dragon_scale():
    """Wren's golden dragon scale, her remembered picture for the finale."""
    return icon(G("s", "#ffcf4a", "radial"), (
        f'<path d="M80 30 C118 44 126 86 104 118 C96 130 64 130 56 118 C34 86 42 44 80 30 Z" fill="url(#s)" {S()}/>'
        f'<path d="M80 44 V114 M62 70 C72 78 88 78 98 70 M60 94 C72 102 88 102 100 94" stroke="#c98a12" stroke-width="4" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="66" cy="60" rx="6" ry="12" fill="#fff" opacity="0.5" transform="rotate(20 66 60)"/>' + sparkle(118, 40, 10)))


def kit_shell():
    """Kit's little pink seashell, Kit's remembered picture for the finale."""
    return icon(G("s", "#ffb3c8"), (
        f'<path d="M30 112 C30 60 56 34 80 34 C104 34 130 60 130 112 Z" fill="url(#s)" {S()}/>'
        + "".join(f'<path d="M80 112 L{80 + 46 * math.cos(a):.0f} {112 - 70 * math.sin(a):.0f}" stroke="#d87a98" stroke-width="4"/>' for a in (0.35, 0.8, 1.2, 1.57, 1.94, 2.34, 2.79))
        + f'<rect x="64" y="108" width="32" height="14" rx="6" fill="#ffc8d8" {S()}/>'))


def please_page():
    """The Baron's 'Please' page from Windy Pass: blank but for one little word at the top, drawn as a squiggle so
    nothing has to be read."""
    return icon(G("p", "#fffdf2"), (
        f'<path d="M42 30 L114 26 L120 128 L46 132 Z" fill="url(#p)" {S()}/>'
        f'<path d="M56 48 c6 -10 10 6 16 -2 c6 -8 10 6 16 -2 c4 -6 8 2 12 -2" stroke="#3a2d66" stroke-width="4" fill="none" stroke-linecap="round"/>'
        f'<path d="M106 112 C98 104 98 96 106 100 C114 96 114 104 106 112 Z" fill="#3a2d66" opacity="0.7"/>'))


def plume_feather():
    """The pink feather clue from Rascal in Disguise (the thief had one, and so does Lady Plume)."""
    return icon(G("f", "#ffb3d0"), (
        f'<path d="M40 128 C50 84 82 40 128 28 C120 66 94 106 52 124 Z" fill="url(#f)" {S()}/>'
        f'<path d="M36 134 C60 100 92 62 124 32" stroke="#c0507a" stroke-width="4" fill="none" stroke-linecap="round"/>'
        + "".join(f'<path d="M{60 + k * 14} {104 - k * 16} l{10 + k} 6" stroke="#e0789a" stroke-width="3" stroke-linecap="round"/>' for k in range(4))))


def dragon_bed():
    """The baby dragon's little basket bed at camp, empty in the Lost Baby Dragon."""
    return icon(G("b", "#c98a4a"), (
        f'<path d="M22 84 H138 C136 116 120 130 80 130 C40 130 24 116 22 84 Z" fill="url(#b)" {S()}/>'
        + "".join(f'<path d="M{34 + k * 16} 90 C{38 + k * 16} 104 {38 + k * 16} 116 {34 + k * 16} 124" stroke="#a06a34" stroke-width="3" fill="none"/>' for k in range(7))
        + f'<path d="M30 84 C40 66 120 66 130 84 C110 92 50 92 30 84 Z" fill="#e0567a" {S(INK, 3.5)}/>'
        f'<path d="M58 78 l6 0 M80 74 l6 0 M100 78 l6 0" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'))


ITEMS = {
    "tapestry_thread": tapestry_thread, "mural_card": mural_card, "letter_sign": letter_sign, "berry_pie": berry_pie,
    "red_scarf": red_scarf, "thief_mask": thief_mask, "gold_medal": gold_medal, "friend_ribbon": friend_ribbon,
    "gift_box": gift_box, "snowflake_charm": snowflake_charm, "shadow_page": shadow_page, "ball_cake": ball_cake,
    "dragon_eggshell": dragon_eggshell, "yarn_ball": yarn_ball, "castle_key": castle_key,
    "tapestry_castle": tapestry_castle, "tapestry_dragon": tapestry_dragon, "tapestry_crown": tapestry_crown,
    "tapestry_shadow": tapestry_shadow, "story_blank": story_blank, "story_lonely": story_lonely,
    "story_eating": story_eating, "story_friend": story_friend, "dragon_scale": dragon_scale, "kit_shell": kit_shell,
    "please_page": please_page, "plume_feather": plume_feather, "dragon_bed": dragon_bed,
    "story_egg_snow": story_egg_snow, "story_egg_hatch": story_egg_hatch, "story_dragon_home": story_dragon_home,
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


def crack():
    """The crack under Castle Whisperwood, for the finale: a dark jagged split with a faint purple glow, laid on the
    map at the castle or on a floor; the app fades it in."""
    pts = "M20 100 L80 88 L110 104 L160 84 L200 102 L250 86 L290 106 L340 90 L380 104 L430 92 L460 100"
    return fx(480, 200, f'<path d="{pts}" stroke="#8a5ad6" stroke-width="40" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.25"/>'
              f'<path d="{pts} L430 108 L380 116 L340 104 L290 120 L250 100 L200 118 L160 98 L110 120 L80 100 L20 104 Z" fill="#17101f" stroke="#120a2a" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M110 104 L100 130 M290 106 L302 136 M200 102 L196 74" stroke="#17101f" stroke-width="6" stroke-linecap="round"/>')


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
                flakes += (f'<circle cx="{x:.0f}" cy="{yy + s * 0.25:.0f}" r="{s * 1.08:.1f}" fill="#8aa4c0" opacity="0.35"/>'
                          f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{s:.1f}" fill="#fff" opacity="{0.7 + s / 40:.2f}"/>')  # a soft blue under-edge so flakes show on snow
    return fx(960, 540, flakes)


FX = {"ink_cloud": ink_cloud, "ink_splash": ink_splash, "page_glow": page_glow, "friend_beam": friend_beam,
      "sparkle_burst": sparkle_burst, "crack": crack, "scorch_marks": scorch_marks, "confetti": confetti, "heart_pop": heart_pop,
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
