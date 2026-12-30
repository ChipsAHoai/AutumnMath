"""Picture hints: SVG drawings that show what a problem means without giving away the answer.

Colors and fonts match the Learn pages in learn/: orange and purple for the two numbers, yellow for
the part being asked about, red for anything that comes off.
"""
import re
import textwrap
from collections import Counter
from fractions import Fraction
from math import ceil, gcd
from xml.sax.saxutils import escape

from . import balance

INK, MUTED, LINE, PAPER = "#1b2737", "#5b6a7e", "#cfd9e6", "#f8fafd"
MARK, ORANGE, PURPLE = "#ffc83d", "#e8761f", "#7650d0"
COOL, GOOD, BAD, BAD_SOFT = "#1d6a86", "#2f8a57", "#c8394d", "#fbe3e7"
ROW_COLORS = (ORANGE, PURPLE)
ROD_COLOR, CUBE_COLOR, CROSS_COLOR = "#3b82c4", GOOD, BAD
PRIME_COLORS = {2: "#3b82c4", 3: "#2f8a57", 5: "#d9681a", 7: "#b0438a"}
OTHER_PRIME_COLOR = "#6b7787"
BODY_FONT = "font-family=\"'Atkinson Hyperlegible', 'Segoe UI', sans-serif\""
DISPLAY_FONT = "font-family=\"'Baloo 2', 'Trebuchet MS', sans-serif\" font-weight=\"800\""


def _svg(width, height, parts):
    return "".join([
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{PAPER}" stroke="{LINE}" stroke-width="2" />',
        *parts,
        "</svg>",
    ])


FRACTION = re.compile(r"(\d+|x)/(\d+|x)")  # x too, for proportions like 5/x


def _text(x, y, text, size=16, anchor="middle", fill=INK, bold=False, display=False, extra=""):
    text = str(text)
    if FRACTION.search(text):
        return _text_with_fractions(x, y, text, size, anchor, fill, bold, display, extra)
    font = DISPLAY_FONT if display else BODY_FONT + (' font-weight="700"' if bold else "")
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {font} {extra}>'
            f'{escape(text)}</text>')


FIGURE_SPACE = " "  # as wide as a digit


def _text_with_fractions(x, y, text, size, anchor, fill, bold, display, extra):
    """One <text> where each fraction like 5/6 is drawn as 5 over a bar over 6: the top is raised and
    underlined, then the bottom steps back under it. Digits share one width, so only digits are measured."""
    small = size * 0.78
    raise_by = size * 0.42
    out, last = [], 0
    for match in FRACTION.finditer(text):
        before = escape(text[last:match.start()])
        # After a fraction the line is still down at the bottom number; step back up to the baseline.
        out.append(f'<tspan dx="2" dy="{-raise_by:.1f}">{before}</tspan>' if last else before)
        num, den = match.groups()
        width = max(len(num), len(den))
        pad = lambda s: FIGURE_SPACE * ((width - len(s)) // 2) + s + FIGURE_SPACE * ((width - len(s) + 1) // 2)
        out.append(f'<tspan dx="2" dy="{-raise_by:.1f}" font-size="{small:.1f}" text-decoration="underline">{pad(num)}</tspan>'
                   f'<tspan dx="{-width * small * 0.58:.1f}" dy="{2 * raise_by:.1f}" font-size="{small:.1f}">{pad(den)}</tspan>')
        last = match.end()
    out.append(f'<tspan dx="2" dy="{-raise_by:.1f}">{escape(text[last:])}</tspan>')
    font = DISPLAY_FONT if display else BODY_FONT + (' font-weight="700"' if bold else "")
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {font} {extra} '
            f'xml:space="preserve" style="font-variant-numeric: tabular-nums">{"".join(out)}</text>')


def _captions(lines, top, width, size=15, chars=68, fill=INK):
    """Centered caption lines, wrapped to fit; returns (parts, bottom y). Lines with stacked fractions get more room."""
    parts, y = [], top
    for line in lines:
        for piece in textwrap.wrap(line, chars) or [""]:
            tall = bool(FRACTION.search(piece))
            y += 6 if tall else 0
            parts.append(_text(width / 2, y, piece, size=size, fill=fill))
            y += size + 8 + (8 if tall else 0)
    return parts, y


def _cross(x, y, w, h):
    return (f'<line x1="{x - 2}" y1="{y - 2}" x2="{x + w + 2}" y2="{y + h + 2}" stroke="{CROSS_COLOR}" stroke-width="3" />'
            f'<line x1="{x + w + 2}" y1="{y - 2}" x2="{x - 2}" y2="{y + h + 2}" stroke="{CROSS_COLOR}" stroke-width="3" />')


# ---------- MULTIPLICATION: DOT GRID, THEN THE TABLE'S TRICK ----------
# (what to say, rows in each part, whether the last row is taken away)
TIMES_TRICKS = {
    3: ("Split it: 2 rows, plus 1 more row.", [2, 1], False),
    4: ("Double, then double again: 2 rows and 2 rows.", [2, 2], False),
    5: ("5 rows is half of 10 rows.", [5], False),
    6: ("5 rows, plus 1 more row.", [5, 1], False),
    7: ("5 rows, plus 2 more rows.", [5, 2], False),
    8: ("Double the 4s: 4 rows and 4 rows.", [4, 4], False),
    9: ("10 rows, then take 1 row away.", [10], True),
    10: ("10 rows: put a 0 on the end.", [10], False),
    11: ("10 rows, plus 1 more row.", [10, 1], False),
    12: ("10 rows, plus 2 more rows.", [10, 2], False),
}


def times_trick(a: int, b: int):
    """(rows, cols) where the rows are a table with a trick, or None for tiny facts like 2 × 2."""
    for rows, cols in ((a, b), (b, a)):
        if rows in TIMES_TRICKS:
            return rows, cols
    return None


def split_times_svg(a: int, b: int, step: int = 1) -> str:
    """For 8 × 65: a rectangle a tall and b wide, cut into tens and ones (8 × 60 and 8 × 5).
    Step 1 asks each part; step 2 shows the parts' answers and leaves the adding to her."""
    tens, ones = b - b % 10, b % 10
    parts = [(tens, ORANGE), (ones, PURPLE)] if ones and tens else [(b, ORANGE)]
    margin, top, height = 56, 70, 120
    widths = [max(110, 300 * n / b) for n, _ in parts]
    width = margin + sum(widths) + 30
    title = (f"{a} × {b}: break {b} into {tens} + {ones}" if ones and tens else
             f"{a} × {b} is {a} × {b // 10} tens" if not ones else f"{a} × {b}")
    out = [_text(width / 2, 32, title, size=19, display=True),
           _text(margin - 16, top + height / 2 + 7, str(a), size=22, display=True, fill=INK)]
    x = margin
    for (n, color), w in zip(parts, widths):
        out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{height}" rx="8" fill="{color}" fill-opacity=".18" '
                   f'stroke="{color}" stroke-width="3" />')
        out.append(_text(x + w / 2, top - 10, str(n), size=20, display=True, fill=color))
        out.append(_text(x + w / 2, top + height / 2 + 8, f"{a} × {n}" if step < 2 else f"{a * n}", size=22,
                         display=True))
        x += w
    note = (f"Find {a} × {b // 10}, then put a 0 on the end." if not ones else
            "Multiply each part." if step < 2 else f"Now add: {' + '.join(str(a * n) for n, _ in parts)} = ?")
    out.append(_text(width / 2, top + height + 36, note, size=17, bold=True))
    return _svg(width, top + height + 56, out)


def missing_factor_svg(known: int, total: int) -> str:
    """For "4 × __ = 28": rows of 4 dots, skip-counting up to 28. Counting the rows finds the missing factor."""
    gap, radius, margin, top = 26, 9, 24, 48
    rows = total // known
    width = max(margin * 2 + known * gap + 70, 300)
    parts = [_text(width / 2, 32, f"How many rows of {known} make {total}?", size=20, display=True)]
    for r in range(rows):
        cy = top + r * gap + gap / 2
        for c in range(known):
            parts.append(f'<circle cx="{margin + c * gap + gap / 2}" cy="{cy}" r="{radius}" fill="{ROW_COLORS[r % 2]}" />')
        parts.append(_text(margin + known * gap + 16, cy + 6, str((r + 1) * known), size=18, anchor="start",
                           display=True, bold=r == rows - 1))
    return _svg(width, top + rows * gap + margin, parts)


CONVERT_FORMS = ("fraction", "decimal", "percent")
# The rule for each move between forms, as two short lines under the arrow.
CONVERT_RULES = {
    ("fraction", "decimal"): ("top ÷ bottom", ""),
    ("decimal", "percent"): ("× 100: move the", "point 2 places right"),
    ("percent", "decimal"): ("÷ 100: move the", "point 2 places left"),
    ("decimal", "fraction"): ("over 10, 100 or 1000", "by its places, then simplify"),
    ("percent", "fraction"): ("put it over 100,", "then simplify"),
}


