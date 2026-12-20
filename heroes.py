"""Story theme: anime superheroes (Autumn and Molly, with their sidekicks) dash across a winter city to the villain's lair.

Same names as pirates.py and space.py (see story.py for the engine). Characters are drawn as SVG in a
120 x 160 box, standing at y = 150. Autumn and Molly are drawn from a family photo (Autumn's cream knit beanie
with colored pom-poms, Molly's green one), wearing Vietnamese áo dài: Autumn's golden with autumn leaves,
Molly's icy blue with snowflakes.
"""
from story_art import PROPS, SHADOW, angry_eyes, beanie, person_art

ID = "heroes"
TITLE = "Heroes"
EMOJI = "⚡"
GAME = "quest"                  # "New quest", "3 quests won"
GAME_LONG = "superhero quest"   # in the email to the parent
START = "⚡ Power up"
HOME_CTA = "Power up! ⚡"
VERB = "Dash"                   # "Dash left toward the Lantern Bridge"
ROUTE_EMOJI = "⚡"
COIN = "💎"                     # wins toward the treat
GOAL = "the Hero Crystal"


def _sparkle(x, y, r, fill):
    """A four-pointed twinkle."""
    return (f'<path d="M{x} {y - r} Q{x + r * .2} {y - r * .2} {x + r} {y} Q{x + r * .2} {y + r * .2} {x} {y + r} '
            f'Q{x - r * .2} {y + r * .2} {x - r} {y} Q{x - r * .2} {y - r * .2} {x} {y - r} Z" fill="{fill}"/>')


# ---------- THE HEROES ----------
_HAIR = "#1f1418"

_COCOA = (SHADOW +
          # a hot cocoa cup like the ones in the photo, with a little red cape
          '<path d="M38 96 Q22 126 26 148 L94 148 Q98 126 82 96 Z" fill="#ef4444"/>'
          '<path d="M46 140 L50 150 M74 140 L70 150" stroke="#7c2d12" stroke-width="6" stroke-linecap="round"/>'
          '<path d="M36 62 L84 62 L78 142 Q60 148 42 142 Z" fill="#fafafa" stroke="#d6d3d1" stroke-width="2"/>'
          '<path d="M39 92 L81 92 L79 116 L41 116 Z" fill="#a16207"/>'
          '<path d="M52 100 q4 -4 8 0 q4 4 8 0" stroke="#fde68a" stroke-width="2" fill="none"/>'
          '<rect x="32" y="52" width="56" height="12" rx="4" fill="#fff" stroke="#d6d3d1" stroke-width="2"/>'
          '<rect x="42" y="46" width="36" height="8" rx="3" fill="#fff" stroke="#d6d3d1" stroke-width="2"/>'
          '<path d="M50 40 q-4 -8 2 -14 M60 38 q-4 -8 2 -16 M70 40 q-4 -8 2 -14" stroke="#e7e5e4" stroke-width="3" '
          'fill="none" stroke-linecap="round"/>'
          '<path d="M38 104 Q24 110 26 124" stroke="#fafafa" stroke-width="6" stroke-linecap="round" fill="none"/>'
          '<path d="M82 104 Q96 98 98 86" stroke="#fafafa" stroke-width="6" stroke-linecap="round" fill="none"/>'
          '<ellipse cx="50" cy="78" rx="4.5" ry="6" fill="#1b1b2b"/><ellipse cx="70" cy="78" rx="4.5" ry="6" fill="#1b1b2b"/>'
          '<circle cx="51.5" cy="75.5" r="1.8" fill="#fff"/><circle cx="71.5" cy="75.5" r="1.8" fill="#fff"/>'
          '<ellipse cx="44" cy="86" rx="4" ry="2.4" fill="#fda4af"/><ellipse cx="76" cy="86" rx="4" ry="2.4" fill="#fda4af"/>'
          '<path d="M55 85 Q60 90 65 85" stroke="#7c2d12" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
          + _sparkle(100, 80, 6, "#fde68a"))

_KUMO = (SHADOW +
         # a fluffy cloud kitten the heroes ride on
         '<g fill="#f8fafc"><circle cx="34" cy="112" r="20"/><circle cx="58" cy="100" r="28"/><circle cx="86" cy="110" r="22"/>'
         '<ellipse cx="60" cy="128" rx="44" ry="16"/></g>'
         '<g fill="#e2e8f0"><ellipse cx="60" cy="138" rx="36" ry="8"/></g>'
         '<path d="M40 82 L44 58 L58 74 Z M76 82 L74 58 L62 74 Z" fill="#f8fafc"/>'
         '<path d="M44 76 L46 64 L53 73 Z M72 76 L71 64 L65 73 Z" fill="#fbcfe8"/>'
         '<ellipse cx="50" cy="100" rx="5" ry="6.5" fill="#1e293b"/><ellipse cx="70" cy="100" rx="5" ry="6.5" fill="#1e293b"/>'
         '<circle cx="51.5" cy="97.5" r="2" fill="#fff"/><circle cx="71.5" cy="97.5" r="2" fill="#fff"/>'
         '<path d="M56 108 Q60 111 64 108" stroke="#475569" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M60 106 l-2 -2 h4 Z" fill="#f472b6"/>'
         '<ellipse cx="42" cy="108" rx="4" ry="2.4" fill="#fbcfe8"/><ellipse cx="78" cy="108" rx="4" ry="2.4" fill="#fbcfe8"/>'
         '<path d="M30 106 h-10 M30 110 l-9 3 M90 106 h10 M90 110 l9 3" stroke="#94a3b8" stroke-width="1.5"/>'
         '<path d="M102 118 Q116 110 110 96 Q106 104 98 106" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>'
         + _sparkle(24, 84, 5, "#bae6fd") + _sparkle(98, 80, 4, "#fde68a"))

