"""Circles and volume, with π ≈ 3.14: a circle's area and circumference, the volume of a box or a cylinder,
and problems worked backwards (the diameter from the distance around, a box's height from its volume).
The question shows the shape with its measurements; the hints give the formula, then the numbers to multiply."""
import random
from fractions import Fraction

PI = Fraction("3.14")
# short name: (long name, area unit, volume unit)
UNITS = {"cm": ("centimeters", "square centimeters", "cubic centimeters"),
         "in": ("inches", "square inches", "cubic inches"),
         "ft": ("feet", "square feet", "cubic feet"),
         "m": ("meters", "square meters", "cubic meters")}
PI_TIP = "Use π ≈ 3.14."

# Things to measure in the stories, each with units that make sense for its size.
CIRCLES = (("a pizza", ("in",)), ("a round table", ("in", "ft")), ("a clock face", ("cm", "in")),
           ("a round rug", ("ft", "m")), ("a circle", ("cm", "in", "m")))
CYLINDERS = (("a can of soup", ("cm",)), ("a round fish tank", ("in",)), ("a water tank", ("ft", "m")),
             ("a candle", ("cm", "in")))
BOXES = (("a box", ("cm", "in")), ("a fish tank", ("in",)), ("a toy chest", ("in",)), ("a sandbox", ("ft",)))


def _pick(things):
    """A thing and a unit for it: (Thing, short unit, long unit, area unit, volume unit)."""
    name, units = random.choice(things)
    unit = random.choice(units)
    return (name[0].upper() + name[1:], unit, *UNITS[unit])


def number(x) -> str:
    """153.86, 25, 0.5: a plain decimal."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{float(x):g}"


def generate(quiz):
    from .visuals import shape_svg
    roll = random.random()
    if roll < 0.22:
        hint = circle_area(quiz)
    elif roll < 0.40:
        hint = circumference(quiz)
    elif roll < 0.55:
        hint = circle_backwards(quiz)
    elif roll < 0.72:
        hint = box_volume(quiz)
    elif roll < 0.85:
        hint = box_backwards(quiz)
    else:
        hint = cylinder_volume(quiz)
    quiz.hint = hint
    quiz.question_svg = shape_svg(hint)
    quiz.clear_plot()


def _given(r):
    """Half the time the problem gives the diameter instead of the radius."""
    return random.choice(("radius", "diameter")), r


def circle_area(quiz):
    thing, unit, _, square, _ = _pick(CIRCLES)
    given, r = _given(random.randint(2, 10))
    size = r if given == "radius" else 2 * r
    quiz.question = (f"{thing} has a {given} of {size} {unit}. "
                     f"What is its area, in {square}? {PI_TIP}")
    quiz.solution = PI * r * r
    return {"kind": "shape", "shape": "circle", "ask": "area", "given": given, "r": r, "unit": unit}


def circumference(quiz):
    thing, unit, long, _, _ = _pick(CIRCLES)
    given, r = _given(random.randint(2, 12))
    size = r if given == "radius" else 2 * r
    quiz.question = (f"{thing} has a {given} of {size} {unit}. "
                     f"What is its circumference (the distance around), in {long}? {PI_TIP}")
    quiz.solution = PI * 2 * r
    return {"kind": "shape", "shape": "circle", "ask": "circumference", "given": given, "r": r, "unit": unit}


def circle_backwards(quiz):
    """The distance around is given; find the distance across (or half of it)."""
    thing, unit, long, _, _ = _pick(CIRCLES)
    d = random.randint(2, 20)
    ask = random.choice(("diameter", "diameter", "radius")) if d % 2 == 0 else "diameter"
    around = PI * d
    quiz.question = (f"The circumference (distance around) of {thing[0].lower() + thing[1:]} is {number(around)} {unit}. "
                     f"What is its {ask}, in {long}? {PI_TIP}")
    quiz.solution = d if ask == "diameter" else d // 2
    return {"kind": "shape", "shape": "circle", "ask": ask, "around": str(around), "unit": unit}


def box_volume(quiz):
    thing, unit, _, _, cubic = _pick(BOXES)
    l, w, h = random.randint(3, 12), random.randint(2, 9), random.randint(2, 9)
    quiz.question = (f"{thing} is {l} {unit} long, {w} {unit} wide, and {h} {unit} tall. "
                     f"What is its volume, in {cubic}?")
    quiz.solution = l * w * h
    return {"kind": "shape", "shape": "box", "ask": "volume", "l": l, "w": w, "h": h, "unit": unit}


def box_backwards(quiz):
    thing, unit, long, _, cubic = _pick(BOXES)
    l, w = random.randint(3, 12), random.randint(2, 9)
    h = random.choice([n for n in range(2, 13) if n != l * w])  # the bottom layer's count in the hint isn't the answer
    quiz.question = (f"{thing} holds {l * w * h} {cubic}. It is {l} {unit} long and "
                     f"{w} {unit} wide. How tall is it, in {long}?")
    quiz.solution = h
    return {"kind": "shape", "shape": "box", "ask": "height", "l": l, "w": w, "volume": l * w * h, "unit": unit}


def cylinder_volume(quiz):
    thing, unit, _, _, cubic = _pick(CYLINDERS)
    r, h = random.randint(1, 6), random.randint(2, 10)
    given = "radius" if random.random() < 0.7 else "diameter"
    size = r if given == "radius" else 2 * r
    quiz.question = (f"{thing} is a cylinder with a {given} of {size} {unit} and a "
                     f"height of {h} {unit}. What is its volume, in {cubic}? {PI_TIP}")
    quiz.solution = PI * r * r * h
    return {"kind": "shape", "shape": "cylinder", "ask": "volume", "given": given, "r": r, "h": h, "unit": unit}
