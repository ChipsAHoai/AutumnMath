"""Story mode: an original pirate crew sails to an island, one problem per stop, and fights the boss at the end.

After each solved stop Autumn picks between two routes. A route is lucky 1 time in 10 (smooth sailing, one
problem fewer); otherwise trouble on the way, and the next problem is how the crew gets past it. A wrong answer
never skips the problem: the trouble gets worse and the route gets a detour stop. Every voyage draws its own
storyline, places, crew and boss. The voyage is a plain dict so it saves with the rest of the quiz.

Characters are drawn as SVG in a 120 x 160 box, standing at y = 150.
"""
import random

# ---------- THE CREW ----------
SKIN = {"light": "#ffd9b8", "tan": "#e9b48a", "brown": "#b97a4e", "dark": "#7a4a2a"}

HAIR = {
    "spiky": lambda c: f'<path d="M28 60 L24 40 L36 46 L36 26 L48 38 L56 20 L64 36 L76 22 L80 40 L94 34 L90 52 L96 62 Q80 44 60 46 Q40 44 28 60 Z" fill="{c}"/>',
    "bob": lambda c: f'<path d="M26 78 Q22 34 60 30 Q98 34 94 78 L86 78 Q86 54 74 46 Q64 56 40 52 Q34 60 34 78 Z" fill="{c}"/>',
    "swoop": lambda c: f'<path d="M28 64 Q26 30 62 28 Q96 30 92 60 Q78 40 58 50 Q46 54 28 64 Z" fill="{c}"/>',
    "buzz": lambda c: f'<path d="M30 56 Q32 30 60 30 Q88 30 90 56 Q78 44 60 44 Q42 44 30 56 Z" fill="{c}"/>',
    "tuft": lambda c: f'<path d="M50 34 Q56 14 66 22 Q62 26 64 34 Z" fill="{c}"/>',
}


def _tricorn(c):
    return (f'<path d="M20 44 Q60 2 100 44 Q80 34 60 36 Q40 34 20 44 Z" fill="{c}"/>'
            '<path d="M36 30 Q60 14 84 30" stroke="#f6c945" stroke-width="3" fill="none"/>'
            '<circle cx="60" cy="28" r="5" fill="#fff"/>'
            '<path d="M57 27 h6 M58 31 l4 -4 M62 31 l-4 -4" stroke="#222" stroke-width="1.4"/>')


HATS = {
    "bandana": lambda c: (f'<path d="M27 56 Q28 26 60 26 Q92 26 93 56 Q60 42 27 56 Z" fill="{c}"/>'
                          '<g fill="#fff" opacity=".85"><circle cx="46" cy="38" r="2.4"/><circle cx="62" cy="33" r="2.4"/>'
                          '<circle cx="78" cy="40" r="2.4"/></g>'
                          f'<path d="M92 50 L108 44 L104 58 Z M92 52 L110 60 L98 66 Z" fill="{c}"/>'),
    "tricorn": _tricorn,
    "goggles": lambda c: ('<path d="M28 48 Q60 38 92 48" stroke="#5a3a22" stroke-width="6" fill="none"/>'
                          f'<circle cx="46" cy="44" r="9" fill="{c}" stroke="#5a3a22" stroke-width="3"/>'
                          f'<circle cx="74" cy="44" r="9" fill="{c}" stroke="#5a3a22" stroke-width="3"/>'
                          '<circle cx="43" cy="41" r="2.5" fill="#fff"/><circle cx="71" cy="41" r="2.5" fill="#fff"/>'),
    "cap": lambda c: (f'<path d="M30 50 Q30 24 60 24 Q90 24 90 50 Z" fill="{c}"/>'
                      f'<path d="M60 48 Q90 44 104 52 Q86 56 60 52 Z" fill="{c}" opacity=".8"/>'),
    "headband": lambda c: f'<path d="M28 52 Q60 40 92 52 L92 58 Q60 46 28 58 Z" fill="{c}"/>',
}

PROPS = {
    "lantern": ('<path d="M93 112 V104" stroke="#5a3a22" stroke-width="2"/><rect x="85" y="118" width="16" height="20" rx="4" fill="#5a3a22"/>'
                '<circle cx="93" cy="128" r="6" fill="#ffb02e"/><circle cx="93" cy="128" r="11" fill="#ffb02e" opacity=".25"/>'),
    "conch": ('<path d="M86 106 Q106 98 108 118 Q100 130 88 124 Q92 116 86 106 Z" fill="#ffc4b0" stroke="#d9846a" stroke-width="2"/>'
              '<path d="M96 110 Q102 114 98 120" stroke="#d9846a" stroke-width="2" fill="none"/>'),
    "wrench": ('<path d="M93 120 L104 92" stroke="#8a97a6" stroke-width="5" stroke-linecap="round"/>'
               '<path d="M98 90 Q104 80 112 88 L106 92 L108 96 Q100 98 98 90 Z" fill="#8a97a6"/>'),
    "anchor": ('<path d="M96 80 V136 M86 90 H106 M80 124 Q96 144 112 124" stroke="#4c5a68" stroke-width="5" fill="none" stroke-linecap="round"/>'
               '<circle cx="96" cy="76" r="5" fill="none" stroke="#4c5a68" stroke-width="4"/>'),
    "spyglass": ('<path d="M90 120 L112 96" stroke="#8b5a2b" stroke-width="7" stroke-linecap="round"/>'
                 '<path d="M106 102 L114 94" stroke="#f6c945" stroke-width="9" stroke-linecap="round"/>'),
    "compass": ('<circle cx="96" cy="124" r="10" fill="#f6c945" stroke="#8b5a2b" stroke-width="3"/>'
                '<path d="M96 116 L99 124 L96 132 L93 124 Z" fill="#e23d3d"/>'),
}

