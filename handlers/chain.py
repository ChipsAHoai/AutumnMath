"""Chain conversions: three conversion facts in a row, like 3 days = ? seconds (days → hours → minutes → seconds).
Each fact is a fraction equal to 1, turned so the unit to get rid of is on the bottom and cancels.
The question shows the three facts; the hints set up the chain, then cancel the units."""
import random
from fractions import Fraction

from .units import number

# Each chain: what it measures, four units from biggest to smallest as (one, many, short), and the three
# "how many of the next unit in one of these" numbers. Metric units get their symbols in the picture.
CHAINS = [
    ("time", [("day", "days", "days"), ("hour", "hours", "hours"), ("minute", "minutes", "minutes"),
              ("second", "seconds", "seconds")], [24, 60, 60]),
    ("time", [("week", "weeks", "weeks"), ("day", "days", "days"), ("hour", "hours", "hours"),
              ("minute", "minutes", "minutes")], [7, 24, 60]),
    ("volume", [("gallon", "gallons", "gallons"), ("quart", "quarts", "quarts"), ("pint", "pints", "pints"),
                ("cup", "cups", "cups")], [4, 2, 2]),
    ("length", [("yard", "yards", "yards"), ("foot", "feet", "feet"), ("inch", "inches", "inches"),
                ("centimeter", "centimeters", "cm")], [3, 12, Fraction("2.54")]),
    ("metric length", [("kilometer", "kilometers", "km"), ("meter", "meters", "m"),
                       ("centimeter", "centimeters", "cm"), ("millimeter", "millimeters", "mm")], [1000, 100, 10]),
    ("metric mass", [("kilogram", "kilograms", "kg"), ("gram", "grams", "g"), ("milligram", "milligrams", "mg"),
                     ("microgram", "micrograms", "µg")], [1000, 1000, 1000]),
    ("metric mass", [("gram", "grams", "g"), ("milligram", "milligrams", "mg"), ("microgram", "micrograms", "µg"),
                     ("nanogram", "nanograms", "ng")], [1000, 1000, 1000]),
]


def amount_text(x) -> str:
    """172,800 or 0.25: commas in big numbers so they can be read."""
    x = Fraction(x)
    if x.denominator == 1:
        return f"{x.numerator:,}"
    whole, _, rest = number(x).partition(".")
    return f"{int(whole):,}.{rest}"


def unit_name(unit, amount) -> str:
    return unit[0] if Fraction(amount) == 1 else unit[1]


def fact_text(big, small, per) -> str:
    """1 kilogram (kg) = 1000 grams (g); symbols only for metric units."""
    def named(unit, n):
        name = unit_name(unit, n)
        return f"{name} ({unit[2]})" if unit[2] not in (unit[0], unit[1]) else name
    return f"1 {named(big, 1)} = {number(per)} {named(small, per)}"


def steps(chain_index, down):
    """The three fractions in order, each (top amount, top unit, bottom amount, bottom unit)."""
    _, units, pers = CHAINS[chain_index]
    pairs = [(units[i], units[i + 1], pers[i]) for i in range(3)]
    if down:  # big to small: many small ones on top
        return [(per, small, 1, big) for big, small, per in pairs]
    return [(1, big, per, small) for big, small, per in reversed(pairs)]


def generate(quiz):
    from .visuals import chain_facts_svg
    index = random.randrange(len(CHAINS))
    family, units, pers = CHAINS[index]
    product = pers[0] * pers[1] * pers[2]
    exact_only = all(Fraction(p).denominator == 1 for p in pers)
    # Going down multiplies, so start small. Going up divides, so pick a friendly answer and work backwards.
    down = not exact_only or random.random() < 0.5
    if down:
        amount = random.randint(2, 4 if units[0][0] == "week" else 9)
    else:
        answers = [2, 3, 4, 5, 6, 7, 8, 9, Fraction(1, 2)]
        if family.startswith("metric"):
            answers += [Fraction(1, 4), Fraction(1, 5), Fraction(1, 20), Fraction(3, 4), Fraction(5, 2)]
        answer = random.choice([a for a in answers if (a * product).denominator == 1])
        amount = answer * product
    answer = amount * product if down else amount / product
    start, goal = (units[0], units[3]) if down else (units[3], units[0])
    quiz.question = (f"Chain conversion: {amount_text(amount)} {unit_name(start, amount)} = "
                     f"how many {goal[1]}? Use all three facts.")
    quiz.solution = answer
    quiz.question_svg = chain_facts_svg(index)
    quiz.hint = {"kind": "chain", "chain": index, "amount": str(amount), "down": down}
    quiz.clear_plot()
