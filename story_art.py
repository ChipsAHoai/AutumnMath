"""Drawing pieces shared by every story theme: a chibi person built from a look dict, villain eyes, and the frame.

Characters are drawn as SVG in a 120 x 160 box, standing at y = 150.
"""

SKIN = {"light": "#ffd9b8", "tan": "#e9b48a", "brown": "#b97a4e", "dark": "#7a4a2a"}

HAIR = {
    "spiky": lambda c: f'<path d="M28 60 L24 40 L36 46 L36 26 L48 38 L56 20 L64 36 L76 22 L80 40 L94 34 L90 52 L96 62 Q80 44 60 46 Q40 44 28 60 Z" fill="{c}"/>',
    "bob": lambda c: f'<path d="M26 78 Q22 34 60 30 Q98 34 94 78 L86 78 Q86 54 74 46 Q64 56 40 52 Q34 60 34 78 Z" fill="{c}"/>',
    "swoop": lambda c: f'<path d="M28 64 Q26 30 62 28 Q96 30 92 60 Q78 40 58 50 Q46 54 28 64 Z" fill="{c}"/>',
    "buzz": lambda c: f'<path d="M30 56 Q32 30 60 30 Q88 30 90 56 Q78 44 60 44 Q42 44 30 56 Z" fill="{c}"/>',
    "tuft": lambda c: f'<path d="M50 34 Q56 14 66 22 Q62 26 64 34 Z" fill="{c}"/>',
    "buns": lambda c: (f'<circle cx="32" cy="36" r="12" fill="{c}"/><circle cx="88" cy="36" r="12" fill="{c}"/>'
                       f'<path d="M28 62 Q26 30 60 30 Q94 30 92 62 Q80 44 60 46 Q40 44 28 62 Z" fill="{c}"/>'),
    # A rainbow mane: pink bangs with yellow and blue streaks.
    "mane": lambda c: (f'<path d="M28 64 Q24 30 60 28 Q96 30 92 64 Q84 42 66 46 Q58 36 46 48 Q36 50 28 64 Z" fill="{c}"/>'
                       '<path d="M36 46 Q48 34 62 36" stroke="#ffd54f" stroke-width="4" fill="none" stroke-linecap="round"/>'
                       '<path d="M66 40 Q80 36 88 50" stroke="#7fd3ff" stroke-width="4" fill="none" stroke-linecap="round"/>'),
    # Anime bangs: pointed strands across the forehead (worn with "long" for long hair down the back).
    "bangs": lambda c: f'<path d="M28 64 Q26 30 60 28 Q94 30 92 64 L87 52 L81 62 L74 48 L66 60 L60 47 L53 60 L46 48 L39 62 L33 52 Z" fill="{c}"/>',
}


def _long_hair_back(c):
    """Long hair behind the head and shoulders, down to the waist."""
    return f'<path d="M24 66 Q20 30 60 26 Q100 30 96 66 Q100 100 92 124 Q76 130 60 128 Q44 130 28 124 Q20 100 24 66 Z" fill="{c}"/>'


def _long_hair_front(c):
    """Locks of long hair framing the face and falling over the shoulders."""
    return (f'<path d="M30 56 Q24 84 32 110 Q36 120 42 122 Q36 100 38 78 Q38 64 36 56 Z" fill="{c}"/>'
            f'<path d="M90 56 Q96 84 88 110 Q84 120 78 122 Q84 100 82 78 Q82 64 84 56 Z" fill="{c}"/>')