_HOOT = (SHADOW +
         # a wise old owl in a hero headband
         '<path d="M50 142 l-4 8 M50 142 l0 8 M50 142 l4 8 M70 142 l-4 8 M70 142 l0 8 M70 142 l4 8" stroke="#f59e0b" '
         'stroke-width="3" stroke-linecap="round"/>'
         '<ellipse cx="60" cy="102" rx="38" ry="44" fill="#8b5e3c"/>'
         '<ellipse cx="60" cy="116" rx="24" ry="28" fill="#e7cfa9"/>'
         '<g stroke="#b08a5f" stroke-width="2" fill="none"><path d="M48 108 q4 4 8 0 q4 4 8 0 q4 4 8 0"/>'
         '<path d="M48 120 q4 4 8 0 q4 4 8 0 q4 4 8 0"/><path d="M50 132 q4 4 8 0 q4 4 8 0 q2 2 4 0"/></g>'
         '<path d="M24 92 Q14 118 30 138 Q34 116 34 96 Z M96 92 Q106 118 90 138 Q86 116 86 96 Z" fill="#6b4226"/>'
         '<path d="M30 64 L26 44 L44 58 Z M90 64 L94 44 L76 58 Z" fill="#6b4226"/>'
         '<circle cx="46" cy="76" r="14" fill="#fff7ed"/><circle cx="74" cy="76" r="14" fill="#fff7ed"/>'
         '<circle cx="46" cy="76" r="7" fill="#1b1b2b"/><circle cx="74" cy="76" r="7" fill="#1b1b2b"/>'
         '<circle cx="48" cy="73" r="2.4" fill="#fff"/><circle cx="76" cy="73" r="2.4" fill="#fff"/>'
         '<circle cx="46" cy="76" r="15" fill="none" stroke="#334155" stroke-width="2.5"/>'
         '<circle cx="74" cy="76" r="15" fill="none" stroke="#334155" stroke-width="2.5"/>'
         '<path d="M61 76 h-2" stroke="#334155" stroke-width="2.5"/>'
         '<path d="M56 86 L64 86 L60 96 Z" fill="#f59e0b"/>'
         '<path d="M26 58 Q60 46 94 58 L94 64 Q60 52 26 64 Z" fill="#dc2626"/>'
         '<path d="M94 60 L108 54 L104 66 Z" fill="#dc2626"/>'
         '<circle cx="60" cy="55" r="4" fill="#fde047"/>')

