"""Unit conversions with a conversion table: "48 inches = ? feet", "6 centimeters = ? inches".
The question shows the table for that kind of measurement, so part of the job is picking the right row."""
import random
from fractions import Fraction

# Each kind of measurement: (big unit, its plural, small unit, its plural, how many small in one big, exact?)
TABLES = {
    "length": [
        ("foot", "feet", "inch", "inches", 12, True),
        ("yard", "yards", "foot", "feet", 3, True),
        ("meter", "meters", "centimeter", "centimeters", 100, True),
        ("kilometer", "kilometers", "meter", "meters", 1000, True),
        ("inch", "inches", "centimeter", "centimeters", "2.54", True),
        ("mile", "miles", "kilometer", "kilometers", "1.6", False),
    ],
    "weight": [
        ("pound", "pounds", "ounce", "ounces", 16, True),
        ("kilogram", "kilograms", "gram", "grams", 1000, True),
        ("kilogram", "kilograms", "pound", "pounds", "2.2", False),
    ],
    "volume": [
        ("gallon", "gallons", "quart", "quarts", 4, True),
        ("quart", "quarts", "pint", "pints", 2, True),
        ("pint", "pints", "cup", "cups", 2, True),
    ],
    "time": [
        ("week", "weeks", "day", "days", 7, True),
        ("day", "days", "hour", "hours", 24, True),
        ("hour", "hours", "minute", "minutes", 60, True),
        ("minute", "minutes", "second", "seconds", 60, True),
    ],
}


def number(x) -> str:
    """2.5, 12.7, 36: a plain decimal, never a fraction."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{float(x):g}"


def table_row(fact) -> str:
    big, _, _, smalls, per, exact = fact
    return f"1 {big} {'=' if exact else '≈'} {number(per)} {smalls}"


def nearest_tenth(x: Fraction) -> Fraction:
    return Fraction(int(x * 10 + Fraction(1, 2)), 10)


def _halves_and_quarters(per):
    """Amounts up to 12, in halves or quarters, that times `per` come out whole."""
    return [Fraction(n, d) for d in (1, 2, 4) for n in range(1, 12 * d + 1)
            if Fraction(n, d).denominator == d and (Fraction(n, d) * per).denominator == 1]


def generate(quiz):
    from .visuals import unit_table_svg
    family = random.choice(list(TABLES))
    row = random.randrange(len(TABLES[family]))
    big, bigs, small, smalls, per, _ = TABLES[family][row]
    per = Fraction(per)
    from_big = random.random() < 0.5
    if per.denominator == 1:
        # Whole-number facts give exact answers: 2.5 feet = 30 inches, 30 inches = 2.5 feet.
        big_amount = random.choice(_halves_and_quarters(per))
        amount = big_amount if from_big else big_amount * per
    else:
        # Decimal facts like 1 inch = 2.54 centimeters: whole amounts, answers rounded to a tenth.
        amount = Fraction(random.randint(2, 12 if from_big else 30))
    exact = amount * per if from_big else amount / per
    answer = exact if exact == nearest_tenth(exact) or per.denominator == 1 else nearest_tenth(exact)
    rounded = answer != exact
    unit_from = (big if amount == 1 else bigs) if from_big else (small if amount == 1 else smalls)
    unit_to = smalls if from_big else bigs
    quiz.question = (f"Use the conversion table. {number(amount)} {unit_from} = how many {unit_to}?"
                     + (" Round to the nearest tenth." if rounded else ""))
    quiz.solution = answer
    quiz.question_svg = unit_table_svg(family)
    quiz.hint = {"kind": "unit", "family": family, "row": row, "amount": str(amount),
                 "from_big": from_big, "rounded": rounded}
    quiz.clear_plot()
