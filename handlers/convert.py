"""Fractions, decimals and percents: turn one into the other two, in two steps.

From a fraction (3/11): the percent, then the decimal. Fractions that don't come out even are rounded,
the percent to the nearest tenth (27.3%) and the decimal to the nearest thousandth (0.273).
From a percent (23%): the fraction in simplest form, then the decimal.
From a decimal (0.35): the fraction in simplest form, then the percent.

The question says which form to write: one asking for a fraction says "simplest form", and the page
checks the answer is a fraction in lowest terms; one asking for a decimal or percent takes no fraction.
"""
import random
from fractions import Fraction
from math import floor, gcd

SIMPLEST = "Use simplest form (like 3/4)."
PERCENT = "Enter the percent as a number (like 25)."
DECIMAL = "Enter the decimal (like 0.25)."
ROUND_PERCENT = "Round to the nearest tenth of a percent."
ROUND_DECIMAL = "Round to the nearest thousandth."

EVEN = (2, 4, 5, 8, 10, 20, 25, 40, 50)  # come out even in 3 decimal places or fewer
REPEATING = (3, 6, 7, 9, 11, 12, 15)     # go on forever, so they get rounded
HALVES = (12.5, 37.5, 62.5, 87.5)        # percents with a half: 12.5% = 1/8


def rounded(value: Fraction, places: int) -> Fraction:
    """value rounded to places decimal places, halves up, still exact."""
    scale = 10 ** places
    return Fraction(floor(value * scale + Fraction(1, 2)), scale)


def is_exact(value: Fraction, places: int) -> bool:
    return (value * 10 ** places).denominator == 1


def decimal_text(value: Fraction) -> str:
    """0.375, 0.2, 27.3: as few places as it needs (values here have at most 3)."""
    text = f"{float(value):.3f}".rstrip("0").rstrip(".")
    return text or "0"


def fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def generate(quiz):
    roll = random.random()
    if roll < 0.45:
        from_fraction(quiz)
    elif roll < 0.8:
        from_percent(quiz)
    else:
        from_decimal(quiz)
    quiz.clear_plot()


def hint(start, goal, shown):
    return {"kind": "convert", "from": start, "to": goal, "value": shown}


def from_fraction(quiz):
    den = random.choice(EVEN if random.random() < 0.55 else REPEATING)
    num = random.choice([n for n in range(1, den) if gcd(n, den) == 1])
    value = Fraction(num, den)
    shown = fraction_text(value)
    exact = is_exact(value, 3)
    percent, decimal = rounded(value * 100, 1), rounded(value, 3)
    quiz.question = f"What is {shown} as a percent? {'' if exact else ROUND_PERCENT + ' '}{PERCENT}"
    quiz.solution = percent
    quiz.hint = hint("fraction", "percent", shown)
    about = "is" if exact else "is about"
    quiz.follow_up_questions = [{
        "question": f"{shown} {about} {decimal_text(percent)}%. Now write {shown} as a decimal. "
                    f"{'' if exact else ROUND_DECIMAL + ' '}{DECIMAL}",
        "solution": str(decimal),
        "hint": hint("fraction", "decimal", shown),
    }]


def from_percent(quiz):
    if random.random() < 0.15:
        pct = Fraction(str(random.choice(HALVES)))
    else:
        pct = Fraction(random.choice([p for p in range(1, 100) if p % 10 or random.random() < 0.3]))
    shown = f"{decimal_text(pct)}%"
    value = pct / 100
    quiz.question = f"Write {shown} as a fraction. {SIMPLEST}"
    quiz.solution = value
    quiz.hint = hint("percent", "fraction", shown)
    quiz.follow_up_questions = [{
        "question": f"{shown} = {fraction_text(value)}. Now write {shown} as a decimal. {DECIMAL}",
        "solution": str(value),
        "hint": hint("percent", "decimal", shown),
    }]


def from_decimal(quiz):
    den = random.choice(EVEN + (100,))
    num = random.choice([n for n in range(1, den) if gcd(n, den) == 1])
    value = Fraction(num, den)
    shown = decimal_text(value)
    quiz.question = f"Write {shown} as a fraction. {SIMPLEST}"
    quiz.solution = value
    quiz.hint = hint("decimal", "fraction", shown)
    quiz.follow_up_questions = [{
        "question": f"{shown} = {fraction_text(value)}. Now write {shown} as a percent. {PERCENT}",
        "solution": str(value * 100),
        "hint": hint("decimal", "percent", shown),
    }]