def anime_girl(uid, hair, shine, eyes, silk, trim, pants, shoes, motif, hat, brim, poms, prop):
    """An anime-style girl in a Vietnamese áo dài and a pom-pom beanie, in the 120 x 160 box.
    uid keeps her gradient ids apart from the other girl's on the same page."""
    skin, blush, line = "#fbe0cc", "#f9a8b8", "#3a2230"
    iris = f"eye-{uid}"
    out = [f'<defs><linearGradient id="{iris}" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="#1b1020"/><stop offset=".45" stop-color="{eyes}"/>'
           f'<stop offset="1" stop-color="#f5d0a9"/></linearGradient></defs>',
           '<ellipse cx="60" cy="152" rx="26" ry="4.5" fill="rgba(0,0,0,.2)"/>',
           # long hair behind, ending in pointed locks that flow out to the sides
           f'<path d="M34 44 Q30 18 60 16 Q90 18 86 44 Q94 80 92 112 L96 128 L86 120 L84 134 L76 122 L70 132 L64 120 '
           f'L56 132 L50 120 L44 132 L36 120 L34 134 L28 122 L24 128 Q28 104 28 80 Q28 60 34 44 Z" fill="{hair}"/>',
           f'<path d="M40 70 Q36 100 42 124 M80 70 Q84 100 78 124" stroke="{shine}" stroke-width="1.6" fill="none" opacity=".5"/>']
    # the áo dài: back panel, wide silk pants, tunic with a slim waist and long front panel
    pattern = ""
    if motif == "leaves":
        pattern = "".join(f'<g transform="translate({x} {y}) rotate({r})"><path d="M0 -3.6 Q3 0 0 3.6 Q-3 0 0 -3.6 Z" '
                          f'fill="{c}"/></g>' for x, y, r, c in
                          ((54, 102, 30, "#c2410c"), (66, 108, -30, "#b91c1c"), (56, 124, 60, "#c2410c"),
                           (64, 132, -20, "#b91c1c"), (60, 116, 10, "#ea580c"), (58, 140, 40, "#c2410c")))
    elif motif == "snowflakes":
        pattern = "".join(f'<g stroke="#fff" stroke-width="1.1" stroke-linecap="round" opacity=".95">'
                          f'<path d="M{x - 3} {y} h6 M{x - 1.5} {y - 2.6} l3 5.2 M{x + 1.5} {y - 2.6} l-3 5.2"/></g>'
                          for x, y in ((54, 102), (66, 108), (56, 124), (64, 132), (60, 116), (58, 140)))
    out += [f'<path d="M50 112 Q42 132 38 146 Q60 150 82 146 Q78 132 70 112 Z" fill="{silk}" opacity=".8"/>',
            f'<path d="M51 116 L44 147 L58 147 L60 130 L62 147 L76 147 L69 116 Z" fill="{pants}"/>',
            f'<path d="M48 148 Q52 144 57 148 Z M63 148 Q68 144 72 148 Z" fill="{shoes}"/>'
            f'<ellipse cx="52" cy="148.5" rx="6" ry="2.2" fill="{shoes}"/><ellipse cx="68" cy="148.5" rx="6" ry="2.2" fill="{shoes}"/>',
            # left arm hangs down in a long fitted sleeve
            f'<path d="M48 94 Q40 108 42 124" stroke="{silk}" stroke-width="7" stroke-linecap="round" fill="none"/>'
            f'<circle cx="42" cy="126" r="3.4" fill="{skin}"/>',
            f'<path d="M48 92 Q60 88 72 92 L70 106 Q66 112 67 116 L70 143 Q60 146 50 143 L53 116 Q54 112 50 106 Z" fill="{silk}"/>',
            f'<path d="M53 116 L50 143 M67 116 L70 143" stroke="{trim}" stroke-opacity=".35" stroke-width="1"/>',
            f'<path d="M60 92 Q66 93 71 98" stroke="{trim}" stroke-width="1.4" fill="none"/>'
            f'<circle cx="65" cy="94" r="1" fill="{trim}"/><circle cx="69" cy="96.5" r="1" fill="{trim}"/>',
            pattern,
            # right arm raised, using her power
            f'<path d="M71 94 Q82 98 88 104" stroke="{silk}" stroke-width="7" stroke-linecap="round" fill="none"/>',
            PROPS[prop], f'<circle cx="90" cy="105" r="3.6" fill="{skin}"/>',
            # neck and mandarin collar
            f'<rect x="56" y="80" width="8" height="10" fill="{skin}"/><path d="M56 86 Q60 89 64 86" stroke="#e8b9a0" stroke-width="1.2" fill="none"/>',
            f'<rect x="54" y="86" width="12" height="7" rx="2" fill="{silk}" stroke="{trim}" stroke-width="1.3"/>',
            # face: narrow, with a pointed chin
            f'<path d="M38 48 Q38 72 50 80 Q56 85 60 86 Q64 85 70 80 Q82 72 82 48 Q82 30 60 30 Q38 30 38 48 Z" fill="{skin}"/>',
            f'<path d="M38 52 Q34 54 36 60 Q38 62 40 60 Z M82 52 Q86 54 84 60 Q82 62 80 60 Z" fill="{skin}"/>']
    # big glossy anime eyes: a crescent lash line, thick and flicked at the outer corner, thin at the inner one
    for cx, flip in ((48, -1), (72, 1)):
        cy, ix, ox = 62, cx - 6.8 * flip, cx + 7.6 * flip
        out.append(f'<ellipse cx="{cx}" cy="{cy + .5}" rx="6.9" ry="8.8" fill="#fff"/>'
                   f'<ellipse cx="{cx + .4 * flip}" cy="{cy + 1.2}" rx="6.3" ry="8.4" fill="url(#{iris})"/>'
                   f'<ellipse cx="{cx + .4 * flip}" cy="{cy + 2}" rx="2.9" ry="4" fill="#1b1020"/>'
                   f'<ellipse cx="{cx - 2.2 * flip}" cy="{cy - 2.4}" rx="2.6" ry="3.4" fill="#fff"/>'
                   f'<circle cx="{cx + 2.6 * flip}" cy="{cy + 5.4}" r="1.4" fill="#fff"/>'
                   f'<circle cx="{cx - 3 * flip}" cy="{cy + 4.6}" r=".8" fill="#fff" opacity=".8"/>'
                   f'<path d="M{ix} {cy - 4.5} Q{cx} {cy - 12.5} {ox} {cy - 4.5} L{ox + 3.6 * flip} {cy - 7} '
                   f'L{ox + .8 * flip} {cy - 1.2} Q{cx} {cy - 10} {ix} {cy - 3.4} Z" fill="{line}"/>'
                   f'<path d="M{cx - 3.6} {cy + 9.6} Q{cx} {cy + 10.6} {cx + 3.6} {cy + 9.6}" stroke="{line}" stroke-width=".9" '
                   f'fill="none" opacity=".5"/>')
    out += [f'<ellipse cx="43" cy="74" rx="5" ry="2.6" fill="{blush}" opacity=".55"/>'
            f'<ellipse cx="77" cy="74" rx="5" ry="2.6" fill="{blush}" opacity=".55"/>'
            '<path d="M40 74 l2 -2.4 M43 74 l2 -2.4 M46 74 l2 -2.4 M74 74 l2 -2.4 M77 74 l2 -2.4 M80 74 l2 -2.4" '
            'stroke="#f472b6" stroke-width=".9" stroke-linecap="round" opacity=".7"/>',
            '<path d="M60 72 l-.8 2" stroke="#d99a86" stroke-width="1.1" stroke-linecap="round"/>',
            '<path d="M56.5 77.5 Q60 82 63.5 77.5 Z" fill="#b4234a"/><path d="M58 79.6 Q60 81.4 62 79.6 Q60 79 58 79.6 Z" fill="#fb7185"/>',
            # bangs in pointed strands, side locks framing the face, and a shine across the top
            f'<path d="M36 52 Q34 30 60 28 Q86 30 84 52 L82 46 L80 56 L76 42 L72 54 L68 40 L64 52 L60 38 L56 52 L52 40 '
            f'L48 54 L44 42 L40 56 L38 46 Z" fill="{hair}"/>',
            f'<path d="M37 46 Q32 70 36 96 Q37 104 41 108 Q38 90 40 72 Q41 58 40 50 Z" fill="{hair}"/>'
            f'<path d="M83 46 Q88 70 84 96 Q83 104 79 108 Q82 90 80 72 Q79 58 80 50 Z" fill="{hair}"/>',
            f'<path d="M44 40 Q52 35 60 36 M62 36 Q70 35 76 40" stroke="{shine}" stroke-width="2" fill="none" '
            'stroke-linecap="round" opacity=".7"/>',
            # the pom-pom beanie, sized to the anime head
            f'<g transform="translate(15.6 3) scale(.74)">{beanie(hat, poms, brim)}</g>']
    return "".join(out)


# id: (full name, short name, job, power, look)
CREW = {
    "autumn": ("Autumn, the Leaf Storm", "Autumn", "Wind hero",
               "Whips up a whirlwind of golden autumn leaves that lifts the whole team into the sky.",
               anime_girl("autumn", hair=_HAIR, shine="#6b5a7a", eyes="#7a4a2a", silk="#f5b83d", trim="#9a3412",
                          pants="#fffaf0", shoes="#b45309", motif="leaves", hat="#e9e0cf", brim=None,
                          poms=("#2a9d8f", "#d97706", "#b45309", "#1e3a5f", "#c2410c"), prop="leaf_storm")),
    "molly": ("Molly, the Twinkle Frost", "Molly", "Frost hero",
              "Throws sparkly snowflake stars that freeze any trouble right where it is.",
              anime_girl("molly", hair=_HAIR, shine="#5a6a8a", eyes="#6b4a3a", silk="#7dd3fc", trim="#0369a1",
                         pants="#f8fafc", shoes="#0284c7", motif="snowflakes", hat="#2f9e4f", brim="#278a44",
                         poms=("#f472b6", "#facc15", "#60a5fa", "#fb923c", "#a78bfa"), prop="twinkle_frost")),
    "cocoa": ("Cocoa", "Cocoa", "Sidekick, a hot cocoa cup", "One warm sip and no hero ever gives up.", _COCOA),
    "kumo": ("Kumo", "Kumo", "Cloud kitten", "Puffs up into a fluffy cloud the heroes can fly on.", _KUMO),
    "hoot": ("Sensei Hoot", "Hoot", "Hero teacher, wise owl", "Knows every secret shortcut in the city.", _HOOT),
}
DEFAULT_CAPTAIN = "autumn"