def beanie(c, poms=(), brim=None):
    """A knit beanie with a ribbed brim and little colored pom-poms (a list of colors)."""
    brim = brim or c
    spots = [(44, 32), (60, 26), (76, 32), (36, 44), (52, 40), (68, 40), (84, 44)]
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="4.2" fill="{poms[i % len(poms)]}"/>'
                   f'<circle cx="{x - 1.2}" cy="{y - 1.4}" r="1.3" fill="#fff" opacity=".5"/>'
                   for i, (x, y) in enumerate(spots)) if poms else ""
    knit = "".join(f'<path d="M{x} {y0} q3 4 0 8 q-3 4 0 8" stroke="#000" stroke-opacity=".12" stroke-width="1.5" fill="none"/>'
                   for x, y0 in ((40, 28), (52, 22), (68, 22), (80, 28)))
    ribs = "".join(f'<path d="M{x} 50 V60" stroke="#000" stroke-opacity=".15" stroke-width="1.6"/>' for x in range(32, 92, 6))
    return (f'<path d="M26 56 Q24 18 60 16 Q96 18 94 56 Z" fill="{c}"/>{knit}'
            f'<path d="M25 50 Q60 42 95 50 L96 60 Q60 52 24 60 Z" fill="{brim}"/>{ribs}{dots}')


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
    # Space: a glass bubble helmet with a shine, and a collar ring.
    "helmet": lambda c: (f'<path d="M30 98 Q60 108 90 98" stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                         '<circle cx="60" cy="60" r="44" fill="#bfe9ff" fill-opacity=".22" stroke="#e8f6ff" stroke-width="3"/>'
                         '<path d="M30 46 Q36 26 54 20" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'),
    "antennae": lambda c: ('<path d="M48 34 Q42 16 34 10 M72 34 Q78 16 86 10" stroke="#3b5d38" stroke-width="3" fill="none"/>'
                           f'<circle cx="34" cy="10" r="6" fill="{c}"/><circle cx="86" cy="10" r="6" fill="{c}"/>'
                           '<circle cx="32" cy="8" r="2" fill="#fff"/><circle cx="84" cy="8" r="2" fill="#fff"/>'),
    "horn": lambda c: (f'<path d="M53 36 L60 0 L67 36 Z" fill="{c}" stroke="#e0a800" stroke-width="1.5"/>'
                       '<path d="M55 28 L65 24 M56 19 L63 16 M58 10 L62 8" stroke="#e0a800" stroke-width="2"/>'),
    "beanie": lambda c: beanie(c),
    "headset": lambda c: ('<path d="M28 62 Q28 26 60 26 Q92 26 92 62" stroke="#33415c" stroke-width="5" fill="none"/>'
                          f'<rect x="21" y="56" width="11" height="18" rx="5" fill="{c}"/>'
                          f'<rect x="88" y="56" width="11" height="18" rx="5" fill="{c}"/>'
                          '<path d="M27 72 Q28 90 42 90" stroke="#33415c" stroke-width="2.5" fill="none"/>'
                          '<circle cx="43" cy="90" r="3.5" fill="#33415c"/>'),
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
    # Space props
    "star_wand": ('<path d="M93 120 L104 90" stroke="#c9b6ff" stroke-width="4" stroke-linecap="round"/>'
                  '<path d="M105 74 L108 83 L117 83 L110 89 L113 98 L105 92 L97 98 L100 89 L93 83 L102 83 Z" fill="#ffd54f" stroke="#e0a800" stroke-width="1.5"/>'
                  '<circle cx="105" cy="87" r="16" fill="#ffd54f" opacity=".2"/>'),
    "joystick": ('<rect x="84" y="124" width="20" height="10" rx="3" fill="#33415c"/>'
                 '<path d="M94 124 V108" stroke="#33415c" stroke-width="4"/><circle cx="94" cy="106" r="6" fill="#ff5a5a"/>'),
    "starmap": ('<rect x="86" y="96" width="24" height="34" rx="4" fill="#1d2a6b" stroke="#7fd3ff" stroke-width="2"/>'
                '<g fill="#fff"><circle cx="93" cy="104" r="1.6"/><circle cx="103" cy="110" r="1.6"/><circle cx="95" cy="120" r="1.6"/></g>'
                '<path d="M93 104 L103 110 L95 120" stroke="#7fd3ff" stroke-width="1" fill="none"/>'),
    "scanner": ('<rect x="86" y="104" width="18" height="28" rx="4" fill="#4b5563"/>'
                '<rect x="89" y="108" width="12" height="10" rx="2" fill="#7dff8a"/>'
                '<path d="M90 113 h3 l2 -3 l2 6 l2 -3 h2" stroke="#1b5e20" stroke-width="1.2" fill="none"/>'
                '<circle cx="95" cy="125" r="3" fill="#ff5a5a"/>'),
    "radio": ('<rect x="86" y="104" width="16" height="28" rx="4" fill="#ff8fc8"/><path d="M98 104 V90" stroke="#555" stroke-width="3"/>'
              '<circle cx="98" cy="88" r="3" fill="#ffd54f"/><rect x="89" y="110" width="10" height="7" rx="2" fill="#fff"/>'),
    # Hero powers, glowing above the raised hand.
    "leaf_storm": ('<path d="M94 116 Q118 104 106 84 Q96 70 112 62" stroke="#fde68a" stroke-width="2.5" fill="none" '
                   'stroke-linecap="round" opacity=".8"/>'
                   '<path d="M90 110 Q108 96 98 80" stroke="#fdba74" stroke-width="2" fill="none" stroke-linecap="round" opacity=".7"/>'
                   + "".join(f'<g transform="translate({x} {y}) rotate({r})"><path d="M0 -7 Q6 0 0 7 Q-6 0 0 -7 Z" fill="{c}"/>'
                             f'<path d="M0 -6 V6" stroke="#7c2d12" stroke-width=".8"/></g>'
                             for x, y, r, c in ((108, 100, 30, "#f59e0b"), (100, 86, -40, "#ea580c"), (114, 76, 60, "#facc15"),
                                                (104, 64, -10, "#dc2626"), (116, 92, 100, "#fb923c"), (96, 74, 20, "#fbbf24")))),
    "twinkle_frost": ('<circle cx="104" cy="88" r="20" fill="#bae6fd" opacity=".25"/>'
                      '<g stroke="#e0f2fe" stroke-width="3" stroke-linecap="round">'
                      + "".join(f'<path d="M104 88 L{104 + 13 * dx:.1f} {88 + 13 * dy:.1f}"/>'
                                for dx, dy in ((0, -1), (0.87, -0.5), (0.87, 0.5), (0, 1), (-0.87, 0.5), (-0.87, -0.5))) +
                      '</g><g stroke="#7dd3fc" stroke-width="1.6" stroke-linecap="round">'
                      + "".join(f'<path d="M{104 + 8 * dx:.1f} {88 + 8 * dy:.1f} l{4 * ex:.1f} {4 * ey:.1f}"/>'
                                for (dx, dy), (ex, ey) in (((0, -1), (-0.7, -0.7)), ((0, -1), (0.7, -0.7)),
                                                           ((0, 1), (-0.7, 0.7)), ((0, 1), (0.7, 0.7)))) +
                      '</g><circle cx="104" cy="88" r="3.5" fill="#fff"/>'
                      '<path d="M86 66 l2 5 l5 2 l-5 2 l-2 5 l-2 -5 l-5 -2 l5 -2 Z" fill="#fef9c3"/>'
                      '<path d="M116 108 l1.5 3.5 l3.5 1.5 l-3.5 1.5 l-1.5 3.5 l-1.5 -3.5 l-3.5 -1.5 l3.5 -1.5 Z" fill="#fef9c3"/>'),
}