def convert_svg(start: str, goal: str, value: str) -> str:
    """Fraction, decimal and percent in three boxes: the number she has, a ? where she's going, and the rule on
    each arrow she needs. A fraction goes to a percent through the decimal."""
    path = [start, "decimal", goal] if {start, goal} == {"fraction", "percent"} and start == "fraction" else [start, goal]
    width, height, box_w, box_h, top = 600, 250, 130, 64, 84
    xs = {form: 24 + i * 211 for i, form in enumerate(CONVERT_FORMS)}
    parts = [_text(width / 2, 34, f"{start.title()} → {goal.title()}", size=20, display=True)]
    for form in CONVERT_FORMS:
        x = xs[form]
        fill = MARK if form == goal else "#fff"
        stroke = ORANGE if form == start else PURPLE if form == goal else LINE
        parts.append(f'<rect x="{x}" y="{top}" width="{box_w}" height="{box_h}" rx="12" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="3" />')
        parts.append(_text(x + box_w / 2, top - 10, form.title(), size=14, fill=MUTED, bold=True))
        inside = value if form == start else "?" if form == goal else ""
        parts.append(_text(x + box_w / 2, top + box_h / 2 + 9, inside, size=24, display=True))
    for a, b in zip(path, path[1:]):
        first, second = CONVERT_RULES[(a, b)]
        if abs(CONVERT_FORMS.index(a) - CONVERT_FORMS.index(b)) == 1:  # neighbors: a straight arrow between them
            left, right = sorted((xs[a], xs[b]))
            x1, x2 = (left + box_w + 6, right - 6) if xs[a] < xs[b] else (right - 6, left + box_w + 6)
            y = top + box_h / 2
            mid = (left + box_w + right) / 2
            tip = 8 if x2 > x1 else -8
            parts.append(f'<path d="M{x1} {y} H{x2}" stroke="{INK}" stroke-width="3" />'
                         f'<path d="M{x2} {y} l{-tip} -6 v12 Z" fill="{INK}" />')
            parts += [_text(mid, top + box_h + 34, first, size=14, bold=True),
                      _text(mid, top + box_h + 54, second, size=14)]
        else:  # percent straight back to fraction: an arc under the boxes
            x1, x2 = xs[a] + box_w / 2, xs[b] + box_w / 2
            y = top + box_h + 6
            parts.append(f'<path d="M{x1} {y} Q{(x1 + x2) / 2} {y + 70} {x2 + 4} {y + 4}" fill="none" stroke="{INK}" '
                         f'stroke-width="3" />'
                         f'<path d="M{x2 + 2} {y + 2} l14 2 l-8 10 Z" fill="{INK}" />')
            parts += [_text((x1 + x2) / 2, y + 30, first, size=14, bold=True),
                      _text((x1 + x2) / 2, y + 50, second, size=14)]
    return _svg(width, height, parts)