def crew_art(crew_id: str) -> str:
    """The SVG pieces of one hero, in the 120 x 160 box."""
    return person_art(CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[4])


# ---------- THE VILLAINS ----------
# (name, what they do, art)
VILLAINS = [
    ("Professor Gloom", "A storm cloud in a lab coat who rains on every party.", SHADOW +
     '<path d="M36 148 L42 100 L78 100 L84 148 Z" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="2"/>'
     '<path d="M60 100 L54 148 M60 100 L66 148" stroke="#cbd5e1" stroke-width="2"/>'
     '<rect x="44" y="112" width="10" height="6" rx="1" fill="#38bdf8"/>'
     '<g fill="#475569"><circle cx="34" cy="70" r="20"/><circle cx="58" cy="56" r="26"/><circle cx="84" cy="68" r="20"/>'
     '<ellipse cx="60" cy="84" rx="40" ry="18"/></g>'
     '<g fill="#64748b"><circle cx="50" cy="48" r="10"/><circle cx="76" cy="58" r="8"/></g>'
     + angry_eyes(74, 48, 72, "#fde047") +
     '<path d="M50 88 Q60 82 70 88" stroke="#1e293b" stroke-width="3" fill="none"/>'
     '<circle cx="48" cy="74" r="9" fill="none" stroke="#e2e8f0" stroke-width="2.5"/>'
     '<circle cx="72" cy="74" r="9" fill="none" stroke="#e2e8f0" stroke-width="2.5"/>'
     '<path d="M30 100 l-4 10 M40 104 l-4 10 M80 104 l-4 10 M90 100 l-4 10" stroke="#60a5fa" stroke-width="3" '
     'stroke-linecap="round"/>'
     '<path d="M96 36 L86 56 L96 56 L88 76" stroke="#fde047" stroke-width="4" fill="none" stroke-linejoin="round"/>'),
    ("Baron Blackout", "Sneaks through the city at night and steals all the lights.", SHADOW +
     '<path d="M24 148 Q26 92 60 84 Q94 92 96 148 Z" fill="#1e1b4b"/>'
     '<path d="M24 148 Q30 110 44 98 L60 140 L76 98 Q90 110 96 148 Z" fill="#7c3aed" opacity=".6"/>'
     '<circle cx="60" cy="66" r="22" fill="#e0e7ff"/>'
     '<path d="M36 62 Q60 52 84 62 L82 72 Q60 64 38 72 Z" fill="#111827"/>'
     '<ellipse cx="50" cy="66" rx="4.5" ry="3.5" fill="#facc15"/><ellipse cx="70" cy="66" rx="4.5" ry="3.5" fill="#facc15"/>'
     '<path d="M52 80 Q60 76 68 80" stroke="#312e81" stroke-width="3" fill="none"/>'
     '<path d="M58 80 l2 6 l2 -6" fill="#fff"/>'
     '<rect x="40" y="38" width="40" height="8" rx="2" fill="#111827"/><rect x="46" y="12" width="28" height="28" rx="3" fill="#111827"/>'
     '<rect x="46" y="32" width="28" height="5" fill="#7c3aed"/>'
     '<path d="M96 100 L106 92 M100 110 L112 108" stroke="#111827" stroke-width="5" stroke-linecap="round"/>'
     '<path d="M104 80 Q112 70 104 62 Q118 68 112 84 Z" fill="#111827"/>'
     '<circle cx="100" cy="96" r="10" fill="#0f172a" stroke="#475569" stroke-width="2"/>'
     '<path d="M94 96 h12" stroke="#facc15" stroke-width="1.5" opacity=".6"/>'),
    ("Mecha Moth", "A giant robot moth that eats every light in sight.", SHADOW +
     '<g opacity=".95"><ellipse cx="28" cy="80" rx="26" ry="34" fill="#a78bfa"/><ellipse cx="92" cy="80" rx="26" ry="34" fill="#a78bfa"/>'
     '<ellipse cx="32" cy="124" rx="18" ry="20" fill="#8b5cf6"/><ellipse cx="88" cy="124" rx="18" ry="20" fill="#8b5cf6"/></g>'
     '<g fill="#fde047"><circle cx="26" cy="74" r="9"/><circle cx="94" cy="74" r="9"/></g>'
     '<g fill="#1e1b4b"><circle cx="26" cy="74" r="4"/><circle cx="94" cy="74" r="4"/>'
     '<circle cx="32" cy="124" r="5"/><circle cx="88" cy="124" r="5"/></g>'
     '<rect x="48" y="60" width="24" height="84" rx="12" fill="#64748b"/>'
     '<g stroke="#334155" stroke-width="2"><path d="M48 92 H72 M48 106 H72 M48 120 H72"/></g>'
     '<circle cx="60" cy="52" r="20" fill="#94a3b8"/>'
     '<rect x="44" y="44" width="32" height="12" rx="6" fill="#dc2626"/>'
     '<path d="M48 50 h24" stroke="#fca5a5" stroke-width="2"/>'
     '<path d="M52 32 Q44 14 34 12 M68 32 Q76 14 86 12" stroke="#64748b" stroke-width="3" fill="none"/>'
     '<circle cx="34" cy="12" r="4" fill="#22d3ee"/><circle cx="86" cy="12" r="4" fill="#22d3ee"/>'
     '<path d="M52 66 l4 4 l4 -4 l4 4 l4 -4" stroke="#1e293b" stroke-width="2.5" fill="none"/>'),
    ("Queen Thornia", "Grows tangly thorn vines over every road in the city.", SHADOW +
     '<path d="M28 148 Q34 98 60 90 Q86 98 92 148 Z" fill="#166534"/>'
     '<g stroke="#4ade80" stroke-width="3" fill="none" stroke-linecap="round">'
     '<path d="M30 140 Q20 120 30 104 Q40 94 32 84"/><path d="M90 140 Q100 120 90 104 Q80 94 88 84"/></g>'
     '<g fill="#86efac"><path d="M24 116 q-8 -4 -4 -10 q6 2 4 10 Z"/><path d="M96 116 q8 -4 4 -10 q-6 2 -4 10 Z"/></g>'
     '<g fill="#f472b6"><circle cx="44" cy="124" r="5"/><circle cx="76" cy="116" r="5"/><circle cx="60" cy="136" r="4"/></g>'
     '<circle cx="60" cy="66" r="22" fill="#d9f99d"/>'
     + angry_eyes(66, 51, 69, "#a855f7") +
     '<path d="M52 78 Q60 74 68 78" stroke="#14532d" stroke-width="3" fill="none"/>'
     '<path d="M36 50 L40 26 L48 42 L54 20 L60 40 L66 20 L72 42 L80 26 L84 50 Q60 42 36 50 Z" fill="#15803d"/>'
     '<g fill="#bbf7d0"><path d="M40 26 l-3 -4 l5 1 Z"/><path d="M54 20 l-2 -5 l4 2 Z"/><path d="M66 20 l2 -5 l-4 2 Z"/>'
     '<path d="M80 26 l3 -4 l-5 1 Z"/></g>'
     '<path d="M36 50 Q30 70 34 88 M84 50 Q90 70 86 88" stroke="#15803d" stroke-width="6" fill="none" stroke-linecap="round"/>'),
    ("Gobble Goblin", "A greedy goblin who gobbles up all the hot cocoa in town.", SHADOW +
     '<ellipse cx="44" cy="146" rx="12" ry="6" fill="#3f6212"/><ellipse cx="76" cy="146" rx="12" ry="6" fill="#3f6212"/>'
     '<ellipse cx="60" cy="110" rx="40" ry="38" fill="#84cc16"/>'
     '<ellipse cx="60" cy="122" rx="24" ry="20" fill="#bef264"/>'
     '<path d="M22 70 L4 54 L28 62 Z M98 70 L116 54 L92 62 Z" fill="#84cc16"/>'
     + angry_eyes(90, 46, 74, "#fb923c") +
     '<path d="M38 108 Q60 132 82 108 Z" fill="#3f1d0b"/>'
     '<path d="M44 109 l4 7 l4 -7 M68 109 l4 7 l4 -7" fill="#fff"/>'
     '<path d="M16 114 Q4 104 10 94" stroke="#84cc16" stroke-width="9" stroke-linecap="round" fill="none"/>'
     '<path d="M4 76 L16 76 L14 94 L6 94 Z" fill="#fafafa" stroke="#d6d3d1" stroke-width="1.5"/>'
     '<rect x="2" y="72" width="16" height="5" rx="2" fill="#fff" stroke="#d6d3d1" stroke-width="1.5"/>'
     '<path d="M104 114 Q116 104 110 94" stroke="#84cc16" stroke-width="9" stroke-linecap="round" fill="none"/>'
     '<path d="M104 76 L116 76 L114 94 L106 94 Z" fill="#fafafa" stroke="#d6d3d1" stroke-width="1.5"/>'
     '<rect x="102" y="72" width="16" height="5" rx="2" fill="#fff" stroke="#d6d3d1" stroke-width="1.5"/>'
     '<path d="M50 60 Q60 44 70 60" fill="#a16207"/>'),
]