# id: (full name, short name, job, power, look)
CREW = {
    "kit": ("Captain Kit Ember", "Kit", "Captain", "Foxfire lantern: lights the way through any fog.",
            dict(skin="light", hair="#e8641c", cut="bob", hair_back=True, ears="#e8641c", tail="#e8641c", eyes="#2e8a57",
                 shirt="#fff4e0", vest="#c0392b", pants="#2b3a55", hat="bandana", hat_color="#e23d3d", prop="lantern",
                 grin=True, freckles=True)),
    "marlo": ("Marlo Tidewhistle", "Marlo", "Helmsman", "Blows his conch and dolphins pull the ship.",
              dict(skin="brown", hair="#1f2a44", cut="swoop", eyes="#2bb3c0", shirt="#2bb3c0", pants="#f4d58d",
                   hat="headband", hat_color="#fff", prop="conch")),
    "nell": ("Nell Brassgear", "Nell", "Inventor", "Builds anything from scrap: cannons, gliders, cookie machines.",
             dict(skin="tan", hair="#6b3b1f", cut="bob", hair_back=True, eyes="#7650d0", shirt="#8a6d3b", pants="#3a3a3a",
                  hat="goggles", hat_color="#7fd3ff", prop="wrench", grin=True)),
    "bramble": ("Big Bramble", "Bramble", "Deckhand", "Gentle giant who can lift the anchor with one hand.",
                dict(skin="dark", hair="#2f8a57", cut="buzz", eyes="#6b4a2b", shirt="#2f8a57", vest="#1d5e3a",
                     pants="#6b4a2b", prop="anchor")),
    "pip": ("Pip Stormkite", "Pip", "Lookout", "Spots islands from the crow's nest before anyone else.",
            dict(skin="light", hair="#f6c945", cut="spiky", eyes="#3b82c4", shirt="#3b82c4", pants="#fff", hat="cap",
                 hat_color="#e8761f", prop="spyglass", grin=True, freckles=True)),
    "sable": ("Sable", "Sable", "Ship's cat, navigator", "Always knows which way is north. Never gets lost.",
              dict(skin="#4a4a5a", hair="#4a4a5a", cut="tuft", ears="#4a4a5a", tail="#4a4a5a", eyes="#f6c945",
                   shirt="#7650d0", pants="#4a4a5a", hat="tricorn", hat_color="#1b1b2b", prop="compass")),
}
DEFAULT_CAPTAIN = "kit"