def dot_grid_svg(rows: int, cols: int, step: int = 1) -> str:
    """Step 1: rows of dots with skip-count labels, the last left for the kid to find.
    Step 2: the same dots split the way that times table's trick says."""
    trick = times_trick(rows, cols) if step >= 2 else None
    gap, radius, margin = 26, 9, 24
    if not trick:
        top = 48
        width = max(margin * 2 + cols * gap + 70, 220)
        height = top + rows * gap + margin
        parts = [_text(width / 2, 32, f"{rows} rows of {cols}", size=20, display=True)]
        for r in range(rows):
            cy = top + r * gap + gap / 2
            for c in range(cols):
                parts.append(f'<circle cx="{margin + c * gap + gap / 2}" cy="{cy}" r="{radius}" fill="{ROW_COLORS[r % 2]}" />')
            label = "?" if r == rows - 1 else str((r + 1) * cols)
            parts.append(_text(margin + cols * gap + 16, cy + 6, label, size=18, anchor="start", display=True))
        return _svg(width, height, parts)

    t_rows, t_cols = trick
    say, split, minus = TIMES_TRICKS[t_rows]
    width = max(margin * 2 + t_cols * gap + 120, 420)
    title = f"{t_rows} × {t_cols}" + ("  (turned around)" if (t_rows, t_cols) != (rows, cols) else "")
    parts = [_text(width / 2, 32, title, size=20, display=True), _text(width / 2, 56, say, size=15, bold=True)]
    y = 72
    for j, count in enumerate(split):
        start = y
        for r in range(count):
            ghost = minus and r == count - 1
            cy = y + gap / 2
            for c in range(t_cols):
                cx = margin + c * gap + gap / 2
                parts.append(f'<circle cx="{cx}" cy="{cy}" r="{radius - 1}" fill="none" stroke="{BAD}" '
                             f'stroke-width="2" stroke-dasharray="3 3" />' if ghost else
                             f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{ROW_COLORS[j % 2]}" />')
            if ghost:
                parts.append(_text(margin + t_cols * gap + 16, cy + 5, f"take away 1 × {t_cols}", size=14,
                                   anchor="start", fill=BAD, bold=True))
            y += gap
        label_y = (start + y - (gap if minus else 0)) / 2 + 6
        parts.append(_text(margin + t_cols * gap + 16, label_y, f"{count} × {t_cols}", size=18, anchor="start",
                           fill=ROW_COLORS[j % 2], display=True))
        y += 12
    if t_rows == 5:
        last = f"Find 10 × {t_cols} first, then take half."
    elif len(split) == 1 and not minus:
        last = f"Write {t_cols}, then put a 0 on the end."
    else:
        last = "Work out each part, then put them together."
    caption, bottom = _captions([last], y + 14, width)
    return _svg(width, bottom + 4, parts + caption)


# ---------- ADDITION / SUBTRACTION: BASE-TEN BLOCKS ----------
UNIT = 15  # side of one cube; a rod is 10 cubes tall


def _blocks(x0, top, tens, ones, crossed_tens=0, crossed_ones=0):
    """Draw tens rods then ones cubes (columns of 5). Crossed items are the last ones drawn."""
    parts = []
    x = x0
    for i in range(tens):
        parts.append(f'<rect x="{x}" y="{top}" width="{UNIT}" height="{UNIT * 10}" fill="{ROD_COLOR}" stroke="{INK}" />')
        for k in range(1, 10):
            parts.append(f'<line x1="{x}" y1="{top + k * UNIT}" x2="{x + UNIT}" y2="{top + k * UNIT}" stroke="{INK}" />')
        if i >= tens - crossed_tens:
            parts.append(_cross(x, top, UNIT, UNIT * 10))
        x += UNIT + 8
    if tens and ones:
        x += 6
    for i in range(ones):
        cx = x + (i // 5) * (UNIT + 4)
        cy = top + (i % 5) * (UNIT + 4)
        parts.append(f'<rect x="{cx}" y="{cy}" width="{UNIT}" height="{UNIT}" fill="{CUBE_COLOR}" stroke="{INK}" />')
        if i >= ones - crossed_ones:
            parts.append(_cross(cx, cy, UNIT, UNIT))
    if ones:
        x += ((ones - 1) // 5 + 1) * (UNIT + 4)
    return parts, max(x - x0, 40)


def base_ten_svg(a: int, b: int, op: str) -> str:
    top, margin = 50, 24
    parts, captions = [], []
    if op == "+":
        x = margin
        for i, n in enumerate((a, b)):
            if i:
                parts.append(_text(x + 14, top + 62, "+", size=32, display=True))
                x += 40
            group, w = _blocks(x, top, n // 10, n % 10)
            parts.append(_text(x + w / 2, 32, n, size=22, display=True))
            parts.append(_text(x + w / 2, top + UNIT * 10 + 22, f"{n // 10} tens {n % 10} ones", size=14, fill=MUTED))
            parts.extend(group)
            x += w + 16
        if a % 10 + b % 10 >= 10:
            captions.append("10 ones make 1 ten!")
        width = x + margin
    else:
        tens, ones = a // 10, a % 10
        if ones < b % 10:
            tens, ones = tens - 1, ones + 10
            captions.append("Not enough ones: trade 1 ten for 10 ones")
        group, w = _blocks(margin, top, tens, ones, b // 10, b % 10)
        parts.append(_text(margin, 32, f"Start with {a}, take away {b}", size=20, anchor="start", display=True))
        parts.append(_text(margin + w / 2, top + UNIT * 10 + 22, f"{tens} tens {ones} ones", size=14, fill=MUTED))
        parts.extend(group)
        width = max(margin * 2 + w, 420)
    height = top + UNIT * 10 + 36
    for i, caption in enumerate(captions):
        parts.append(_text(width / 2, height + 4 + i * 22, caption, size=16, bold=True, fill=ORANGE))
    height += 22 * len(captions) + (10 if captions else 0)
    return _svg(width, height, parts)


# ---------- GCF / LCM: PRIME BLOCKS IN THREE BINS ----------
def prime_factors(n: int) -> list:
    factors, p = [], 2
    while p * p <= n:
        while n % p == 0:
            factors.append(p)
            n //= p
        p += 1
    if n > 1:
        factors.append(n)
    return factors


def _factorization(n: int) -> str:
    factors = prime_factors(n)
    return f"{n} is prime" if len(factors) == 1 else f"{n} = {' × '.join(map(str, factors))}"


def _prime_block(x, y, p, size=30):
    color = PRIME_COLORS.get(p, OTHER_PRIME_COLOR)
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="7" fill="{color}" />'
            + _text(x + size / 2, y + size / 2 + 6, p, size=16 if p < 10 else 13, fill="white", display=True))


def factor_bins_svg(a: int, b: int, step: int = 3, goal=None) -> str:
    """Step 1: bigger or smaller, and what to do. Step 2: the prime factors. Step 3: sorted into bins."""
    width = 540
    fa, fb = Counter(prime_factors(a)), Counter(prime_factors(b))
    common = fa & fb
    bins = [sorted((fa - common).elements()), sorted(common.elements()), sorted((fb - common).elements())]
    if step == 1:
        # Follow-up questions keep this hint, so talk about the LCM or GCF, not "the answer".
        top = {
            "lcm": ["Lining up again means the LCM.",
                    f"The LCM of {a} and {b} is at least as big as {max(a, b)}."],
            "gcf": ["Equal pieces or groups means the GCF.",
                    f"The GCF of {a} and {b} is no bigger than {min(a, b)}."],
        }.get(goal, [f"LCM (lining up again): at least as big as {max(a, b)}.",
                     f"GCF (equal pieces or groups): no bigger than {min(a, b)}."])
        bottom = [f"Next: break {a} and {b} into prime blocks. Try a factor tree on the scratchpad!"]
    elif step == 2:
        top = [_factorization(a), _factorization(b)]
        bottom = ["Blocks that both numbers have go in the middle bin.", "The rest go in their own bins."]
    else:
        top = [_factorization(a), _factorization(b)]
        bottom = {
            "gcf": ["GCF: multiply the blocks in the middle bin."],
            "lcm": ["LCM: multiply every block, using the middle ones only once."],
        }.get(goal, ["GCF: multiply the blocks in the middle bin.",
                     "LCM: multiply every block, using the middle ones only once."])
    parts = [_text(width / 2, 34, top[0], size=18, display=True), _text(width / 2, 60, top[1], size=18, display=True)]

    per_row, size, gap = 4, 30, 6
    rows = max(1, ceil(max(len(group) for group in bins) / per_row)) if step >= 3 else 1
    bin_top, bin_w = 82, 156
    bin_h = 40 + rows * (size + gap) + 8
    labels = [(f"Only in {a}", ORANGE), ("In both", INK), (f"Only in {b}", PURPLE)]
    for i, (group, (label, color)) in enumerate(zip(bins, labels)):
        x = 18 + i * (bin_w + 15)
        middle = i == 1
        dashes = "" if middle else ' stroke-dasharray="6 5"'
        parts.append(f'<rect x="{x}" y="{bin_top}" width="{bin_w}" height="{bin_h}" rx="14" fill="white" '
                     f'stroke="{MARK if middle else LINE}" stroke-width="{3 if middle else 2}"{dashes} />')
        parts.append(_text(x + bin_w / 2, bin_top + 26, label, size=15, fill=color, bold=True))
        if step < 3:
            parts.append(_text(x + bin_w / 2, bin_top + 64, "?", size=28, fill=MUTED, display=True))
        elif not group:
            parts.append(_text(x + bin_w / 2, bin_top + 62, "none", size=14, fill=MUTED))
        else:
            for k, p in enumerate(group):
                row, col = divmod(k, per_row)
                in_row = min(per_row, len(group) - row * per_row)
                bx = x + (bin_w - (in_row * size + (in_row - 1) * gap)) / 2 + col * (size + gap)
                parts.append(_prime_block(bx, bin_top + 40 + row * (size + gap), p, size))
    caption, bottom_y = _captions(bottom, bin_top + bin_h + 28, width)
    return _svg(width, bottom_y + 2, parts + caption)


# Old saves and older code call it by its first name.
factor_venn_svg = factor_bins_svg


# ---------- PERCENT: MONEY BAR ----------
def _money(amount) -> str:
    """Exact to a tenth of a cent, so a box worth $5.925 never shows a rounded-off $5.93."""
    mills = round(amount * 1000)
    if mills % 10:
        return f"${mills // 1000}.{mills % 1000:03d}"
    cents = mills // 10
    return f"${cents // 100}" if cents % 100 == 0 else f"${cents // 100}.{cents % 100:02d}"


def _plain(amount) -> str:
    return f"{float(amount):g}"


def _swatch(x, y, fill, label, hatched=False):
    box = (f'<rect x="{x}" y="{y - 13}" width="16" height="16" rx="4" fill="url(#off)" stroke="{BAD}" stroke-width="2" />'
           if hatched else f'<rect x="{x}" y="{y - 13}" width="16" height="16" rx="4" fill="{fill}" stroke="{INK}" stroke-width="1.5" />')
    return box + _text(x + 24, y, label, size=14, anchor="start")


def percent_bar_svg(whole, pct=None, part=None, sign=1, step: int = 1, note=None, money=True) -> str:
    """The whole price is 100%. A sale cuts a piece off the start of the bar; tax or a fee adds a piece past 100%.
    With money=False the amounts are plain numbers, like 50 jellybeans."""
    fmt = _money if money else _plain
    width, x0, length, top, bar_height = 540, 30, 400, 74, 54
    finding_percent = pct is None
    share = part / whole if finding_percent else pct / 100
    piece = length * share
    adds_on = not finding_percent and sign > 0
    # Hatching for the part that comes off; drawn with a path so the bar has no <line> tick marks.
    parts = [f'<defs><pattern id="off" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<path d="M0 0 V9" stroke="{BAD}" stroke-width="4" /></pattern></defs>']
    if finding_percent:
        parts += [f'<rect x="{x0}" y="{top}" width="{length}" height="{bar_height}" rx="8" fill="white" stroke="{INK}" stroke-width="2" />',
                  f'<rect x="{x0}" y="{top}" width="{piece:.1f}" height="{bar_height}" rx="8" fill="{MARK}" stroke="{INK}" stroke-width="2" />']
    elif adds_on:
        parts += [f'<rect x="{x0}" y="{top}" width="{length}" height="{bar_height}" rx="8" fill="{MARK}" stroke="{INK}" stroke-width="2" />',
                  f'<rect x="{x0 + length}" y="{top}" width="{piece:.1f}" height="{bar_height}" rx="6" fill="{GOOD}" stroke="{INK}" stroke-width="2" />']
    else:
        parts += [f'<rect x="{x0}" y="{top}" width="{length}" height="{bar_height}" rx="8" fill="{MARK}" stroke="{INK}" stroke-width="2" />',
                  f'<rect x="{x0}" y="{top}" width="{piece:.1f}" height="{bar_height}" rx="8" fill="url(#off)" stroke="{BAD}" stroke-width="2" />']

    base = None
    if not finding_percent:
        # Build from 10% when that's not already the answer; otherwise from 1%.
        base = 10 if pct % 5 == 0 and pct != 10 else 1
        for tenth in range(1, 10):
            x = x0 + length * tenth / 10
            parts.append(f'<path d="M{x:.1f} {top + 3} V{top + bar_height - 3}" stroke="{INK}" stroke-opacity="0.35" '
                         f'stroke-dasharray="4 3" />')
        box = fmt(whole / 10)
        # Long values like $5.925 don't fit in a box; the caption below still gives 10% of the price.
        if step >= 2 and base == 10 and len(box) <= 6:
            for tenth in range(10):
                parts.append(_text(x0 + length * (tenth + 0.5) / 10, top + bar_height - 10, box,
                                   size=12 if len(box) > 4 else 14, bold=True))
    marks = (("0%", 0), ("100%", 1)) if finding_percent else (("0%", 0), ("50%", 0.5), ("100%", 1))
    for label, frac in marks:
        parts.append(_text(x0 + length * frac, top + bar_height + 20, label, size=13, fill=MUTED))
    parts.append(_text(x0 + length, top - 14, f"100% = {fmt(whole)}", size=17,
                       anchor="middle" if adds_on else "end", display=True, fill=COOL))
    label = f"{pct}% = ?" if not finding_percent else f"{fmt(part)} = ?%"
    label_color = INK if finding_percent else GOOD if adds_on else BAD
    if adds_on:
        parts.append(_text(x0 + length + piece / 2, top - 38, label, size=17, display=True, fill=label_color))
    else:
        narrow = piece < 90
        parts.append(_text(x0 if narrow else x0 + piece / 2, top - 14, label, size=17,
                           anchor="start" if narrow else "middle", display=True, fill=label_color))

    legend_y = top + bar_height + 48
    if adds_on:
        parts += [_swatch(x0, legend_y, MARK, "the price (100%)"), _swatch(x0 + 200, legend_y, GOOD, "added on")]
    elif not finding_percent:
        parts += [_swatch(x0, legend_y, None, "comes off", hatched=True), _swatch(x0 + 200, legend_y, MARK, "what's left")]

    if not finding_percent:
        if base == 10:
            count = pct // 10
            build = f"{pct}% = {count} × 10%" if pct % 10 == 0 else (
                f"{pct}% = {count} × 10% + 5% (5% is half of 10%)" if count else "5% is half of 10%")
        else:
            build = f"{pct}% = {pct} × 1%"
        if step == 1:
            captions = [f"Find {pct}% of {fmt(whole)}.",
                        "Start with an easy piece: 10% moves the decimal point one place left."
                        if base == 10 else "Start with an easy piece: 1% moves the decimal point two places left."]
        else:
            captions = [f"{base}% of {fmt(whole)} = {fmt(whole * base / 100)}", build]
        captions.append("For the total, add it to the price." if sign > 0
                        else "For what's left, take it away from the price.")
    elif step == 1:
        captions = [f"What part of {fmt(whole)} is {fmt(part)}?",
                    f"Try finding 1% of {fmt(whole)} first."]
    else:
        captions = [f"1% of {fmt(whole)} = {fmt(whole / 100)}",
                    f"How many of those make {fmt(part)}? That's the percent."]
    if note:
        captions.insert(0, note)
    caption, bottom = _captions(captions, legend_y + (36 if not finding_percent else 0), width)
    return _svg(width, bottom + 2, parts + caption)


def percent_back_svg(paid, pct, sign, step: int = 1) -> str:
    """Working backwards: the price after the change is a known percent of a missing 100%.
    The bar is cut into equal boxes; step 2 finds one box, and never multiplies it out to 100%."""
    width, x0, top, bar_height = 540, 30, 82, 54
    share = 100 + sign * pct
    box = next(b for b in (50, 25, 10) if share % b == 0)
    per_box = paid * box / share
    scale = 400 / max(100, share)  # pixels per percent; the whole drawing is 400 wide
    full = 100 * scale
    parts = [f'<defs><pattern id="off" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<path d="M0 0 V9" stroke="{BAD}" stroke-width="4" /></pattern></defs>',
             f'<rect x="{x0}" y="{top}" width="{full:.1f}" height="{bar_height}" rx="8" fill="{MARK}" stroke="{INK}" stroke-width="2" />']
    if sign < 0:
        parts.append(f'<rect x="{x0}" y="{top}" width="{pct * scale:.1f}" height="{bar_height}" rx="8" fill="url(#off)" '
                     f'stroke="{BAD}" stroke-width="2" />')
    else:
        parts.append(f'<rect x="{x0 + full:.1f}" y="{top}" width="{pct * scale:.1f}" height="{bar_height}" rx="6" fill="{GOOD}" '
                     f'stroke="{INK}" stroke-width="2" />')
    end = max(100, share)
    for cut in range(box, end, box):
        x = x0 + cut * scale
        parts.append(f'<path d="M{x:.1f} {top + 3} V{top + bar_height - 3}" stroke="{INK}" stroke-opacity="0.45" '
                     f'stroke-dasharray="4 3" />')
    if step >= 2:
        label = _money(per_box)
        for i in range(end // box):
            parts.append(_text(x0 + (i + 0.5) * box * scale, top + bar_height - 10, label,
                               size=12 if len(label) > 3 or box * scale < 40 else 14, bold=True))
    # The bracket above covers everything Autumn paid when it's more than 100%, or the missing 100% after a sale.
    over = share * scale if sign > 0 else full
    parts.append(f'<path d="M{x0} {top - 8} V{top - 16} H{x0 + over:.1f} V{top - 8}" fill="none" stroke="{COOL}" stroke-width="2" />')
    above = f"{share}% = {_money(paid)}" if sign > 0 else "100% = ? (the original)"
    parts.append(_text(x0 + over / 2, top - 24, above, size=17, display=True, fill=COOL))
    below_y = top + bar_height + 22
    if sign < 0:
        kept_x = x0 + pct * scale
        parts.append(_text(x0 + pct * scale / 2, below_y, f"{pct}% off", size=14, fill=BAD, bold=True))
        parts.append(_text((kept_x + x0 + full) / 2, below_y, f"{share}% = {_money(paid)}", size=16, bold=True))
    else:
        parts.append(_text(x0 + full / 2, below_y, "100% = ? (before)", size=16, bold=True))
        parts.append(_text(x0 + full + pct * scale / 2, below_y, f"+{pct}%", size=14, fill=GOOD, bold=True))

    boxes_paid, boxes_all = share // box, 100 // box
    if step == 1:
        lines = [f"{_money(paid)} is what's left after {pct}% off, so it's {share}% of the original price." if sign < 0
                 else f"{_money(paid)} already has the {pct}% in it, so it's {share}% of the price before.",
                 f"Careful: {pct}% of {_money(paid)} is the wrong piece. The {pct}% was of the original price.",
                 f"Cut the bar into boxes of {box}%. {_money(paid)} fills {boxes_paid} "
                 f"box{'es' if boxes_paid > 1 else ''}."]
    else:
        lines = [f"{boxes_paid} boxes = {_money(paid)}, so 1 box = {_money(paid)} ÷ {boxes_paid} = {_money(per_box)}"
                 if boxes_paid > 1 else f"1 box ({box}%) = {_money(paid)}",
                 f"100% is {boxes_all} boxes: {boxes_all} × {_money(per_box)} = ?",
                 "Check: take the percent off (or add it on) and see if you get back to " + _money(paid) + "."]
    caption, bottom = _captions(lines, below_y + 32, width)
    return _svg(width, bottom + 2, parts + caption)


def interest_svg(p, r, t, step: int = 1) -> str:
    """Simple interest as a row of years: the same piece, r% of the starting money, gets added each year."""
    width, top, h = 540, 40, 56
    start_w, gap = 120, 6
    year_w = min(90, (width - 60 - start_w - gap * t) / t)
    each = p * r / 100
    parts = [f'<rect x="30" y="{top}" width="{start_w}" height="{h}" rx="8" fill="{MARK}" stroke="{INK}" stroke-width="2" />',
             _text(30 + start_w / 2, top + 24, "Start", size=13, fill=INK),
             _text(30 + start_w / 2, top + 44, _money(p), size=17, display=True)]
    x = 30 + start_w + gap
    for year in range(1, t + 1):
        parts += [f'<rect x="{x:.1f}" y="{top}" width="{year_w:.1f}" height="{h}" rx="8" fill="{GOOD}" fill-opacity="0.25" '
                  f'stroke="{GOOD}" stroke-width="2" />',
                  _text(x + year_w / 2, top + 22, f"Year {year}", size=12, fill=INK),
                  _text(x + year_w / 2, top + 44, f"+{_money(each)}" if step >= 2 else f"+{r}%", size=15, bold=True,
                        fill=GOOD)]
        x += year_w + gap
    if step == 1:
        lines = [f"Simple interest: each year adds {r}% of the starting {_money(p)}. Every year adds the same amount.",
                 "Interest = starting money × rate × years (I = P × r × t)",
                 f"Find {r}% of {_money(p)} first: 1% moves the decimal point two places left."]
    else:
        lines = [f"{r}% of {_money(p)} = {_money(each)} each year",
                 f"{t} years: {t} × {_money(each)} = ?",
                 f"For the total, add the interest to the starting {_money(p)}."]
    caption, bottom = _captions(lines, top + h + 34, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- EQUATIONS: BALANCE SCALE ----------
TILE = 30


def _tile_items(term, leave=0, var="x"):
    """Drawable pieces for one term: list of (width, height, draw(x, bottom)). `var` is the letter on the tiles."""
    t = term["t"]
    if t == "x" and term["n"] < 0:
        count = -term["n"]
        return [_negative_x_tile(f"−{var}", 34)] * count if count <= 6 else [_negative_x_tile(f"−{count}{var}", 52)]
    if t == "x":
        items = []
        going = min(leave, term["n"])
        for _ in range(going):
            items.append((TILE, TILE, lambda x, b: (
                f'<rect x="{x}" y="{b - TILE}" width="{TILE}" height="{TILE}" rx="6" fill="{BAD_SOFT}" stroke="{BAD}" '
                f'stroke-width="2.5" stroke-dasharray="4 3" />'
                + _text(x + TILE / 2, b - 9, var, size=18, fill=BAD, display=True)
                + f'<path d="M{x + 5} {b - TILE / 2} H{x + TILE - 5}" stroke="{BAD}" stroke-width="2.5" />')))
        rest = term["n"] - going
        if 0 < rest <= 6:
            items += [_x_tile(var)] * rest
        elif rest > 6:
            items.append(_x_tile(f"{rest}{var}", 46))
        return items
    if t == "fx":
        return [_x_tile(f"{term['p']}/{term['q']}{var}", 52, size=14)]
    if t in ("k", "fr"):
        value = term["v"] if t == "k" else term["num"]
        text = str(abs(value)) if t == "k" else f"{abs(term['num'])}/{term['den']}"
        label = ("−" if value < 0 else "") + text
        w = max(TILE, 14 + 9 * len(label))
        if value < 0:
            return [(w, TILE, lambda x, b, w=w, label=label: (
                f'<rect x="{x}" y="{b - TILE}" width="{w}" height="{TILE}" rx="15" fill="{BAD_SOFT}" stroke="{BAD}" '
                f'stroke-width="2" stroke-dasharray="4 3" />' + _text(x + w / 2, b - 9, label, size=16, fill=BAD, display=True)))]
        return [(w, TILE, lambda x, b, w=w, label=label: (
            f'<rect x="{x}" y="{b - TILE}" width="{w}" height="{TILE}" rx="15" fill="{MARK}" />'
            + _text(x + w / 2, b - 9, label, size=16, display=True)))]
    inner = [item for sub in term["inner"] for item in _tile_items(sub, var=var)]
    inner_w = sum(w for w, _, _ in inner) + 3 * (len(inner) - 1)
    if t == "grp" and term["m"] < 0:
        # A negative group is one bag labeled with its multiplier, not a count of bags.
        label = f"−{-term['m']} ×"
        label_w = 12 + 9 * len(label)
        w, h = inner_w + label_w + 10, TILE + 10

        def negative_bag(x, b):
            out = [f'<rect x="{x}" y="{b - h}" width="{w}" height="{h}" rx="9" fill="none" stroke="{PURPLE}" '
                   f'stroke-width="2" />',
                   _text(x + 6, b - 14, label, size=14, anchor="start", fill=PURPLE, bold=True)]
            cx = x + label_w
            for iw, _, draw in inner:
                out.append(draw(cx, b - 5))
                cx += iw + 3
            return "".join(out)
        return [(w, h, negative_bag)]
    if t == "grp":
        w, h = inner_w + 10, TILE + 10

        def bag(x, b):
            out = [f'<rect x="{x}" y="{b - h}" width="{w}" height="{h}" rx="9" fill="none" stroke="{PURPLE}" '
                   f'stroke-width="2" stroke-dasharray="5 4" />']
            cx = x + 5
            for iw, _, draw in inner:
                out.append(draw(cx, b - 5))
                cx += iw + 3
            return "".join(out)
        return [(w, h, bag)] * term["m"]
    w, h = inner_w + 10, TILE + 30

    def shared(x, b):
        out = [f'<rect x="{x}" y="{b - h}" width="{w}" height="{h}" rx="9" fill="none" stroke="{PURPLE}" stroke-width="2" />',
               f'<path d="M{x} {b - 22} H{x + w}" stroke="{PURPLE}" stroke-width="2" />',
               _text(x + w / 2, b - 6, f"÷ {term['d']}", size=14, fill=PURPLE, bold=True)]
        cx = x + 5
        for iw, _, draw in inner:
            out.append(draw(cx, b - 26))
            cx += iw + 3
        return "".join(out)
    return [(w, h, shared)]


def _x_tile(label, w=TILE, size=18):
    return (w, TILE, lambda x, b: (
        f'<rect x="{x}" y="{b - TILE}" width="{w}" height="{TILE}" rx="6" fill="{ORANGE}" />'
        + _text(x + w / 2, b - 9, label, size=size, fill="white", display=True)))


def _negative_x_tile(label, w):
    """A minus x: red and dashed like a minus number, so adding the same x's cancels it."""
    return (w, TILE, lambda x, b: (
        f'<rect x="{x}" y="{b - TILE}" width="{w}" height="{TILE}" rx="6" fill="{BAD_SOFT}" stroke="{BAD}" '
        f'stroke-width="2.5" stroke-dasharray="4 3" />'
        + _text(x + w / 2, b - 9, label, size=18 if w < 40 else 16, fill=BAD, display=True)))


def _pan_rows(side, leave, pan_w, var="x"):
    items = [item for term in side for item in _tile_items(term, leave, var)]
    rows, row, row_w = [], [], 0
    for item in items:
        if row and row_w + 5 + item[0] > pan_w:
            rows.append(row)
            row, row_w = [], 0
        row_w += (5 if row else 0) + item[0]
        row.append(item)
    if row:
        rows.append(row)
    return rows


def _pan_height(rows):
    return sum(max(h for _, h, _ in row) + 6 for row in rows)


def _draw_pan(rows, left, pan_w, base):
    out, b = [], base
    for row in rows:
        row_w = sum(w for w, _, _ in row) + 5 * (len(row) - 1)
        x = left + (pan_w - row_w) / 2
        for w, _, draw in row:
            out.append(draw(x, b))
            x += w + 5
        b -= max(h for _, h, _ in row) + 6
    return out


def balance_svg(left, right, step: int = 1, var="x") -> str:
    """Hint n shows the equation after n − 1 moves and names move n; it never shows x = answer.
    `var` names the unknown, e.g. "b" when solving for a line's y-intercept."""
    states = balance.solve(left, right)
    moves = len(states) - 1
    step = max(1, min(step, moves))
    cur, nxt = states[step - 1], states[step]
    leave = nxt.get("take", 0)
    width, pan_w = 560, 240
    left_rows, right_rows = _pan_rows(cur["L"], leave, pan_w, var), _pan_rows(cur["R"], leave, pan_w, var)
    base = 64 + max(_pan_height(left_rows), _pan_height(right_rows), TILE + 6)
    parts = [_text(width / 2, 38, balance.eq_text(cur["L"], cur["R"]).replace("x", var), size=24, display=True)]
    parts += _draw_pan(left_rows, 20, pan_w, base)
    parts += _draw_pan(right_rows, width - 20 - pan_w, pan_w, base)
    parts += [
        _text(width / 2, base - 8, "=", size=30, fill=MUTED, display=True),
        f'<rect x="16" y="{base + 2}" width="{width - 32}" height="7" rx="3" fill="{INK}" />',
        f'<rect x="{width / 2 - 4}" y="{base + 9}" width="8" height="34" fill="{INK}" />',
        f'<path d="M{width / 2 - 34} {base + 66} L{width / 2} {base + 40} L{width / 2 + 34} {base + 66} Z" fill="{INK}" />',
    ]
    lines = [f"Move {step} of {moves}: {nxt['move']}."]
    lines.append("The red dashed x's come off both sides together, so it stays balanced." if leave
                 else "Do the same thing to both sides so the scale stays level.")
    caption, bottom = _captions(lines, base + 96, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- SLOPE: RISE OVER RUN ON A GRID ----------
GRID_UNIT, GRID_LEFT, GRID_TOP = 15, 120, 20


def _gx(x):
    return GRID_LEFT + (x + 10) * GRID_UNIT


def _gy(y):
    return GRID_TOP + (10 - y) * GRID_UNIT


def _graph(x1, y1, x2, y2):
    """A −10..10 grid with the line through two points drawn across it."""
    unit = GRID_UNIT
    parts = [f'<defs><clipPath id="line-grid"><rect x="{_gx(-10)}" y="{_gy(10)}" width="{20 * unit}" height="{20 * unit}" />'
             f'</clipPath></defs>']
    for i in range(-10, 11):
        color, w = (MUTED, 2) if i == 0 else (LINE, 1)
        parts.append(f'<path d="M{_gx(i)} {_gy(-10)} V{_gy(10)}" stroke="{color}" stroke-width="{w}" />')
        parts.append(f'<path d="M{_gx(-10)} {_gy(i)} H{_gx(10)}" stroke="{color}" stroke-width="{w}" />')
        if i and i % 5 == 0:
            parts.append(_text(_gx(i), _gy(0) + 14, i, size=11, fill=MUTED, bold=True))
            parts.append(_text(_gx(0) - 5, _gy(i) + 4, i, size=11, fill=MUTED, bold=True, anchor="end"))
    dx, dy, k = x2 - x1, y2 - y1, 40
    parts.append(f'<path d="M{_gx(x1 - k * dx)} {_gy(y1 - k * dy)} L{_gx(x2 + k * dx)} {_gy(y2 + k * dy)}" '
                 f'stroke="{COOL}" stroke-width="3" clip-path="url(#line-grid)" />')
    return parts


def _point(x, y, label, outside):
    """A dot with its label on the `outside` side (−1 left, 1 right)."""
    return (f'<circle cx="{_gx(x)}" cy="{_gy(y)}" r="6" fill="{INK}" stroke="white" stroke-width="2" />'
            + _text(_gx(x) + 10 * outside, _gy(y) + 4, label, size=12, anchor="end" if outside < 0 else "start",
                    bold=True, extra='paint-order="stroke" stroke="white" stroke-width="4"'))


def slope_svg(x1, y1, x2, y2, step: int = 1) -> str:
    width = 540
    sx, sy = _gx, _gy
    parts = _graph(x1, y1, x2, y2)
    dx, dy = x2 - x1, y2 - y1
    if step >= 1 and dx:
        parts.append(f'<path d="M{sx(x1)} {sy(y1)} H{sx(x2)}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round" />')
        parts.append(_text((sx(x1) + sx(x2)) / 2, sy(y1) + (18 if dy > 0 else -8), "run", size=16, fill=ORANGE, display=True))
    if step >= 2 and dy:
        parts.append(f'<path d="M{sx(x2)} {sy(y1)} V{sy(y2)}" stroke="{PURPLE}" stroke-width="5" stroke-linecap="round" />')
        parts.append(_text(sx(x2) + (8 if dx > 0 else -8), (sy(y1) + sy(y2)) / 2 + 5, "rise", size=16, fill=PURPLE,
                           display=True, anchor="start" if dx > 0 else "end"))
    # Each point's label sits on the far side from the other point, clear of the run and rise.
    for name, x, y, other_x in (("1st", x1, y1, x2), ("2nd", x2, y2, x1)):
        parts.append(_point(x, y, f"{name} ({x}, {y})", -1 if x < other_x else 1))
    neg = lambda n: f"({n})" if n < 0 else str(n)
    if step == 1:
        lines = ["Run: how far across from the 1st point to the 2nd.",
                 f"run = {x2} − {neg(x1)}", "Going left counts as negative."]
    else:
        lines = ["Rise: how far up or down from the 1st point to the 2nd.",
                 f"rise = {y2} − {neg(y1)}", "Slope = rise ÷ run. Going down counts as negative. Simplify at the end."]
    caption, bottom = _captions(lines, sy(-10) + 34, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- LINES: y = mx + b ----------
def _signed(n) -> str:
    n = Fraction(n)
    return f"−{-n}" if n < 0 else str(n)


def read_line_svg(m: str, b: int, ask: str) -> str:
    """Which number in y = mx + b is which; the part being asked about is highlighted."""
    from .line_eq import line_text
    width = 540
    parts = [_text(width / 2, 44, line_text(m, b), size=30, display=True),
             _text(width / 2, 92, "y = m x + b", size=24, display=True, fill=MUTED)]
    # A general tip about the sign, never this problem's own b.
    rows = [("m", "the slope: the number in front of x. Just x means 1; −x means −1.", ORANGE),
            ("b", "where it crosses the y-axis: the number on its own. A minus in front of it makes b negative.", PURPLE)]
    y = 122
    for letter, text, color in rows:
        asked = letter == ask
        lines = textwrap.wrap(text, 52)
        height = 22 * len(lines) + 18
        if asked:
            parts.append(f'<rect x="20" y="{y}" width="{width - 40}" height="{height}" rx="10" fill="{MARK}" fill-opacity="0.35" />')
        parts.append(_text(46, y + 30, letter, size=24, display=True, fill=color))
        for i, line in enumerate(lines):
            parts.append(_text(76, y + 27 + i * 22, line, size=15, anchor="start", bold=asked))
        y += height + 8
    return _svg(width, y + 10, parts)


def line_graph_svg(x1, y1, x2, y2) -> str:
    """The question picture for reading a line off a graph: the line and two marked grid points, nothing else."""
    width = 540
    parts = _graph(x1, y1, x2, y2)
    for x, y, other_x in ((x1, y1, x2), (x2, y2, x1)):
        parts.append(_point(x, y, f"({x}, {y})", -1 if x < other_x else 1))
    return _svg(width, _gy(-10) + 20, parts)


def intercept_svg(m: str, px: int, py: int, step: int = 1) -> str:
    """Finding b: put a point into y = mx + b, solve on the scale, or walk back to the y-axis on the graph."""
    m = Fraction(m)
    width = 540
    product = m * px  # whole, because the point's x is a multiple of the slope's bottom number
    shown_px = f"({px})" if px < 0 else str(px)
    if step == 1:
        parts = [_text(width / 2, 38, "Every line is  y = m x + b", size=20, display=True, fill=MUTED),
                 _text(width / 2, 88, f"{py} = {_signed(m)} × {shown_px} + b", size=30, display=True)]
        lines = [f"Put in the slope m = {_signed(m)} and the point ({px}, {py}): x = {px} and y = {py}.",
                 f"{_signed(m)} × {shown_px} = {_signed(product)}, so: {py} = {_signed(product)} + b",
                 "Next: get b on its own."]
        caption, bottom = _captions(lines, 132, width)
        return _svg(width, bottom + 2, parts + caption)
    if step == 2:
        from .balance import K, X
        return balance_svg([K(py)], [K(int(product)), X(1)], 1, var="b")
    # Step 3: on the graph, walk from the point back to the y-axis in slope-sized steps.
    run, rise = m.denominator, m.numerator
    if px > 0:
        run, rise = -run, -rise
    steps = abs(px) // m.denominator
    parts = _graph(px, py, px + run, py + rise)
    x, y = px, py
    for _ in range(steps):
        parts.append(f'<path d="M{_gx(x)} {_gy(y)} H{_gx(x + run)}" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round" />')
        parts.append(f'<path d="M{_gx(x + run)} {_gy(y)} V{_gy(y + rise)}" stroke="{PURPLE}" stroke-width="4" stroke-linecap="round" />')
        x, y = x + run, y + rise
    parts.append(f'<circle cx="{_gx(0)}" cy="{_gy(y)}" r="11" fill="none" stroke="{MARK}" stroke-width="4" />')
    parts.append(_text(_gx(0) + (16 if px < 0 else -16), _gy(y) - 12, "b = ?", size=16, display=True,
                       anchor="start" if px < 0 else "end", extra='paint-order="stroke" stroke="white" stroke-width="4"'))
    parts.append(_point(px, py, f"({px}, {py})", 1 if px > 0 else -1))
    across = "left" if run < 0 else "right"
    updown = "up" if rise > 0 else "down"
    lines = [f"Or walk to the y-axis: each step is {abs(run)} {across} and {abs(rise)} {updown}.",
             f"{steps} step{'s' if steps != 1 else ''} gets you to x = 0. The line crosses there: that's b."]
    caption, bottom = _captions(lines, _gy(-10) + 34, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- PROPORTIONS: MULTIPLY ACROSS THE X ----------
def proportion_svg(values, missing, step: int = 1) -> str:
    """Step 1: the two fractions with an X across them, and the two products that must match.
    Step 2: those products on the balance scale, with the move that gets x alone."""
    shown = ["x" if v is None else str(v) for v in values]
    a, b, c, d = shown
    # Across the X: a with d, b with c. The side with x keeps it; the other side multiplies out.
    x_pair, number_pair = ((0, 3), (1, 2)) if missing in (0, 3) else ((1, 2), (0, 3))
    if step >= 2:
        product = values[number_pair[0]] * values[number_pair[1]]
        times = values[3 - missing]
        from .balance import K, X
        return balance_svg([K(product)], [X(times)], 1)
    width, left_x, right_x, top_y, bar_y, bottom_y = 540, 190, 350, 74, 96, 138
    parts = [_text(width / 2, 34, "Equal fractions: multiply across the X.", size=18, display=True, fill=MUTED)]
    # The X, drawn first so the numbers sit on top of it.
    parts.append(f'<path d="M{left_x + 22} {top_y - 12} L{right_x - 22} {bottom_y - 8}" stroke="{ORANGE}" stroke-width="3" '
                 f'stroke-dasharray="6 5" />')
    parts.append(f'<path d="M{left_x + 22} {bottom_y - 8} L{right_x - 22} {top_y - 12}" stroke="{PURPLE}" stroke-width="3" '
                 f'stroke-dasharray="6 5" />')
    for cx, top, bottom in ((left_x, a, b), (right_x, c, d)):
        parts.append(_text(cx, top_y, top, size=34, display=True))
        parts.append(f'<path d="M{cx - 30} {bar_y} H{cx + 30}" stroke="{INK}" stroke-width="3" stroke-linecap="round" />')
        parts.append(_text(cx, bottom_y, bottom, size=34, display=True))
    # The X crosses right here, so the = sits on a patch of background to stay readable.
    parts.append(f'<rect x="{width / 2 - 16}" y="{bar_y - 16}" width="32" height="30" rx="8" fill="{PAPER}" />')
    parts.append(_text(width / 2, bar_y + 10, "=", size=34, display=True, fill=MUTED))
    orange = f"{a} × {d}"
    purple = f"{b} × {c}"
    parts.append(_text(width / 2 - 18, 192, orange, size=24, anchor="end", display=True, fill=ORANGE))
    parts.append(_text(width / 2, 192, "=", size=24, display=True, fill=MUTED))
    parts.append(_text(width / 2 + 18, 192, purple, size=24, anchor="start", display=True, fill=PURPLE))
    lines = ["When two fractions are equal, the products across the X are equal too."]
    known = [values[i] for i in range(4) if i // 2 != missing // 2]  # the fraction without x
    g = gcd(known[0], known[1])
    if g > 1:
        lines.append(f"Tip: {known[0]}/{known[1]} simplifies to {known[0] // g}/{known[1] // g}, which can make it quicker.")
    caption, bottom = _captions(lines, 232, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- UNIT CONVERSIONS: THE TABLE, WHICH WAY, THEN THE MATH ----------
def _unit_table(family: str, x0: float, y0: float, highlight=None):
    """The conversion table's rows for one kind of measurement, drawn at (x0, y0); returns (parts, height)."""
    from .units import TABLES, table_row
    rows, row_h, width = TABLES[family], 34, 392
    parts = [_text(x0 + 10, y0 + 24, f"Conversion table: {family}", size=18, anchor="start", display=True)]
    y = y0 + 42
    for i, fact in enumerate(rows):
        if i == highlight:
            parts.append(f'<rect x="{x0}" y="{y}" width="{width}" height="{row_h - 4}" rx="8" fill="{MARK}" fill-opacity="0.45" />')
        parts.append(_text(x0 + 14, y + 21, table_row(fact), size=16, anchor="start", bold=i == highlight))
        y += row_h
    if any(not fact[5] for fact in rows):
        parts.append(_text(x0 + 14, y + 16, "≈ means about: close enough for these problems.", size=13, anchor="start", fill=MUTED))
        y += 26
    return parts, y - y0


def unit_table_svg(family: str) -> str:
    """The question's picture: the table she picks the right row from."""
    parts, height = _unit_table(family, 14, 6)
    return _svg(420, height + 14, parts)


def unit_hint_svg(hint, step: int = 1) -> str:
    """Step 1: the right row, and whether there will be more or fewer. Step 2: the multiplication or division."""
    from .units import TABLES, number
    big, bigs, small, smalls, per, _ = TABLES[hint["family"]][hint["row"]]
    amount = Fraction(hint["amount"])
    per_text = number(per)
    width = 540
    parts, height = _unit_table(hint["family"], 74, 6, highlight=hint["row"])
    if step == 1:
        lines = [f"Use the highlighted row: 1 {big} is {per_text} {smalls}."]
        a = lambda unit: ("an " if unit[0] in "aeiou" or unit == "hour" else "a ") + unit
        lines.append(f"{a(small).capitalize()} is smaller than {a(big)}, so there will be MORE {smalls} than {bigs}: multiply."
                     if hint["from_big"] else
                     f"{a(big).capitalize()} is bigger than {a(small)}, so there will be FEWER {bigs} than {smalls}: divide.")
    else:
        lines = [f"{number(amount)} {'×' if hint['from_big'] else '÷'} {per_text} = ?"]
        if hint["rounded"]:
            lines.append("Then round to the nearest tenth: look at the hundredths digit.")
        if Fraction(per).denominator == 1 and amount.denominator == 1:
            # The same thing as a proportion problem: big over small on both sides.
            pair = f"{number(amount)}/x" if hint["from_big"] else f"x/{number(amount)}"
            lines.append(f"Or as equal fractions, {bigs} over {smalls}: 1/{per_text} = {pair}")
    caption, bottom = _captions(lines, height + 34, width, size=16)
    return _svg(width, bottom + 4, parts + caption)

# ---------- CHAIN CONVERSIONS: FRACTIONS EQUAL TO 1, UNITS CANCEL ----------
CHAIN_COLORS = (ORANGE, PURPLE, PRIME_COLORS[2], PRIME_COLORS[3])  # one color per unit, biggest first


def _display_width(text, size):
    """About how wide Baloo 2 draws text: enough to place a unit after its number and cross it out."""
    narrow, wide = set(",. "), set("mw")
    thin = set("iljtfr")
    return size * sum(0.26 if c in narrow else 0.62 if c.isdigit() else 0.36 if c in thin else 0.86 if c in wide
                      else 0.56 for c in text)


def chain_facts_svg(index: int) -> str:
    """The question's picture: the three facts in the chain, biggest unit first."""
    from .chain import CHAINS, fact_text
    family, units, pers = CHAINS[index]
    parts = [_text(24, 30, f"Conversion facts: {family}", size=18, anchor="start", display=True)]
    y = 62
    for i in range(3):
        parts.append(_text(24, y, fact_text(units[i], units[i + 1], pers[i]), size=16, anchor="start"))
        y += 30
    return _svg(440, y - 8, parts)


def chain_hint_svg(hint, step: int = 1) -> str:
    """Step 1: the chain set up, each fact a fraction turned so its unit cancels. Step 2: the units crossed out."""
    from .chain import CHAINS, steps, amount_text, unit_name
    from .units import number
    _, units, pers = CHAINS[hint["chain"]]
    amount, down = Fraction(hint["amount"]), hint["down"]
    color = {unit[0]: CHAIN_COLORS[i] for i, unit in enumerate(units)}
    goal = units[3] if down else units[0]
    size = 20
    gap = size * 0.4
    measure = lambda num, unit: _display_width(num, size) + gap + _display_width(unit, size)

    def label(n, unit):
        return number(n) if unit is None else unit[2] if unit[2] != unit[1] else unit_name(unit, n)

    def pair(cx, y, n, unit, shown=None):
        """'24 hours' centered at cx: the number in ink, the unit in its color, crossed out once it cancels."""
        num, name = shown or amount_text(n), label(n, unit)
        wn, wu = _display_width(num, size), _display_width(name, size)
        x = cx - (wn + gap + wu) / 2
        out = [_text(x, y, num, size=size, anchor="start", display=True),
               _text(x + wn + gap, y, name, size=size, anchor="start", fill=color[unit[0]], display=True)]
        if step >= 2 and unit[0] != goal[0]:
            sy = y - size * 0.32
            out.append(f'<line x1="{x + wn + gap - 3:.1f}" y1="{sy + 6:.1f}" x2="{x + wn + gap + wu + 3:.1f}" '
                       f'y2="{sy - 6:.1f}" stroke="{CROSS_COLOR}" stroke-width="3" stroke-linecap="round" />')
        return out

    fracs = steps(hint["chain"], down)
    start = units[0] if down else units[3]
    first_w = measure(amount_text(amount), label(amount, start))
    widths = [max(measure(number(t), label(t, tu)), measure(number(b), label(b, bu))) + 22 for t, tu, b, bu in fracs]
    width = max(560, round(28 + first_w + sum(36 + w for w in widths) + 28))
    bar_y = 74
    parts = pair(28 + first_w / 2, bar_y + 7, amount, start)
    x = 28 + first_w
    for (t, tu, b, bu), w in zip(fracs, widths):
        parts.append(_text(x + 18, bar_y + 7, "×", size=size, display=True))
        cx = x + 36 + w / 2
        parts += pair(cx, bar_y - 10, t, tu, number(t))
        parts.append(f'<line x1="{cx - w / 2 + 4:.1f}" y1="{bar_y}" x2="{cx + w / 2 - 4:.1f}" y2="{bar_y}" '
                     f'stroke="{INK}" stroke-width="2.5" stroke-linecap="round" />')
        parts += pair(cx, bar_y + 26, b, bu, number(b))
        x += 36 + w
    numbers = [number(pers[i]) for i in (range(3) if down else reversed(range(3)))]
    if step == 1:
        lines = ["Each fraction is one fact, so its top and bottom are equal: it's worth 1.",
                 "Multiplying by 1 changes the units, not the amount.",
                 "The unit to get rid of goes on the bottom. Same color = same unit."]
    else:
        lines = ["A unit on top cancels the same unit on the bottom, like x/x = 1.", f"Only {goal[1]} are left.",
                 f"{amount_text(amount)} {' '.join(('× ' if down else '÷ ') + n for n in numbers)} = ? {goal[1]}"]
        if 1000 in pers:
            lines.append("Each × 1000 moves the decimal point 3 places right." if down
                         else "Each ÷ 1000 moves the decimal point 3 places left.")
        elif any(Fraction(per).denominator > 1 for per in pers):
            lines.append("Tip: multiply the whole numbers first, then the decimal.")
    caption, bottom = _captions(lines, bar_y + 72, width, size=15, chars=max(76, width // 7))
    return _svg(width, bottom + 2, parts + caption)


# ---------- FRACTIONS: BARS CUT INTO PIECES ----------
def _frac_label(n, d):
    return str(n) if d == 1 else f"{n}/{d}"


def _fraction_bar(x0, y, unit_w, n, d, color, wholes_shown):
    """Whole bars side by side, each cut into d pieces, with n pieces colored."""
    out, h = [], 32
    cell = unit_w / d
    for w in range(wholes_shown):
        wx = x0 + w * unit_w
        out.append(f'<rect x="{wx:.1f}" y="{y}" width="{unit_w:.1f}" height="{h}" fill="white" stroke="{INK}" stroke-width="2" />')
        filled = max(0, min(d, n - w * d))
        if filled:
            out.append(f'<rect x="{wx:.1f}" y="{y}" width="{filled * cell:.1f}" height="{h}" fill="{color}" />')
        if cell >= 5:
            for i in range(1, d):
                out.append(f'<path d="M{wx + i * cell:.1f} {y} V{y + h}" stroke="{INK}" stroke-opacity="0.45" />')
        out.append(f'<rect x="{wx:.1f}" y="{y}" width="{unit_w:.1f}" height="{h}" fill="none" stroke="{INK}" stroke-width="2" />')
    return out


def fraction_svg(n1, d1, n2, d2, step: int = 1) -> str:
    """Step 1: the two fractions as bars, pieces of different sizes. Step 2: both cut into matching pieces."""
    width, x0, bar_w = 560, 92, 440
    lcd = d1 * d2 // gcd(d1, d2)
    wholes = max(1, ceil(max(n1 / d1, n2 / d2)))
    unit_w = bar_w / wholes
    renamed = step >= 2 and d1 != d2
    rows = ([(n1 * lcd // d1, lcd, ORANGE), (n2 * lcd // d2, lcd, PURPLE)] if renamed
            else [(n1, d1, ORANGE), (n2, d2, PURPLE)])
    title = f"{_frac_label(n1, d1)} + {_frac_label(n2, d2)}"
    parts = [_text(width / 2, 36, title, size=24, display=True)]
    y = 62
    for n, d, color in rows:
        parts.append(_text(x0 - 12, y + 23, _frac_label(n, d), size=18, anchor="end", fill=color, display=True))
        parts += _fraction_bar(x0, y, unit_w, n, d, color, max(1, ceil(n / d)))
        y += 48
    if d1 == d2:
        lines = [f"Both are already cut into {d1} pieces per whole, so the pieces match.",
                 "Add the tops, keep the bottom, then simplify if you can."]
    elif not renamed:
        lines = [f"The pieces are different sizes: 1/{d1} and 1/{d2}. You can only add matching pieces.",
                 f"Cut both into pieces that fit both bottoms: the LCM of {d1} and {d2}."]
    else:
        lines = [f"{_frac_label(n1, d1)} = {rows[0][0]}/{lcd} and {_frac_label(n2, d2)} = {rows[1][0]}/{lcd}",
                 f"Now the pieces match. Add the tops, keep the bottom {lcd}, then simplify."]
    caption, bottom = _captions(lines, y + 16, width)
    return _svg(width, bottom + 2, parts + caption)


# ---------- CIRCLES AND VOLUME: THE SHAPE, THEN THE FORMULA ----------
def _circle_parts(hint, cx, cy, R):
    unit = hint["unit"]
    ask = hint["ask"]
    backwards = "around" in hint
    parts = []
    if ask == "area":
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{MARK}" fill-opacity="0.55" stroke="{INK}" stroke-width="2.5" />')
        parts.append(_text(cx, cy + R * 0.55, "area = ?", size=17, display=True))
    else:
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="white" stroke="{ORANGE}" stroke-width="6" />')
        around = f"{_plain(Fraction(hint['around']))} {unit}" if backwards else "?"
        parts.append(_text(cx, cy - R - 14, f"circumference = {around}", size=16, fill=ORANGE, display=True))
    if backwards:
        across, label = (2 * R, "?") if ask == "diameter" else (R, "?")
        line_from = cx - R if ask == "diameter" else cx
    else:
        r = hint["r"]
        across = 2 * R if hint["given"] == "diameter" else R
        line_from = cx - R if hint["given"] == "diameter" else cx
        label = f"{2 * r if hint['given'] == 'diameter' else r} {unit}"
    parts += [f'<path d="M{line_from} {cy} H{line_from + across}" stroke="{PURPLE}" stroke-width="3.5" stroke-linecap="round" />',
              f'<circle cx="{cx}" cy="{cy}" r="4" fill="{PURPLE}" />',
              _text(line_from + across / 2, cy - 10, label, size=17, fill=PURPLE, display=True)]
    return parts


def _box_parts(hint, cx, bottom):
    unit, l, w = hint["unit"], hint["l"], hint["w"]
    h = hint.get("h")
    tall = h or max(2, hint["volume"] // (l * w))  # the drawing's height; its label stays "?" when it's the answer
    s = min(240 / (l + 0.6 * w), 150 / (tall + 0.4 * w), 24)
    fw, fh, dx, dy = l * s, tall * s, 0.6 * w * s, 0.4 * w * s
    x0 = cx - (fw + dx) / 2
    y0 = bottom - fh  # top of the front face
    parts = [
        f'<path d="M{x0:.1f} {y0:.1f} L{x0 + dx:.1f} {y0 - dy:.1f} H{x0 + fw + dx:.1f} L{x0 + fw:.1f} {y0:.1f} Z" '
        f'fill="{MARK}" fill-opacity="0.35" stroke="{INK}" stroke-width="2" stroke-linejoin="round" />',
        f'<path d="M{x0 + fw:.1f} {y0:.1f} L{x0 + fw + dx:.1f} {y0 - dy:.1f} V{bottom - dy:.1f} L{x0 + fw:.1f} {bottom:.1f} Z" '
        f'fill="{MARK}" fill-opacity="0.7" stroke="{INK}" stroke-width="2" stroke-linejoin="round" />',
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{fw:.1f}" height="{fh:.1f}" fill="{MARK}" stroke="{INK}" stroke-width="2" />',
        _text(x0 + fw / 2, bottom + 22, f"{l} {unit} long", size=15, fill=ORANGE, bold=True),
        _text(x0 + fw + dx / 2 + 8, bottom - dy / 2 + 6, f"{w} {unit} wide", size=15, anchor="start", fill=PURPLE, bold=True),
        _text(x0 - 8, y0 + fh / 2 + 5, f"{h} {unit} tall" if h else "? tall", size=15, anchor="end", fill=COOL, bold=True),
    ]
    volume = f"volume = {hint['volume']} cubic {unit}" if not h else "volume = ?"
    parts.append(_text(cx, bottom + 48, volume, size=16, display=True))
    return parts


def _cylinder_parts(hint, cx, top):
    unit, r, h = hint["unit"], hint["r"], hint["h"]
    rx, ry, H = 74, 18, 120
    bottom = top + H
    parts = [
        f'<path d="M{cx - rx} {top} V{bottom} A{rx} {ry} 0 0 0 {cx + rx} {bottom} V{top}" fill="{COOL}" fill-opacity="0.18" '
        f'stroke="{INK}" stroke-width="2" />',
        f'<path d="M{cx - rx} {bottom} A{rx} {ry} 0 0 1 {cx + rx} {bottom}" fill="none" stroke="{INK}" stroke-width="1.5" '
        f'stroke-dasharray="5 4" />',
        f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" fill="{MARK}" stroke="{INK}" stroke-width="2" />',
    ]
    across = 2 * rx if hint["given"] == "diameter" else rx
    start = cx - rx if hint["given"] == "diameter" else cx
    label = f"{2 * r if hint['given'] == 'diameter' else r} {unit}"
    parts += [f'<path d="M{start} {top} H{start + across}" stroke="{PURPLE}" stroke-width="3" stroke-linecap="round" />',
              f'<circle cx="{cx}" cy="{top}" r="3.5" fill="{PURPLE}" />',
              _text(start + across / 2, top - ry - 8, label, size=16, fill=PURPLE, display=True),
              f'<path d="M{cx + rx + 14} {top} V{bottom}" stroke="{COOL}" stroke-width="2.5" />',
              f'<path d="M{cx + rx + 8} {top} H{cx + rx + 20} M{cx + rx + 8} {bottom} H{cx + rx + 20}" stroke="{COOL}" stroke-width="2.5" />',
              _text(cx + rx + 26, top + H / 2 + 5, f"{h} {unit} tall", size=15, anchor="start", fill=COOL, bold=True),
              _text(cx, top + H / 2 + 14, "volume = ?", size=15, bold=True)]
    return parts


def _shape_parts(hint, width):
    """The shape with its measurements, and how far down it reaches."""
    shape = hint["shape"]
    if shape == "circle":
        return _circle_parts(hint, width / 2, 126, 86), 224
    if shape == "box":
        return _box_parts(hint, width / 2, 196), 254
    return _cylinder_parts(hint, width / 2 - 30, 50), 214


def _shape_lines(hint, step):
    """What the hint says: the formula first, then the numbers to multiply with a ? for the answer."""
    from .geometry import number, PI
    shape, ask, unit = hint["shape"], hint["ask"], hint["unit"]
    if shape == "circle" and "around" in hint:
        around = Fraction(hint["around"])
        if step == 1:
            lines = ["Circumference = π × diameter, so diameter = circumference ÷ π",
                     f"Going around is a bit more than 3 diameters, so the diameter is a bit less than "
                     f"{number(around)} ÷ 3."]
        else:
            lines = [f"{number(around)} ÷ 3.14 = ?",
                     f"Tip: move both decimal points 2 places right first: {number(around * 100)} ÷ 314."]
        if ask == "radius":
            lines.append("Then the radius is half the diameter.")
        return lines
    if shape == "circle":
        r = hint["r"]
        if hint["given"] == "diameter":
            radius = f"The radius is half the diameter: {2 * r} ÷ 2 = {r} {unit}."
            diameter = f"The diameter is {2 * r} {unit}."
        else:
            radius = f"The radius is {r} {unit}."
            diameter = f"The diameter is 2 × the radius: 2 × {r} = {2 * r} {unit}."
        if ask == "area":
            if step == 1:
                return ["Area of a circle = π × radius × radius", radius,
                        "A circle holds a bit more than 3 squares that are radius × radius."]
            return [f"3.14 × {r} × {r} = ?", f"Do {r} × {r} = {r * r} first, then {r * r} × 3.14.",
                    f"Area is in square {unit}."]
        if step == 1:
            return ["Circumference = π × diameter (the distance across, through the middle)", diameter,
                    "Going around takes a bit more than 3 diameters."]
        return [f"3.14 × {2 * r} = ?", f"Tip: 3 × {2 * r} = {6 * r}, then add 0.14 × {2 * r}."]
    if shape == "box":
        l, w = hint["l"], hint["w"]
        if ask == "volume":
            if step == 1:
                return ["Volume = length × width × height",
                        "It's how many 1-unit cubes fill the box: one bottom layer, stacked up."]
            return [f"Bottom layer: {l} × {w} = {l * w} cubes", f"{hint['h']} layers: {l * w} × {hint['h']} = ?"]
        if step == 1:
            return ["Volume = length × width × height",
                    f"Bottom layer: {l} × {w} = {l * w} cubes. The height is how many layers."]
        return [f"How many layers of {l * w} cubes make {hint['volume']}?", f"{hint['volume']} ÷ {l * w} = ?"]
    r, h = hint["r"], hint["h"]
    radius = (f"The radius is half the diameter: {2 * r} ÷ 2 = {r} {unit}." if hint["given"] == "diameter"
              else f"The radius is {r} {unit}.")
    if step == 1:
        return ["Volume of a cylinder = the circle on the bottom × the height",
                "The circle's area = π × radius × radius", radius]
    bottom = number(PI * r * r)
    return [f"Bottom circle: 3.14 × {r} × {r} = {bottom} square {unit}",
            f"Stack it {h} {unit} high: {bottom} × {h} = ?"]


def shape_svg(hint, step: int = 0) -> str:
    """Step 0 is the question's picture; hints 1 and 2 add the formula, then the numbers to multiply."""
    width = 440 if step == 0 else 540
    parts, bottom = _shape_parts(hint, width)
    if step == 0:
        return _svg(width, bottom + 12, parts)
    caption, end = _captions(_shape_lines(hint, step), bottom + 30, width)
    return _svg(width, end + 2, parts + caption)


# ---------- WHICH PICTURE, AND HOW MANY STEPS ----------
def hint_steps(hint) -> int:
    """How many hints a problem has; each one shows a bit more."""
    if not hint:
        return 1
    kind = hint.get("kind")
    if kind == "dots":
        return 2 if times_trick(hint["a"], hint["b"]) else 1
    if kind == "split":
        return 2 if hint["b"] % 10 else 1
    if kind == "scale":
        return max(1, len(balance.solve(hint["L"], hint["R"])) - 1)
    if kind == "fraction":
        return 2 if hint["d1"] != hint["d2"] else 1
    return {"venn": 3, "percent": 2, "slope": 2, "intercept": 3, "proportion": 2, "unit": 2, "chain": 2,
            "percent_back": 2, "interest": 2, "shape": 2}.get(kind, 1)


def build_svg(hint, step: int = 1) -> str:
    if not hint:
        return ""
    kind = hint.get("kind")
    if kind == "dots":
        return dot_grid_svg(hint["a"], hint["b"], step)
    if kind == "convert":
        return convert_svg(hint["from"], hint["to"], hint["value"])
    if kind == "missing":
        return missing_factor_svg(hint["a"], hint["total"])
    if kind == "split":
        return split_times_svg(hint["a"], hint["b"], step)
    if kind == "blocks":
        return base_ten_svg(hint["a"], hint["b"], hint["op"])
    if kind == "venn":
        return factor_bins_svg(hint["a"], hint["b"], step, hint.get("goal"))
    if kind == "percent":
        return percent_bar_svg(hint["whole"], hint.get("pct"), hint.get("part"), hint.get("sign", 1), step,
                               hint.get("note"), hint.get("money", True))
    if kind == "percent_back":
        return percent_back_svg(hint["paid"], hint["pct"], hint["sign"], step)
    if kind == "interest":
        return interest_svg(hint["p"], hint["r"], hint["t"], step)
    if kind == "scale":
        return balance_svg(hint["L"], hint["R"], step)
    if kind == "slope":
        return slope_svg(hint["x1"], hint["y1"], hint["x2"], hint["y2"], step)
    if kind == "fraction":
        return fraction_svg(hint["n1"], hint["d1"], hint["n2"], hint["d2"], step)
    if kind == "read_line":
        return read_line_svg(hint["m"], hint["b"], hint["ask"])
    if kind == "intercept":
        return intercept_svg(hint["m"], hint["px"], hint["py"], step)
    if kind == "proportion":
        return proportion_svg(hint["values"], hint["missing"], step)
    if kind == "unit":
        return unit_hint_svg(hint, step)
    if kind == "chain":
        return chain_hint_svg(hint, step)
    if kind == "shape":
        return shape_svg(hint, step)
    return ""