# ---------- THE STORY ----------
# {captain}, {mate}, {friend}: hero names; {boss}; {port}: the hero's home town; {treasure}; {island}: the villain's lair.
QUESTS = [
    dict(intro="{boss} has stolen {treasure} from the Hero Academy in {port}! {captain} and {mate} power up and chase after them to {island}.",
         twist="{mate}'s hero watch glows with a message: {treasure} is hidden at the very top of {island}!",
         arrive="There's {island}! {boss} is waiting at the top, holding {treasure} up high.",
         win="{boss} drops {treasure} and runs away! The heroes bring it home, and all of {port} cheers."),
    dict(intro="Oh no! {boss} has trapped {friend} in a giant bubble and floated away to {island}. {captain} and {mate} power up for a rescue!",
         twist="{friend}'s voice echoes on the wind: \"I'm okay! But hurry, the bubble is getting smaller!\"",
         arrive="{friend} is waving from inside the bubble, and {boss} is standing right in front of it.",
         win="Pop! The bubble bursts, {friend} is free, and {boss} stomps away. Team hug!"),
    dict(intro="{boss} has frozen all the hot cocoa in {port}! Only {treasure} from {island} can warm the town up again.",
         twist="Snowflakes start falling behind the heroes. {port} is getting colder. {mate} says to hurry!",
         arrive="{island} is covered in ice, and {boss} is sitting on a throne of frozen cocoa cups.",
         win="{treasure} glows warm and golden. Every cup of cocoa in {port} steams again. Marshmallows for everyone!"),
    dict(intro="It's the big Hero Test at {port}! The first team to ring the golden bell on {island} wins {treasure}. But {boss} wants to ruin the test.",
         twist="{boss} leaves a trail of banana peels across the rooftops. Slippery!",
         arrive="The golden bell shines on top of {island}, and {boss} is blocking the way.",
         win="Ding dong! {captain} rings the golden bell. The heroes pass the Hero Test and win {treasure}!"),
]