EARS = {
    "cat": lambda c: (f'<path d="M30 46 L36 14 L52 34 Z M90 46 L84 14 L68 34 Z" fill="{c}"/>'
                      '<path d="M36 38 L38 22 L46 34 Z M84 38 L82 22 L74 34 Z" fill="#ffd2dc"/>'),
    "bunny": lambda c: (f'<ellipse cx="44" cy="16" rx="9" ry="26" fill="{c}" transform="rotate(-12 44 16)"/>'
                        f'<ellipse cx="76" cy="16" rx="9" ry="26" fill="{c}" transform="rotate(12 76 16)"/>'
                        '<ellipse cx="44" cy="18" rx="4" ry="18" fill="#ffc2d6" transform="rotate(-12 44 18)"/>'
                        '<ellipse cx="76" cy="18" rx="4" ry="18" fill="#ffc2d6" transform="rotate(12 76 18)"/>'),
    "pony": lambda c: (f'<path d="M30 50 Q22 22 44 32 Z M90 50 Q98 22 76 32 Z" fill="{c}"/>'
                       '<path d="M32 44 Q28 30 40 34 Z M88 44 Q92 30 80 34 Z" fill="#ffd2dc"/>'),
}


def _ao_dai(silk, trim, pants, shoes, motif=None):
    """A Vietnamese áo dài: a fitted silk tunic with a mandarin collar and long front and back panels,
    slit at the sides above the waist, over wide silk pants. motif: "leaves" or "snowflakes" on the silk."""
    pattern = ""
    if motif == "leaves":
        pattern = "".join(f'<g transform="translate({x} {y}) rotate({r})"><path d="M0 -4 Q3.5 0 0 4 Q-3.5 0 0 -4 Z" '
                          f'fill="{c}"/></g>' for x, y, r, c in
                          ((50, 104, 30, "#c2410c"), (68, 110, -30, "#b91c1c"), (54, 126, 60, "#c2410c"),
                           (66, 134, -20, "#b91c1c"), (58, 116, 10, "#ea580c"), (62, 140, 40, "#c2410c")))
    elif motif == "snowflakes":
        pattern = "".join(f'<g stroke="#fff" stroke-width="1.2" stroke-linecap="round" opacity=".9">'
                          f'<path d="M{x - 3.5} {y} h7 M{x - 1.8} {y - 3} l3.6 6 M{x + 1.8} {y - 3} l-3.6 6"/></g>'
                          for x, y in ((50, 104), (68, 110), (55, 126), (65, 134), (60, 116), (58, 140)))
    return (f'<path d="M42 110 Q38 132 36 147 Q60 150 84 147 Q82 132 78 110 Z" fill="{silk}" opacity=".85"/>'  # back panel
            f'<path d="M47 116 L40 147 L58 147 L60 128 L62 147 L80 147 L73 116 Z" fill="{pants}"/>'  # wide pants
            f'<path d="M60 128 V146" stroke="#000" stroke-opacity=".08" stroke-width="2"/>'
            f'<ellipse cx="49" cy="148" rx="8" ry="3.5" fill="{shoes}"/><ellipse cx="71" cy="148" rx="8" ry="3.5" fill="{shoes}"/>'
            f'<path d="M42 96 Q60 89 78 96 L76 116 L72 117 L76 143 Q60 147 44 143 L48 117 L44 116 Z" fill="{silk}"/>'  # tunic
            f'<path d="M48 117 L44 143 M72 117 L76 143" stroke="{trim}" stroke-opacity=".35" stroke-width="1.2"/>'
            f'<path d="M60 97 Q68 98 76 104" stroke="{trim}" stroke-width="1.6" fill="none"/>'  # the side closure
            f'<circle cx="66" cy="99" r="1.2" fill="{trim}"/><circle cx="71" cy="101" r="1.2" fill="{trim}"/>'
            f'<rect x="52" y="89" width="16" height="8" rx="2.5" fill="{silk}" stroke="{trim}" stroke-width="1.5"/>'  # collar
            + pattern)