def crew_art(crew_id: str) -> str:
    """The SVG pieces of one crew member, in the 120 x 160 box."""
    o = CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[4]
    s = SKIN.get(o["skin"], o["skin"])
    out = ['<ellipse cx="60" cy="152" rx="30" ry="5" fill="rgba(0,0,0,.18)"/>']
    if o.get("tail"):
        out.append(f'<path d="M76 128 Q112 120 104 92 Q100 112 80 116 Z" fill="{o["tail"]}"/>'
                   '<path d="M104 92 Q100 104 94 108 Q104 104 104 92 Z" fill="#fff"/>')
    if o.get("hair_back"):
        out.append(f'<ellipse cx="60" cy="68" rx="38" ry="40" fill="{o["hair"]}"/>')
    if o.get("ears"):
        out.append(f'<path d="M30 46 L36 14 L52 34 Z M90 46 L84 14 L68 34 Z" fill="{o["ears"]}"/>'
                   '<path d="M36 38 L38 22 L46 34 Z M84 38 L82 22 L74 34 Z" fill="#ffd2dc"/>')
    pants, shirt = o["pants"], o["shirt"]
    out += [f'<rect x="47" y="118" width="11" height="28" rx="5" fill="{pants}"/>'
            f'<rect x="62" y="118" width="11" height="28" rx="5" fill="{pants}"/>',
            '<ellipse cx="51" cy="147" rx="9" ry="5" fill="#3b2a1c"/><ellipse cx="69" cy="147" rx="9" ry="5" fill="#3b2a1c"/>',
            f'<path d="M40 98 Q60 88 80 98 L84 126 Q60 132 36 126 Z" fill="{shirt}"/>',
            '<path d="M38 116 L82 116 L83 122 L37 122 Z" fill="#3b2a1c"/><rect x="56" y="115" width="8" height="8" rx="1" fill="#f6c945"/>',
            f'<path d="M41 100 Q30 108 30 122" stroke="{shirt}" stroke-width="10" stroke-linecap="round" fill="none"/>'
            f'<circle cx="30" cy="124" r="5" fill="{s}"/>',
            f'<path d="M79 100 Q90 106 92 116" stroke="{shirt}" stroke-width="10" stroke-linecap="round" fill="none"/>']
    if o.get("vest"):
        out.append(f'<path d="M44 96 L54 128 L40 126 Z M76 96 L66 128 L80 126 Z" fill="{o["vest"]}"/>')
    out += [PROPS[o["prop"]], f'<circle cx="93" cy="118" r="5" fill="{s}"/>', f'<circle cx="60" cy="64" r="32" fill="{s}"/>']
    if o.get("freckles"):
        out.append('<g fill="#c98a5a"><circle cx="44" cy="76" r="1.3"/><circle cx="48" cy="78" r="1.3"/>'
                   '<circle cx="72" cy="78" r="1.3"/><circle cx="76" cy="76" r="1.3"/></g>')
    out.append('<ellipse cx="42" cy="78" rx="6" ry="3.5" fill="#ff9aa8" opacity=".6"/>'
               '<ellipse cx="78" cy="78" rx="6" ry="3.5" fill="#ff9aa8" opacity=".6"/>')
    for x in (48, 72):  # big anime eyes with a shine
        out.append(f'<ellipse cx="{x}" cy="68" rx="6.5" ry="8.5" fill="#1b1b2b"/><ellipse cx="{x}" cy="70" rx="4.5" ry="5.5" fill="{o["eyes"]}"/>'
                   f'<circle cx="{x + 2}" cy="64" r="2.6" fill="#fff"/><circle cx="{x - 2}" cy="72" r="1.2" fill="#fff"/>')
    out.append('<path d="M52 82 Q60 92 68 82 Z" fill="#7a2230"/><path d="M53 82 H67" stroke="#fff" stroke-width="2"/>' if o.get("grin")
               else '<path d="M54 83 Q60 88 66 83" stroke="#5a2a20" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    out.append(HAIR[o["cut"]](o["hair"]))
    if o.get("hat"):
        out.append(HATS[o["hat"]](o["hat_color"]))
    return "".join(out)


# ---------- THE VILLAINS ----------
def _angry_eyes(y=66, a=48, b=72, c="#ffeb3b"):
    return (f'<path d="M{a - 8} {y - 10} L{a + 6} {y - 5} M{b + 8} {y - 10} L{b - 6} {y - 5}" stroke="#1b1b2b" stroke-width="3.5" stroke-linecap="round"/>'
            f'<ellipse cx="{a}" cy="{y}" rx="5" ry="4" fill="{c}"/><ellipse cx="{b}" cy="{y}" rx="5" ry="4" fill="{c}"/>'
            f'<circle cx="{a}" cy="{y}" r="2" fill="#1b1b2b"/><circle cx="{b}" cy="{y}" r="2" fill="#1b1b2b"/>')


_SHADOW = '<ellipse cx="60" cy="152" rx="34" ry="5" fill="rgba(0,0,0,.2)"/>'
_TENTACLES = "".join(f'<path d="M{x + 4} 100 Q{x - 6 + i * 3} 128 {x + (10 if i % 2 else -4)} 148" stroke="#7b3fa0" '
                     'stroke-width="10" fill="none" stroke-linecap="round"/>' for i, x in enumerate((24, 40, 56, 72, 88)))

# (name, what they do, art)
VILLAINS = [
    ("Admiral Inkspill", "Sprays ink so you can't see the numbers.", _SHADOW + _TENTACLES +
     '<path d="M26 104 Q20 40 60 30 Q100 40 94 104 Z" fill="#9b59b6"/><g fill="#c39bd3"><circle cx="40" cy="92" r="4"/>'
     '<circle cx="80" cy="94" r="5"/><circle cx="62" cy="98" r="3"/></g>' + _angry_eyes(70) +
     '<path d="M50 84 Q60 80 70 84" stroke="#3a1450" stroke-width="3" fill="none"/>' + _tricorn("#1b1b2b")),
    ("Baron Rustjaw", "A clockwork pirate. His gears grind when he's wrong.", _SHADOW +
     '<rect x="44" y="118" width="12" height="30" fill="#6d7b88"/><rect x="64" y="118" width="12" height="30" fill="#6d7b88"/>'
     '<rect x="32" y="92" width="56" height="32" rx="6" fill="#8a97a6"/><circle cx="60" cy="108" r="9" fill="#c0703a" stroke="#7a4020" stroke-width="3"/>'
     '<rect x="28" y="30" width="64" height="58" rx="10" fill="#9aa7b4" stroke="#5b6874" stroke-width="3"/>'
     '<rect x="34" y="72" width="52" height="14" fill="#b5612a"/>'
     '<path d="M38 72 V86 M46 72 V86 M54 72 V86 M62 72 V86 M70 72 V86 M78 72 V86" stroke="#7a3a18" stroke-width="2"/>'
     '<circle cx="46" cy="52" r="8" fill="#ff3b30"/><circle cx="46" cy="52" r="3" fill="#fff"/>'
     '<rect x="66" y="46" width="16" height="10" rx="2" fill="#1b1b2b"/><path d="M60 30 V18" stroke="#5b6874" stroke-width="3"/>'
     '<circle cx="60" cy="16" r="4" fill="#ff3b30"/>'),
    ("Madame Maelstrom", "Spins whirlpools that pull the ship off course.", _SHADOW +
     '<path d="M30 148 Q60 80 90 148 Z" fill="#1e7fa6"/>'
     '<path d="M40 140 Q60 120 78 136 Q64 128 52 140 M48 124 Q60 112 72 122" stroke="#9fe3ff" stroke-width="3" fill="none"/>'
     '<path d="M36 66 Q34 20 60 18 Q86 20 84 66 L92 96 L28 96 Z" fill="#0c3b5c"/><circle cx="60" cy="62" r="24" fill="#bfe6dd"/>'
     + _angry_eyes(62, 50, 70, "#7ff0ff") +
     '<path d="M52 74 Q60 70 68 74" stroke="#0c3b5c" stroke-width="2.5" fill="none"/>'
     '<path d="M40 98 Q60 92 80 98 L84 122 L36 122 Z" fill="#7650d0"/>'
     '<path d="M60 18 Q50 6 64 4 Q58 10 66 14" stroke="#7ff0ff" stroke-width="3" fill="none"/>'),
    ("Grimfin", "A shark brute who chomps wrong answers.", _SHADOW +
     '<rect x="44" y="120" width="12" height="28" rx="5" fill="#3c4a5a"/><rect x="64" y="120" width="12" height="28" rx="5" fill="#3c4a5a"/>'
     '<path d="M32 96 Q60 86 88 96 L90 126 L30 126 Z" fill="#7b2d2d"/><path d="M60 8 L70 34 L52 34 Z" fill="#5f7d95"/>'
     '<ellipse cx="60" cy="62" rx="36" ry="32" fill="#6f8ea8"/><path d="M30 72 Q60 104 90 72 Q60 84 30 72 Z" fill="#fff"/>'
     '<path d="M34 74 l4 6 l4 -5 l4 6 l4 -6 l4 6 l4 -6 l4 6 l4 -6 l4 6 l4 -5 l4 5" stroke="#6f8ea8" stroke-width="2" fill="none"/>'
     + _angry_eyes(54, 44, 76) +
     '<path d="M26 58 Q18 50 22 42 M94 58 Q102 50 98 42" stroke="#5f7d95" stroke-width="3" fill="none"/>'),
    ("Captain Fogbottle", "A ghost who lives in a bottle and hides in the mist.", _SHADOW +
     '<rect x="46" y="12" width="28" height="8" rx="3" fill="#a0703e"/>'
     '<path d="M48 20 H72 V34 Q86 40 86 52 V140 Q60 152 34 140 V52 Q34 40 48 34 Z" fill="#cfe9e2" fill-opacity=".55" stroke="#7aa89c" stroke-width="3"/>'
     '<path d="M42 128 Q38 70 60 64 Q82 70 78 128 L72 120 L66 128 L60 120 L54 128 L48 120 Z" fill="#fff"/>'
     + _angry_eyes(92, 52, 68, "#5ad1ff") +
     '<ellipse cx="60" cy="106" rx="5" ry="6" fill="#33405a"/><path d="M42 74 Q60 50 78 74 Q60 66 42 74 Z" fill="#1b1b2b"/>'),
    ("The Coral Duchess", "Her coral crown grows spikes when she's angry.", _SHADOW +
     '<path d="M34 148 Q38 100 60 96 Q82 100 86 148 Z" fill="#ff6f91"/>'
     '<path d="M40 140 Q60 128 80 140" stroke="#ffd1dc" stroke-width="3" fill="none"/><circle cx="60" cy="70" r="28" fill="#f5c6a5"/>'
     + _angry_eyes(70) +
     '<path d="M50 84 Q60 80 70 84" stroke="#a0304e" stroke-width="3" fill="none"/>'
     '<path d="M32 52 L36 24 L42 44 L48 14 L54 40 L60 8 L66 40 L72 14 L78 44 L84 24 L88 52 Q60 40 32 52 Z" fill="#ff4f6d"/>'),
    ("Lord Thunderhull", "A living warship. Every cannon is a times table.", _SHADOW +
     '<path d="M18 104 H102 L90 146 H30 Z" fill="#6b4120"/><path d="M18 104 H102 L100 112 H20 Z" fill="#8b5a2b"/>'
     '<g fill="#1b1b2b"><circle cx="38" cy="124" r="6"/><circle cx="60" cy="124" r="6"/><circle cx="82" cy="124" r="6"/></g>'
     '<rect x="56" y="40" width="8" height="64" fill="#4a2c14"/>'
     '<path d="M28 30 Q22 8 44 10 Q52 -2 70 6 Q92 0 96 20 Q108 30 92 40 H32 Q18 40 28 30 Z" fill="#4b5563"/>'
     + _angry_eyes(26, 48, 72) +
     '<path d="M58 40 L50 56 L60 56 L52 74" stroke="#ffeb3b" stroke-width="4" fill="none" stroke-linejoin="round"/>'),
    ("Barnacle Bess", "So old and crusty that barnacles grow on her coat.", _SHADOW +
     '<rect x="46" y="120" width="11" height="28" rx="5" fill="#2b3a55"/><rect x="63" y="120" width="11" height="28" rx="5" fill="#2b3a55"/>'
     '<path d="M34 96 Q60 84 86 96 L90 130 L30 130 Z" fill="#3d6b5c"/>'
     '<g fill="#d9d2c0" stroke="#8a8270"><circle cx="42" cy="110" r="4"/><circle cx="76" cy="104" r="5"/>'
     '<circle cx="64" cy="120" r="3.5"/><circle cx="50" cy="124" r="3"/></g>'
     '<circle cx="60" cy="64" r="28" fill="#cfa98a"/>'
     '<path d="M32 56 Q36 30 60 30 Q84 30 88 56 Q70 46 60 50 Q50 46 32 56 Z" fill="#cfd6dc"/>' + _angry_eyes(66) +
     '<rect x="64" y="60" width="16" height="12" rx="3" fill="#1b1b2b"/>'
     '<path d="M48 80 Q60 76 72 80" stroke="#6b3b20" stroke-width="3" fill="none"/>' + _tricorn("#3d2b1f")),
    ("Captain Hexwhisker", "A rat sorcerer who scrambles digits with a spell.", _SHADOW +
     '<path d="M86 132 Q112 126 106 100" stroke="#b0a0a8" stroke-width="5" fill="none" stroke-linecap="round"/>'
     '<path d="M36 148 Q40 98 60 94 Q80 98 84 148 Z" fill="#3a2550"/><circle cx="60" cy="68" r="26" fill="#9c8c94"/>'
     '<circle cx="36" cy="46" r="11" fill="#9c8c94"/><circle cx="84" cy="46" r="11" fill="#9c8c94"/>'
     '<circle cx="36" cy="46" r="6" fill="#ffb3c6"/><circle cx="84" cy="46" r="6" fill="#ffb3c6"/>'
     + _angry_eyes(66, 50, 70, "#b6ff5c") +
     '<circle cx="60" cy="80" r="4" fill="#ff6f91"/>'
     '<path d="M56 82 L30 78 M56 84 L30 88 M64 82 L90 78 M64 84 L90 88" stroke="#4a3a44" stroke-width="1.5"/>'
     '<path d="M22 150 L30 96" stroke="#6b4120" stroke-width="4"/><circle cx="31" cy="92" r="7" fill="#b6ff5c"/>'),
    ("The Gulper", "A deep-sea anglerfish. Don't follow its light!", _SHADOW +
     '<path d="M60 40 Q88 10 98 30" stroke="#3a4a6a" stroke-width="4" fill="none"/>'
     '<circle cx="98" cy="32" r="8" fill="#fff36b"/><circle cx="98" cy="32" r="15" fill="#fff36b" opacity=".3"/>'
     '<path d="M16 96 Q22 44 62 44 Q102 44 104 96 Q100 140 60 142 Q20 140 16 96 Z" fill="#2c3e66"/>'
     '<path d="M104 96 L118 80 L118 112 Z" fill="#2c3e66"/><path d="M22 100 Q60 140 100 100 Q60 116 22 100 Z" fill="#1b1b2b"/>'
     '<path d="M26 102 l5 9 l5 -7 l5 9 l5 -8 l5 9 l5 -8 l5 9 l5 -8 l5 9 l5 -8 l5 8 l5 -8" stroke="#fff" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
     + _angry_eyes(78, 44, 76, "#fff36b")),
]


def figure_svg(art: str, height: int, label: str = "") -> str:
    """A crew member or villain as a standalone picture `height` pixels tall."""
    title = f"<title>{label}</title>" if label else ""
    return (f'<svg viewBox="0 0 120 160" width="{height * 3 // 4}" height="{height}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img">{title}{art}</svg>')


def crew_svg(crew_id: str, height: int = 64) -> str:
    return figure_svg(crew_art(crew_id), height, CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[0])


def villain_svg(index: int, height: int = 64) -> str:
    name, _, art = VILLAINS[index]
    return figure_svg(art, height, name)


# ---------- THE STORY ----------
# Each quest is a whole storyline: how it starts, a twist halfway, the arrival, and two endings.
QUESTS = [
    dict(intro="{captain}'s crew sets sail from {port}. {mate} unrolls an old map: {boss} has buried {treasure} somewhere on {island}.",
         twist="Halfway there, a message in a bottle bobs alongside. It's a second map! The treasure is under the tallest palm on {island}.",
         arrive="Land ho! {island} rises out of the waves, and {boss} is standing guard over {treasure}.",
         win="{boss} splashes into the sea! The crew digs under the tallest palm and finds {treasure}.",
         lose="{boss} chases the ship away from {island}. {treasure} will have to wait for another day."),
    dict(intro="Oh no! {boss} has kidnapped {friend} and sailed off toward {island}. {captain}'s crew races out of {port} to the rescue.",
         twist="A seagull drops a note on deck. It's from {friend}: \"I'm locked in a cage on {island}. Hurry!\"",
         arrive="There's {island}! {friend} is waving from a cage, and {boss} is standing right in front of it.",
         win="{boss} drops the key and runs away. {friend} is free, and the whole crew sails home cheering.",
         lose="{boss} is too strong today. The crew sails back to {port} to plan a new rescue."),
    dict(intro="The Great Sea Race begins at {port}! The first crew to ring the bell on {island} wins {treasure}. {boss} is racing too, and plays dirty.",
         twist="{boss}'s ship pulls up alongside and fires a cannonball of seaweed! It misses, just barely. They're catching up!",
         arrive="The finish bell on {island} is in sight, and {boss} is right beside you. It's a race to the end!",
         win="Ding! {captain} rings the bell first. The crew wins the Great Sea Race and {treasure}!",
         lose="{boss} rings the bell first. Second place this time. There's always next year's race."),
    dict(intro="A curse has turned all the fish in {port} to stone! Only {treasure} from {island} can break it, and {boss} cast the curse.",
         twist="The sea glows purple. {boss}'s curse is spreading! {mate} says the crew must hurry.",
         arrive="{island} is wrapped in purple fog. {boss} holds {treasure} high, laughing.",
         win="{boss} drops {treasure}! It glows gold, the curse breaks, and every fish in {port} swims free again.",
         lose="The fog pushes the ship back. The curse holds for now. The crew will try again."),
]

# (name, what you see, its own trouble)
PLACES = [
    ("the Coral Palace", "Mermaid guards wave from pink towers.",
     "A mermaid guard blocks the gate with her trident. She opens it for the right answer."),
    ("the Great Statue", "A stone giant holds a lantern over the sea.",
     "The statue's eyes light up and it asks a riddle in a booming voice."),
    ("Lantern Lighthouse", "The lighthouse keeper rings a bell in welcome.",
     "The lighthouse lamp has gone out! Fix the light so ships don't crash."),
    ("the Whisper Caves", "Echoes giggle back at the crew.",
     "The cave splits three ways, and only one number marks the way out."),
    ("the Sunken Library", "Books float in bubbles under the water.",
     "A book bubble pops open to a locked page. Solve it to read the clue."),
    ("Cinnamon Cove", "The whole cove smells like warm cinnamon rolls.",
     "The baker crab will trade a map piece for help with her recipe."),
    ("Thunder Rock", "Lightning dances around a black rock.",
     "A strong gust of wind snaps the sail! Solve this to stitch it back together."),
    ("the Glass Reef", "The water is so clear you can see turtles below.",
     "Crunch! The hull scrapes the glass coral. Patch it fast."),
    ("Moonwell Harbor", "Lanterns float on the water like little moons.",
     "The harbor gate only opens for the right toll number."),
    ("Old Turtle Island", "The island blinks. It's a giant sleepy turtle!",
     "The turtle wakes up grumpy and wants a math puzzle before you can pass."),
    ("the Floating Market", "Boats sell fruit, maps and squeaky toys.",
     "A merchant mixes up your change. Work out what you're owed."),
    ("the Singing Cliffs", "The wind hums tunes through the rocks.",
     "The song is so loud the crew can't hear the captain! Signal the number instead."),
    ("Mango Lagoon", "Mangoes drop into the water with a plop.",
     "Monkeys steal the snacks! Win them back with the right answer."),
    ("the Iron Bridge", "A huge bridge stretches between two islands.",
     "The bridge is down. The bridge keeper raises it for the right number."),
    ("Seaglass Bay", "The beach sparkles green and blue.",
     "Fog rolls in. {mate} needs a number to steer by."),
    ("the Volcano Springs", "Warm bubbles fizz around the ship.",
     "The volcano rumbles! Count out the safe path between the hot rocks."),
]

# Trouble on the way: the problem is how the crew gets past it.
TROUBLES = [
    # weather
    "A strong gust of wind snaps the sail! Solve this to stitch it back together.",
    "Thick fog rolls in and the crew can't see the bow. {mate} needs a number to steer by.",
    "Lightning cracks the mast! Work this out to brace it.",
    "The wind dies completely. Solve this to keep the oars rowing together.",
    "Hail pings off the deck like marbles! Solve this to get the crew under cover.",
    "A waterspout is spinning toward the ship! Work out which way to turn.",
    # sea creatures
    "A sea serpent rises from the water. It lets you pass if you answer its riddle.",
    "A grumpy giant crab clamps onto the anchor chain. Solve this to tickle it loose.",
    "A school of jellyfish glows all around the ship. Count your way through without a sting.",
    "A friendly whale asks for help with her homework before she'll move out of the way.",
    "A pod of noisy seals climbs aboard and won't leave until you solve their puzzle.",
    "A giant octopus juggles the cannonballs! Work this out to get them back.",
    "Pufferfish puff up and block the channel. Solve this before they float away.",
    # ship trouble
    "The hull springs a leak! Work out how many buckets to bail.",
    "The cannon jams. Fix it with this.",
    "The rudder gets stuck in seaweed. Solve this to cut it free.",
    "The anchor chain tangles. Count it out to free it.",
    "Termites are snacking on the deck! Work this out to patch the planks.",
    "The ship's wheel spins loose. Fix it with the right number.",
    # crew trouble
    "{mate} drops the compass overboard! Work out the heading without it.",
    "Everyone is seasick except {captain}. Solve this to keep the ship on course.",
    "Seagulls steal the snacks! Work this out to win them back.",
    "{mate} fell asleep on lookout duty. Solve this to wake everyone up in time.",
    "The cook burned the soup and the crew is grumpy. A good answer cheers them up.",
    "{mate} got tangled in the ropes, upside down. Solve this to get them down.",
    # rivals and enemies
    "{boss}'s scouts send a coded message. Crack it!",
    "A rival pirate ship blocks the way and challenges you to a math duel.",
    "A spy is hiding in a barrel! Work this out to catch them.",
    "Navy patrol boats ask for the secret password. Work it out fast.",
    "{boss}'s parrot is spying from the mast. Solve this to shoo it away.",
    # puzzles, locks and maps
    "Rain smudges the map. {mate} needs this answer to find the right heading.",
    "A barrel of supplies floats by, shut with a number lock.",
    "The map has a riddle written on the back. Solve it to read the next clue.",
    "A floating door with a combination lock bobs past. What's behind it?",
]

# A wrong answer: the trouble gets worse each time (level 1, 2, 3+) and the route gets a detour stop.
ESCALATE = [
    ["Uh oh, that made it worse!", "Not quite, and the trouble is growing!", "Wrong number! Things just got trickier."],
    ["Now it's really bad! The crew is starting to panic.", "{mate} shouts: \"Hurry, Captain! It's getting worse!\"",
     "Oh no, it's twice as bad now!"],
    ["This is the worst trouble the crew has ever seen! Everyone hold on!",
     "The ship is rocking like crazy! Even {boss} can hear the yelling.",
     "{mate} grabs the mast: \"One more try, Captain. We believe in you!\""],
]
DETOURS = [
    "The ship drifts off course: a detour adds one more stop.",
    "A reef blocks the way ahead, so the ship has to go around. One more stop.",
    "A storm pushes the ship backwards. One more stop to the island.",
    "{boss}'s scouts chase the ship off the map. One more stop.",
    "A whirlpool spins the ship the wrong way. One more stop.",
    "A sandbar blocks the channel; the long way around adds one more stop.",
    "Sharks circle the ship, so it takes the long way. One more stop.",
    "A wave washes the map overboard, and the crew gets lost. One more stop.",
    "Barnacles slow the ship to a crawl. One more stop.",
    "The ship sails in a circle. Oops! One more stop.",
    "A sea witch's fog makes the crew forget the way. One more stop.",
    "Rocks ahead! Swerving around them adds one more stop.",
]
# A lucky route: one problem fewer.
LUCKIES = [
    "Smooth sailing! A warm current carries you past {place} and on ahead. You skip a problem!",
    "Dolphins race alongside and pull the ship ahead. You skip a problem!",
    "{mate} spots a secret shortcut near {place}. You arrive early and skip a problem!",
    "The wind turns perfect and the sails fill. You fly past {place} and skip a problem!",
    "A friendly whale gives the ship a ride on her back. You skip a problem!",
    "A message in a bottle has a shortcut drawn on it. You skip a problem!",
    "A rainbow points the way, and it's a shortcut! You skip a problem!",
    "Flying fish lead the ship through a hidden channel. You skip a problem!",
    "The tide rises just right and the ship floats over the sandbars. You skip a problem!",
    "A kind lighthouse keeper flashes a signal: a faster route! You skip a problem!",
    "{boss}'s scouts take a wrong turn and leave a clear path. You skip a problem!",
    "A sea turtle shows {mate} an underwater tunnel. You skip a problem!",
    "Seagulls carry a rope and tow the ship ahead. You skip a problem!",
    "A mermaid trades a magic shell that calls up a fast wind. You skip a problem!",
    "You find a hidden current that sweeps right past {place}. You skip a problem!",
]
CHEERS = ["Nice! The crew cheers and the ship sails on.", "That did it! Onward!",
          "{mate} gives a thumbs up. Full speed ahead!", "Perfect! The way is clear."]
BOSS_HITS = ["Direct hit! {boss} wobbles.", "Bonk! {boss} stumbles backwards.", "Ka-boom! {boss} spins around, dizzy."]
WEATHER = ["The sun is bright and the sea is calm.", "Clouds race across a windy sky.",
           "A pink sunrise lights up the water.", "Stars are still out as the ship leaves."]
PORTS = ["Pebble Port", "Saltbread Harbor", "Kettle Bay", "Driftwood Dock"]
TREASURES = ["the Golden Compass", "the Crown of Tides", "the Star Pearl", "the Sunstone Chest"]
ISLANDS = ["Skull Rock Isle", "Ember Isle", "Starfall Island", "Mistwood Atoll"]
DIRECTIONS = ["north", "south", "east", "west"]

STOPS = 12        # stops before the island; with the boss's hits that's the game's 15 problems
BOSS_HP = 3
BOSS_MAX_HP = 5   # each miss in the boss fight adds a hit, up to this many
LUCKY = 0.1

# Separate generator so the story never disturbs the problem generators' random numbers.
story_random = random.Random()


def _fill(text: str, voyage: dict, place: str = "") -> str:
    return text.format(captain=CREW[voyage["captain"]][1], mate=CREW[voyage["mate"]][1],
                       friend=CREW[voyage["friend"]][1], boss=VILLAINS[voyage["boss"]][0], port=voyage["port"],
                       treasure=voyage["treasure"], island=voyage["island"], place=place)


def _sentence(text: str) -> str:
    return text[0].upper() + text[1:]


def new_voyage(captain: str, rng=story_random) -> dict:
    """A fresh voyage, waiting for the first route choice."""
    captain = captain if captain in CREW else DEFAULT_CAPTAIN
    mate, friend = rng.sample([c for c in CREW if c != captain], 2)
    places = list(range(len(PLACES)))
    rng.shuffle(places)
    voyage = dict(captain=captain, mate=mate, friend=friend, boss=rng.randrange(len(VILLAINS)),
                  quest=rng.randrange(len(QUESTS)), port=rng.choice(PORTS), treasure=rng.choice(TREASURES),
                  island=rng.choice(ISLANDS), pos=0, length=STOPS, detours=0, lucky=0, boss_hp=BOSS_HP, misses=0,
                  twisted=False, places=places, paths=None, phase="choose", won=None, tale="")
    voyage["tale"] = f"{rng.choice(WEATHER)} {_sentence(_fill(QUESTS[voyage['quest']]['intro'], voyage))}"
    _offer_routes(voyage, rng)
    return voyage


def _offer_routes(voyage: dict, rng):
    """Two routes to pick from, or the boss once the ship reaches the island. Adds to the tale."""
    quest = QUESTS[voyage["quest"]]
    if voyage["pos"] >= voyage["length"]:
        voyage["phase"], voyage["paths"], voyage["misses"] = "boss", None, 0
        voyage["tale"] += f" {_sentence(_fill(quest['arrive'], voyage))} {voyage['boss_hp']} hits to win!"
        return
    if not voyage["twisted"] and voyage["pos"] >= voyage["length"] / 2:
        voyage["twisted"] = True
        voyage["tale"] += f" {_sentence(_fill(quest['twist'], voyage))}"
    if not voyage["places"]:
        voyage["places"] = rng.sample(range(len(PLACES)), len(PLACES))
    voyage["paths"] = [{"dir": d, "place": voyage["places"].pop(), "lucky": rng.random() < LUCKY}
                       for d in rng.sample(DIRECTIONS, 2)]
    voyage["phase"] = "choose"


def route_label(path: dict) -> str:
    return f"Sail {path['dir']} toward {PLACES[path['place']][0]}"


def choose(voyage: dict, index: int, rng=story_random) -> bool:
    """Sail the chosen route. Returns True when a problem comes next (trouble, or the boss)."""
    path = voyage["paths"][index]
    name, sight, own_trouble = PLACES[path["place"]]
    sail = f"You sail {path['dir']} toward {name}. {sight}"
    if path["lucky"]:
        voyage["pos"] += 1
        voyage["lucky"] += 1
        voyage["tale"] = f"{sail} {_fill(rng.choice(LUCKIES), voyage, name)}"
        _offer_routes(voyage, rng)
        return voyage["phase"] != "choose"
    # Half the time it's this place's own trouble; otherwise anything from the big list.
    trouble = own_trouble if rng.random() < 0.5 else rng.choice(TROUBLES)
    voyage["tale"] = f"{sail} {_fill(trouble, voyage, name)}"
    voyage["phase"], voyage["paths"], voyage["misses"] = "solve", None, 0
    return True


def solved(voyage: dict, rng=story_random):
    """A whole problem answered right: the ship sails on, or the boss takes a hit."""
    voyage["misses"] = 0
    if voyage["phase"] == "boss":
        voyage["boss_hp"] -= 1
        if voyage["boss_hp"] <= 0:
            voyage["phase"], voyage["won"] = "done", True
            voyage["tale"] = _sentence(_fill(QUESTS[voyage["quest"]]["win"], voyage))
        else:
            left = voyage["boss_hp"]
            voyage["tale"] = f"{_fill(rng.choice(BOSS_HITS), voyage)} {left} more hit{'s' if left > 1 else ''}!"
        return
    voyage["pos"] += 1
    voyage["tale"] = _fill(rng.choice(CHEERS), voyage)
    _offer_routes(voyage, rng)


def missed(voyage: dict, rng=story_random):
    """A wrong answer: the same problem stays, the trouble gets worse, and the voyage gets longer."""
    worse = _fill(rng.choice(ESCALATE[min(voyage["misses"], len(ESCALATE) - 1)]), voyage)
    voyage["misses"] += 1
    if voyage["phase"] == "boss":
        voyage["boss_hp"] = min(BOSS_MAX_HP, voyage["boss_hp"] + 1)
        voyage["tale"] = f"{VILLAINS[voyage['boss']][0]} dodges and grows stronger: one more hit needed! {worse}"
    else:
        voyage["length"] += 1
        voyage["detours"] += 1
        voyage["tale"] = f"{worse} {_fill(rng.choice(DETOURS), voyage)}"


def lost(voyage: dict):
    voyage["phase"], voyage["won"] = "done", False
    voyage["tale"] = f"Out of hearts. {_sentence(_fill(QUESTS[voyage['quest']]['lose'], voyage))}"


def problems_left(voyage: dict) -> int:
    """At least this many more problems: stops still to sail, then the boss's hits."""
    return max(0, voyage["length"] - voyage["pos"]) + voyage["boss_hp"] if voyage["phase"] != "done" else 0


def boss_name(voyage: dict) -> str:
    return VILLAINS[voyage["boss"]][0]


# ---------- PICTURES ----------
def _island(x, y):
    return (f'<ellipse cx="{x}" cy="{y + 14}" rx="46" ry="14" fill="#2b8fbf" opacity=".6"/>'
            f'<ellipse cx="{x}" cy="{y + 6}" rx="38" ry="14" fill="#f4d58d"/>'
            f'<path d="M{x - 4} {y + 4} Q{x - 2} {y - 22} {x + 6} {y - 34}" stroke="#7a4b24" stroke-width="4" fill="none"/>'
            f'<path d="M{x + 6} {y - 34} q-22 -2 -26 10 q14 -12 26 -10 q-6 -20 -24 -18 q18 2 24 18 q10 -20 26 -14 '
            f'q-18 0 -26 14 q20 -4 26 10 q-12 -10 -26 -10 Z" fill="#2f8a57"/>')


def _ship(x, y, captain, scale=1.0):
    return (f'<g transform="translate({x - 34 * scale:.1f} {y:.1f}) scale({scale})">'
            '<path d="M0 46 H68 L58 66 H10 Z" fill="#7a4b24"/><rect x="32" y="4" width="4" height="44" fill="#5a3518"/>'
            '<path d="M36 8 Q58 22 36 40 Z" fill="#fff8ec"/><circle cx="44" cy="24" r="5" fill="#e8641c"/></g>'
            f'<g transform="translate({x - 30 * scale:.1f} {y - 10 * scale:.1f}) scale({0.3 * scale})">{crew_art(captain)}</g>')


def voyage_svg(voyage: dict) -> str:
    """The sea from port to the island: a dot per stop (detours in red), the ship, and the boss waiting."""
    width, left, right = 600, 40, 500
    step = (right - left) / max(voyage["length"], 1)
    parts = [f'<svg viewBox="0 0 {width} 170" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
             f'<title>{voyage["length"] - min(voyage["pos"], voyage["length"])} stops to {voyage["island"]}</title>',
             f'<rect width="{width}" height="170" rx="16" fill="#0f6fa8"/>',
             '<g stroke="#ffffff30" stroke-width="2" fill="none">'
             + "".join(f'<path d="M{(i * 97) % 540} {20 + i * 26} q15 -8 30 0 t30 0"/>' for i in range(6)) + '</g>']
    for i in range(voyage["length"]):
        color = "#f4d58d" if i < voyage["pos"] else "#ff6b6b" if i >= STOPS else "#ffffff66"
        parts.append(f'<circle cx="{left + i * step:.1f}" cy="124" r="5" fill="{color}"/>')
    parts.append(_island(right + 46, 112))
    if voyage["phase"] != "done" or not voyage["won"]:
        parts.append(f'<g transform="translate({right + 20} 2) scale(.55)">{VILLAINS[voyage["boss"]][2]}</g>')
    parts.append(_ship(left + min(voyage["pos"], voyage["length"]) * step, 66, voyage["captain"]))
    parts.append("</svg>")
    return "".join(parts)


def treasure_route_svg(wins: int, goal: int, captain: str, caption: str) -> str:
    """Wins toward a treat: island to island, with the treasure chest at the end."""
    width, height = 440, 140
    stops = [(34 + i * (360 / goal), 92 - 22 * ((i % 2) * 2 - 1) * (0.6 if i % 3 else 1)) for i in range(goal + 1)]
    parts = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
             f'<title>{caption}</title>',
             f'<rect width="{width}" height="{height}" rx="16" fill="#0f6fa8"/>',
             '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in stops) +
             '" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>']
    for i, (x, y) in enumerate(stops[:-1]):
        parts.append(f'<ellipse cx="{x:.0f}" cy="{y + 4:.0f}" rx="16" ry="6" fill="{"#f4d58d" if i <= wins else "#cde7f5"}"/>')
    tx, ty = stops[-1]
    parts += [f'<ellipse cx="{tx:.0f}" cy="{ty + 6:.0f}" rx="24" ry="8" fill="#f4d58d"/>',
              f'<g transform="translate({tx - 14:.0f} {ty - 18:.0f}) scale(.65)"><rect x="0" y="14" width="44" height="26" rx="4" '
              'fill="#8b5a2b" stroke="#5a3518" stroke-width="3"/><path d="M0 18 Q22 -6 44 18 Z" fill="#a0703e" '
              'stroke="#5a3518" stroke-width="3"/><rect x="18" y="18" width="8" height="10" fill="#f6c945"/></g>']
    hx, hy = stops[min(wins, goal)]
    parts += [f'<g transform="translate({hx - 15:.0f} {hy - 38:.0f}) scale(.26)">{crew_art(captain)}</g>',
              f'<text x="{width / 2:.0f}" y="{height - 10}" font-size="15" font-weight="bold" text-anchor="middle" '
              f'font-family="sans-serif" fill="#fff">{caption}</text>', "</svg>"]
    return "".join(parts)