# (name, what you see, its own trouble)
PLACES = [
    ("the Cherry Blossom Park", "Pink petals swirl in the air like snow.",
     "The petals swirl into a giant tornado! Solve this to calm the wind."),
    ("Ramen Street", "Steamy noodle shops smell delicious.",
     "A noodle cart rolls away down the hill! Work out how to stop it."),
    ("the Neon Arcade", "Game machines beep and flash every color.",
     "A claw machine grabs {mate}'s cape! Solve this to win it back."),
    ("the Lantern Bridge", "Hundreds of paper lanterns glow over the river.",
     "The lanterns go dark, one by one. Light them up with the right number."),
    ("the Rooftop Gardens", "Flowers grow on top of every tall building.",
     "A giant sunflower won't let you pass until you answer its riddle."),
    ("the Crystal Lake", "The water is so clear you can see glowing fish.",
     "The stepping stones only rise up for the right number."),
    ("the Toy Factory", "Friendly robots build toys on long moving belts.",
     "A wind-up robot goes haywire! Enter the code to switch it off."),
    ("the Moon Shrine", "A quiet shrine sits under a giant round moon.",
     "The shrine gate is locked with a number puzzle."),
    ("the Christmas Tree Farm", "Rows of tall pine trees sparkle with fresh snow.",
     "A snowball avalanche rolls down the hill! Work out a safe path."),
    ("the Cocoa Cafe", "Warm cups of cocoa steam on every table.",
     "The cocoa machine overflows! Solve this to turn it off before the cafe floods."),
    ("the Bullet Train Station", "Super-fast trains zoom past with a whoosh.",
     "The ticket machine wants the right fare."),
    ("the Fireworks Festival", "Fireworks pop in red, gold and green.",
     "A firework zooms the wrong way! Solve this to steer it up into the sky."),
    ("the Library Tower", "Books flap their pages like birds.",
     "A book of hero secrets flies away! Catch it with the right answer."),
    ("the Bubble Fountain", "Giant soap bubbles float up from the fountain.",
     "{captain} gets stuck inside a bubble! Solve this to pop it."),
    ("Kite Hill", "Dragon kites dance in the wind.",
     "A dragon kite's string tangles around everyone. Work this out to untangle it."),
    ("the Night Market", "Stalls sell glowing toys and sweet buns.",
     "A shopkeeper mixes up your coins. Work out what you're owed."),
    ("the Ice Rink", "Skaters twirl under twinkling lights.",
     "The ice starts to crack! Solve this to freeze it solid again."),
]

# Trouble on the way: the problem is how the heroes get past it.
TROUBLES = [
    # weather
    "A thunderstorm rumbles overhead! Solve this to make a shield of light.",
    "A gust of wind blows everyone's capes over their faces! Work this out to see again.",
    "Fog rolls in so thick nobody can see. {mate} needs a number to follow.",
    "Hailstones bounce off the sidewalk like popcorn. Work this out to dodge them.",
    "A rainbow appears, but it's upside down! Solve this to flip it.",
    # creatures
    "A giant sleepy panda is napping across the road. It moves for the right number.",
    "A flock of paper cranes swirls around the heroes. Count your way through.",
    "A cheeky crow steals {captain}'s hero badge! Work this out to get it back.",
    "Tiny fox spirits swap all the street signs. Solve this to put them back.",
    "A baby dragon follows the team, sneezing sparks. Work this out to calm it down.",
    "A fluffy cat jumps onto {mate}'s head and won't get off! Solve this to coax it down.",
    # hero trouble
    "{captain}'s power fizzles and only makes bubbles! Solve this to recharge.",
    "{mate} sneezes and freezes their own shoes to the ground. Work this out to melt them free.",
    "Every hero watch starts beeping at once. Solve this to stop the alarm.",
    "The team flies too high and gets stuck in a cloud. Work this out to float back down.",
    "{mate}'s cape gets tangled in a tree. Solve this to free it.",
    "{captain} gets the hero hiccups, and every hiccup is a tiny fireworks pop! Solve this to stop them.",
    # villains
    "{boss}'s minions block the street with a giant wall of jelly. Solve this to bounce over it.",
    "A robot minion beeps a coded message. Crack it!",
    "{boss} sends a storm of sticky goo balloons. Work this out to pop them all.",
    "A rival hero team challenges you to a math race.",
    "{boss}'s spy drone is following the team. Solve this to shoo it away.",
    "{boss} painted fake arrows all over the road. Work out which way is right.",
    # puzzles and locks
    "A treasure box blocks the alley, locked with a number code.",
    "A wise old turtle asks a riddle before you can cross the bridge.",
    "Sensei Hoot sends a puzzle on the hero watch. Solve it to get the next clue.",
    "A secret door behind the bakery has a number lock.",
]

# A wrong answer: the trouble gets worse each time (level 1, 2, 3+) and the way gets a detour stop.
ESCALATE = [
    ["Uh oh, that made it worse!", "Not quite, and the trouble is growing!",
     "Whoops, wrong move! Things just got trickier."],
    ["Now it's really bad! Alarms are ringing all over town.", "{mate} shouts: \"Hurry! It's getting worse!\"",
     "Oh no, it's twice as bad now!"],
    ["This is the biggest trouble the heroes have ever seen! Everyone hold on!",
     "The whole street is shaking! Even {boss} can hear the alarms.",
     "{mate} grabs {captain}'s hand: \"One more try. We believe in you!\""],
]
DETOURS = [
    "The heroes take a wrong turn: a detour adds one more stop.",
    "A traffic jam of flying scooters blocks the way. One more stop.",
    "A strong wind blows the team backwards. One more stop.",
    "{boss}'s minions chase the heroes off the map. One more stop.",
    "The team jumps onto the wrong train. Oops! One more stop.",
    "A giant puddle means going the long way around. One more stop.",
    "Kumo takes a little cloud nap halfway there. One more stop.",
    "The map blows away, and the heroes get lost. One more stop.",
    "Sticky jelly slows everyone down. One more stop.",
    "The bridge is closed for repairs! Going around adds one more stop.",
    "Everyone stops for a cup of cocoa to warm up. One more stop.",
]
# A lucky route: one problem fewer.
LUCKIES = [
    "Whoosh! A gust of wind carries the heroes right past {place}. You skip a problem!",
    "A secret tunnel opens near {place}. You pop out ahead and skip a problem!",
    "Kumo puffs up big and flies everyone over the rooftops. You skip a problem!",
    "A friendly dragon gives the team a ride on her back. You skip a problem!",
    "The bullet train stops right in front of you. Zoom! You skip a problem!",
    "Sensei Hoot shows a faster way past {place}. You skip a problem!",
    "{mate} spots a shortcut through {place}. You skip a problem!",
    "A shooting star zips by, and the heroes ride its sparkly trail. You skip a problem!",
    "A cup of Cocoa's magic cocoa gives everyone super speed. You skip a problem!",
    "A rainbow bridge stretches out from {place}. It's a shortcut! You skip a problem!",
    "{boss}'s minions get lost and leave the road clear. You skip a problem!",
    "A flock of paper cranes lifts the heroes over a wall. You skip a problem!",
]
CHEERS = ["Nice! The heroes cheer and dash on.", "That did it! Onward!",
          "{mate} gives a thumbs up. Hero power!", "Perfect! The way is clear."]