def person_art(o) -> str:
    """One chibi character from a look dict (or a ready-drawn SVG string), in the 120 x 160 box."""
    if isinstance(o, str):
        return o
    s = SKIN.get(o["skin"], o["skin"])
    out = ['<ellipse cx="60" cy="152" rx="30" ry="5" fill="rgba(0,0,0,.18)"/>']
    if o.get("cape"):  # a hero's cape, behind everything
        out.append(f'<path d="M42 96 Q20 124 22 150 Q40 144 60 148 Q80 144 98 150 Q100 124 78 96 Z" fill="{o["cape"]}"/>'
                   '<path d="M42 96 Q28 122 30 146" stroke="#000" stroke-opacity=".12" stroke-width="3" fill="none"/>')
    if o.get("cut") == "long":
        out.append(_long_hair_back(o["hair"]))
    if o.get("tail"):
        out.append(f'<path d="M76 128 Q112 120 104 92 Q100 112 80 116 Z" fill="{o["tail"]}"/>'
                   f'<path d="M104 92 Q100 104 94 108 Q104 104 104 92 Z" fill="{o.get("tail_tip", "#fff")}"/>')
    if o.get("hair_back"):
        out.append(f'<ellipse cx="60" cy="68" rx="38" ry="40" fill="{o["hair"]}"/>')
    if o.get("ears"):
        out.append(EARS[o.get("ear_style", "cat")](o["ears"]))
    pants, shirt = o["pants"], o["shirt"]
    if o.get("outfit") == "aodai":
        out += [_ao_dai(shirt, o.get("trim", "#000"), pants, o.get("boots", "#3b2a1c"), o.get("motif"))]
    else:
        out += [f'<rect x="47" y="118" width="11" height="28" rx="5" fill="{pants}"/>'
                f'<rect x="62" y="118" width="11" height="28" rx="5" fill="{pants}"/>',
                f'<ellipse cx="51" cy="147" rx="9" ry="5" fill="{o.get("boots", "#3b2a1c")}"/>'
                f'<ellipse cx="69" cy="147" rx="9" ry="5" fill="{o.get("boots", "#3b2a1c")}"/>',
                f'<path d="M40 98 Q60 88 80 98 L84 126 Q60 132 36 126 Z" fill="{shirt}"/>']
    out += ["" if o.get("belt") is False else
            f'<path d="M38 116 L82 116 L83 122 L37 122 Z" fill="{o.get("belt", "#3b2a1c")}"/>'
            f'<rect x="56" y="115" width="8" height="8" rx="1" fill="{o.get("buckle", "#f6c945")}"/>',
            f'<path d="M41 100 Q30 108 30 122" stroke="{shirt}" stroke-width="10" stroke-linecap="round" fill="none"/>'
            f'<circle cx="30" cy="124" r="5" fill="{s}"/>',
            f'<path d="M79 100 Q90 106 92 116" stroke="{shirt}" stroke-width="10" stroke-linecap="round" fill="none"/>']
    if o.get("collar"):  # the sweater peeking out at the neck of a coat
        out.append(f'<path d="M50 95 Q60 104 70 95 L66 108 Q60 112 54 108 Z" fill="{o["collar"]}"/>')
    if o.get("coat") == "herringbone":
        out.append('<g stroke="#fff" stroke-opacity=".28" stroke-width="1.2" fill="none">'
                   + "".join(f'<path d="M{x} {y} l3 -3 l3 3 l3 -3 l3 3"/>' for y in (104, 110, 116, 122) for x in (42, 56, 68)) +
                   '</g>')
    elif o.get("coat") == "fluffy":
        out.append('<g fill="#fff" opacity=".55">'
                   + "".join(f'<circle cx="{x}" cy="{y}" r="2.2"/>' for x, y in
                             ((46, 104), (54, 110), (44, 118), (74, 104), (66, 112), (76, 120), (50, 124), (70, 124))) +
                   '</g>')
    if o.get("buttons"):
        out.append("".join(f'<circle cx="60" cy="{y}" r="2.4" fill="{o["buttons"]}"/>' for y in (108, 116, 124)))
    if o.get("vest"):
        out.append(f'<path d="M44 96 L54 128 L40 126 Z M76 96 L66 128 L80 126 Z" fill="{o["vest"]}"/>')
    if o.get("badge"):  # a star on the chest of a space suit
        out.append(f'<path d="M50 100 L52 105 L57 105 L53 108 L55 113 L50 110 L45 113 L47 108 L43 105 L48 105 Z" fill="{o["badge"]}"/>')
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
    if o.get("cut") == "long":
        out.append(_long_hair_front(o["hair"]) + HAIR["bangs"](o["hair"]))
    elif o.get("cut"):
        out.append(HAIR[o["cut"]](o["hair"]))
    if o.get("hat") == "beanie":
        out.append(beanie(o["hat_color"], o.get("poms", ()), o.get("brim")))
    elif o.get("hat"):
        out.append(HATS[o["hat"]](o["hat_color"]))
    return "".join(out)


# ---------- VILLAIN PIECES ----------
def angry_eyes(y=66, a=48, b=72, c="#ffeb3b"):
    return (f'<path d="M{a - 8} {y - 10} L{a + 6} {y - 5} M{b + 8} {y - 10} L{b - 6} {y - 5}" stroke="#1b1b2b" stroke-width="3.5" stroke-linecap="round"/>'
            f'<ellipse cx="{a}" cy="{y}" rx="5" ry="4" fill="{c}"/><ellipse cx="{b}" cy="{y}" rx="5" ry="4" fill="{c}"/>'
            f'<circle cx="{a}" cy="{y}" r="2" fill="#1b1b2b"/><circle cx="{b}" cy="{y}" r="2" fill="#1b1b2b"/>')


SHADOW = '<ellipse cx="60" cy="152" rx="34" ry="5" fill="rgba(0,0,0,.2)"/>'


def figure_svg(art: str, height: int, label: str = "") -> str:
    """A crew member or villain as a standalone picture `height` pixels tall."""
    title = f"<title>{label}</title>" if label else ""
    return (f'<svg viewBox="0 0 120 160" width="{height * 3 // 4}" height="{height}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img">{title}{art}</svg>')
