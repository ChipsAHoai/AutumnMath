"""Proportions like 5/x = 4/12: two equal fractions with one number missing, in any of the four spots.
Both fractions are the same fraction scaled up, so the missing number is always whole."""
import random
from math import gcd

# Positions in a/b = c/d. The number diagonally across from x is what x gets multiplied by.
POSITIONS = ("a", "b", "c", "d")


def proportion_text(values, missing):
    """'5/x = 4/12', with x in the missing spot."""
    a, b, c, d = ("x" if i == missing else str(v) for i, v in enumerate(values))
    return f"{a}/{b} = {c}/{d}"


def generate(quiz):
    while True:
        bottom = random.randint(2, 9)
        top = random.choice([n for n in range(1, 2 * bottom) if gcd(n, bottom) == 1 and n != bottom])
        k1, k2 = random.sample(range(1, 9), 2)
        values = [top * k1, bottom * k1, top * k2, bottom * k2]
        missing = random.randrange(4)
        # x times 1 would leave nothing to solve, so the number across from x is at least 2.
        if values[3 - missing] >= 2 and max(values) <= 72:
            break
    quiz.question = f"Solve for x: {proportion_text(values, missing)}"
    quiz.solution = values[missing]
    shown = [None if i == missing else v for i, v in enumerate(values)]
    quiz.hint = {"kind": "proportion", "values": shown, "missing": missing}
    quiz.clear_plot()