BOSS_HITS = ["Kapow! {boss} wobbles.", "Bam! {boss} tumbles backwards.", "Zing! {boss} spins around, dizzy."]
WEATHER = ["The hero watches glow: time to power up!", "Capes flap in the wind as the team takes off.",
           "The town bells ring: heroes needed!", "Hands in the middle... Team, go!"]  # how each quest opens
PORTS = ["Blossom City", "Lantern Town", "Maple Harbor", "Snowcap Village"]
TREASURES = ["the Rainbow Gem", "the Golden Hero Badge", "the Sun Pearl", "the Starlight Bell"]
ISLANDS = ["Thunder Tower", "the Floating Castle", "Shadow Mountain", "the Cloud Fortress"]
DIRECTIONS = ["up", "down", "left", "right"]


# Adventures: the other kind of route. The problem is how the heroes win it. A label starts lowercase (it's
# capitalized when shown). {place} is the route's place; {foe}, {minions}, {monster}, {rival} come from CAST.
ADVENTURES = [
    dict(emoji="🥋", label="battle {foe} on the rooftops",
         scene="{foe} jumps out on the rooftops and challenges {captain} to a hero battle! Solve this to power up a special move.",
         worse=["{foe} dodges and sticks out their tongue!", "A blast from {foe} knocks {captain}'s beanie sideways!"],
         win="Kapow! {captain}'s special move sends {foe} flying into a pile of soft laundry.",
         lucky="{foe} trips over their own cape and gives up! You skip a problem!"),
    dict(emoji="💨", label="surf the wind over {place}",
         scene="A huge gust lifts the heroes high above {place}. Solve this to steer the wind.",
         worse=["The wind spins everyone like a top!", "A pigeon lands on {mate}'s head!"],
         win="Whoosh! The heroes glide down for a perfect landing.",
         lucky="The wind blows you straight past {place}. You skip a problem!"),
    dict(emoji="👾", label="stop the {minions}",
         scene="A crowd of {minions} marches down the street, making a mess! Solve this to power up a team attack.",
         worse=["The {minions} build a tower and throw jelly!", "More {minions} pop out of the drains!"],
         win="Team attack! The {minions} tumble away like bowling pins.",
         lucky="The {minions} see the heroes coming and run away. You skip a problem!"),
    dict(emoji="🐲", label="tame the {monster}",
         scene="A giant {monster} is stomping through town! Solve this to calm it down.",
         worse=["The {monster} roars so loud the windows rattle!", "The {monster} sits on a bus. Oops!"],
         win="The {monster} purrs, curls up and falls asleep. Shhh.",
         lucky="The {monster} just wanted a snack! You give it a sweet bun, and it waddles away. You skip a problem!"),
    dict(emoji="🎡", label="rescue the kids stuck on the Ferris wheel",
         scene="The Ferris wheel is stuck, and kids are waving from the top! Solve this to get it moving.",
         worse=["The Ferris wheel creaks and wobbles!", "A cart starts swinging back and forth!"],
         win="The wheel turns again, and the kids cheer: \"Thank you, heroes!\"",
         lucky="A friendly giant robot lifts the kids down. You skip a problem!"),
    dict(emoji="🏁", label="race {rival} across town",
         scene="{rival} challenges the team to a race across town! Solve this for a speed boost.",
         worse=["{rival} zooms ahead!", "{captain}'s shoelace comes untied. Oops!"],
         win="{captain} crosses the finish line first! {rival} gives everyone a high five.",
         lucky="{rival} stops to buy ice cream. You win and skip a problem!"),
    dict(emoji="🏯", label="explore the secret dojo at {place}",
         scene="A hidden dojo appears at {place}. The old training robot at the door asks a riddle.",
         worse=["The training robot shoots foam balls! Bonk!", "The floor starts spinning in circles!"],
         win="The training robot bows: \"You may pass.\" Inside is a brand-new power scroll!",
         lucky="The dojo master recognizes {captain} and opens the door. You skip a problem!"),
    dict(emoji="🧊", label="unfreeze the wishing fountain",
         scene="{boss} froze the wishing fountain, and everyone's wishes are stuck inside! Solve this to melt it.",
         worse=["The ice spreads across the sidewalk. Slippery!", "{mate} slides into a snowbank. Poof!"],
         win="The fountain splashes again, and the wishes float up like sparkles.",
         lucky="The sun comes out and melts it all by itself. You skip a problem!"),
    dict(emoji="🛸", label="chase {boss}'s robot drones",
         scene="{boss}'s robot drones zoom over the rooftops! Solve this to catch them.",
         worse=["A drone zaps {captain}'s cape!", "The drones split up and fly in two directions!"],
         win="Zap! The drones fizzle and float gently down.",
         lucky="The drones crash into a billboard. You skip a problem!"),
    dict(emoji="🐱", label="help a lost kitten near {place}",
         scene="A tiny lost kitten is crying near {place}. Solve this to find its way home.",
         worse=["The kitten climbs higher up a tree!", "The kitten sneezes and runs the other way!"],
         win="The kitten is home! Its family gives the heroes warm cookies.",
         lucky="The kitten's mom finds it first and purrs a thank you. You skip a problem!"),
]
# The cast an adventure draws from. Lines may name the boss.
CAST = {
    "foe": ["Thunder Kid", "a sneaky ninja", "{boss}'s bodyguard", "Masked Mimi", "Doctor Bubblegum"],
    "minions": ["jelly goblins", "wind-up robot minions", "shadow bunnies", "goo blobs"],
    "monster": ["lava lizard", "snow yeti", "sea serpent", "noodle monster"],
    "rival": ["Speedy Sora", "the Rocket Twins", "Turbo Taro", "a show-off hero"],
}


# ---------- PICTURES ----------
def background(width, height):
    """A winter city at dusk under the quest map: a pink sky, the skyline with lit windows, and falling snow."""
    buildings = []
    x, i = 0, 0
    while x < width:
        w = 34 + (i * 17) % 30
        h = 46 + (i * 29) % 50
        top = height - h
        buildings.append(f'<rect x="{x}" y="{top}" width="{w - 4}" height="{h}" fill="#2a2152"/>')
        for wy in range(top + 8, height - 8, 12):
            for wx in range(x + 6, x + w - 10, 10):
                if (wx * 7 + wy * 3 + i) % 5 < 2:
                    buildings.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="#fde68a" opacity=".55"/>')
        x += w
        i += 1
    snow = "".join(f'<circle cx="{(i * 53) % width}" cy="{(i * 31 + i * i) % (height - 40)}" r="{1.2 + (i % 3) * 0.5}" '
                   f'fill="#fff" opacity="{0.35 + (i % 4) * 0.12:.2f}"/>' for i in range(34))
    return (f'<rect width="{width}" height="{height}" rx="16" fill="#3b2a6b"/>'
            f'<ellipse cx="{width * 0.5:.0f}" cy="{height:.0f}" rx="{width * 0.6:.0f}" ry="{height * 0.6:.0f}" '
            'fill="#f472b6" opacity=".22"/>'
            f'<circle cx="{width * 0.18:.0f}" cy="34" r="16" fill="#fef3c7" opacity=".85"/>'
            f'<g opacity=".9">{"".join(buildings)}</g>' + snow)


def destination(x, y):
    """The villain's dark tower on a floating rock, centered on x - 46 like the pirates' island."""
    x -= 46
    return (f'<ellipse cx="{x}" cy="{y + 6}" rx="44" ry="12" fill="#1e1b4b"/>'
            f'<path d="M{x - 40} {y + 6} Q{x} {y + 40} {x + 40} {y + 6} Z" fill="#312e81"/>'
            f'<rect x="{x - 20}" y="{y - 46}" width="40" height="52" fill="#4c1d95"/>'
            f'<rect x="{x - 34}" y="{y - 22}" width="16" height="28" fill="#5b21b6"/>'
            f'<rect x="{x + 18}" y="{y - 22}" width="16" height="28" fill="#5b21b6"/>'
            f'<path d="M{x - 24} {y - 46} L{x} {y - 74} L{x + 24} {y - 46} Z" fill="#7c3aed"/>'
            f'<path d="M{x - 37} {y - 22} L{x - 26} {y - 36} L{x - 15} {y - 22} Z M{x + 15} {y - 22} L{x + 26} {y - 36} '
            f'L{x + 37} {y - 22} Z" fill="#7c3aed"/>'
            f'<rect x="{x - 6}" y="{y - 30}" width="12" height="14" rx="6" fill="#facc15" opacity=".8"/>'
            f'<rect x="{x - 8}" y="{y - 8}" width="16" height="14" rx="8" fill="#1e1b4b"/>'
            f'<path d="M{x + 30} {y - 60} L{x + 24} {y - 48} L{x + 30} {y - 48} L{x + 25} {y - 36}" stroke="#fde047" '
            'stroke-width="2.5" fill="none"/>')


def vehicle(x, y, captain_art, scale=1.0):
    """The captain riding Kumo's cloud with a sparkly trail; x is its middle, y its top."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({scale})">'
            '<path d="M-40 52 Q-58 46 -74 52" stroke="#fbcfe8" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
            '<path d="M-40 60 Q-56 58 -68 64" stroke="#bae6fd" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/>'
            + _sparkle(-62, 40, 5, "#fde68a") + _sparkle(-78, 58, 4, "#fff") +
            f'<g transform="translate(-18 -4) scale(.3)">{captain_art}</g>'
            '<g fill="#f8fafc"><circle cx="-24" cy="52" r="12"/><circle cx="-4" cy="46" r="15"/><circle cx="18" cy="50" r="13"/>'
            '<circle cx="34" cy="56" r="9"/><ellipse cx="2" cy="60" rx="38" ry="9"/></g>'
            '<g fill="#e2e8f0"><ellipse cx="2" cy="64" rx="30" ry="4"/></g>'
            '<ellipse cx="10" cy="52" rx="2" ry="2.5" fill="#1e293b"/><ellipse cx="22" cy="52" rx="2" ry="2.5" fill="#1e293b"/>'
            '<path d="M14 57 Q16 59 18 57" stroke="#475569" stroke-width="1.2" fill="none"/>'
            '</g>')


STOP_DONE, STOP_AHEAD, STOP_DETOUR = "#f9a8d4", "#ffffff55", "#ff6b6b"
ROUTE_LINE = "#fbcfe8"


def route_stop(x, y, reached):
    """A won quest on the home page's road to the treat: a little gem."""
    fill, edge = ("#f472b6", "#fde68a") if reached else ("#3b3470", "#5b5596")
    return (f'<path d="M{x:.0f} {y - 10:.0f} L{x + 9:.0f} {y - 2:.0f} L{x:.0f} {y + 10:.0f} L{x - 9:.0f} {y - 2:.0f} Z" '
            f'fill="{fill}" stroke="{edge}" stroke-width="2"/>')


def route_goal(x, y):
    """The Hero Crystal at the end of the road."""
    return (f'<circle cx="{x:.0f}" cy="{y - 4:.0f}" r="26" fill="#a5f3fc" opacity=".25"/>'
            f'<path d="M{x - 16:.0f} {y - 12:.0f} L{x - 8:.0f} {y - 22:.0f} L{x + 8:.0f} {y - 22:.0f} L{x + 16:.0f} {y - 12:.0f} '
            f'L{x:.0f} {y + 14:.0f} Z" fill="#67e8f9" stroke="#0891b2" stroke-width="2"/>'
            f'<path d="M{x - 16:.0f} {y - 12:.0f} H{x + 16:.0f} M{x - 8:.0f} {y - 22:.0f} L{x:.0f} {y + 14:.0f} '
            f'M{x + 8:.0f} {y - 22:.0f} L{x:.0f} {y + 14:.0f}" stroke="#0891b2" stroke-width="1.5" fill="none"/>'
            + _sparkle(x + 18, y - 24, 5, "#fff"))
