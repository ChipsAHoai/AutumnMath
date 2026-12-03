"""Lines in y = mx + b form, answered in pieces: the slope first, then b (where the line crosses the y-axis).
Each piece is its own question, like the LCM follow-ups, and the finished equation is shown at the end."""
import random
from fractions import Fraction

# Slopes that are fractions; kept small so the points stay on the grid.
FRACTION_SLOPES = [Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-3, 2),
                   Fraction(1, 3), Fraction(-2, 3), Fraction(2, 3), Fraction(-1, 3)]
ANSWER_TIP = "Enter a whole number or a fraction, like -3 or 1/2."


def signed(n) -> str:
    """A number for display, with a real minus sign: −3, 1/2, −2/3."""
    n = Fraction(n)
    return f"−{-n}" if n < 0 else str(n)


def line_text(m, b) -> str:
    """y = 2x − 3, y = −x + 4, y = (1/2)x, written the way a textbook would."""
    m, b = Fraction(m), Fraction(b)
    if m == 1:
        mx = "x"
    elif m == -1:
        mx = "−x"
    else:
        mx = f"{signed(m)}x"
    rest = "" if b == 0 else f" + {b}" if b > 0 else f" − {-b}"
    return f"y = {mx}{rest}"


def _slope():
    if random.random() < 0.5:
        return random.choice(FRACTION_SLOPES)
    return Fraction(random.choice([n for n in range(-5, 6) if n != 0]))


def _as_answer(value):
    """Whole numbers stay ints; fractions are saved as text, the way follow-ups store them."""
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def read_line(quiz):
    """Read the slope and b straight off an equation."""
    m, b = _slope(), random.randint(-9, 9)
    eq = line_text(m, b)
    quiz.question = f"Look at the line {eq}. What is its slope (m)? {ANSWER_TIP}"
    quiz.solution = m if m.denominator > 1 else m.numerator
    quiz.hint = {"kind": "read_line", "m": str(m), "b": b, "ask": "m"}
    quiz.follow_up_questions = [{
        "question": f"The line {eq} has slope {signed(m)}. What is b, where it crosses the y-axis? {ANSWER_TIP}",
        "solution": _as_answer(b),
        "hint": {"kind": "read_line", "m": str(m), "b": b, "ask": "b"},
        "after": f"✅ Yes! {eq} has slope {signed(m)} and crosses the y-axis at {signed(b)}.",
    }]


def two_points(quiz):
    """Find the slope from two points, then b by putting one point into y = mx + b."""
    m, b, [(x1, y1), (x2, y2)] = _line_with_points(2)
    points = f"({x1}, {y1}) and ({x2}, {y2})"
    quiz.question = f"A line goes through {points}. What is its slope? {ANSWER_TIP}"
    quiz.solution = m if m.denominator > 1 else m.numerator
    quiz.hint = {"kind": "slope", "x1": x1, "y1": y1, "x2": x2, "y2": y2}
    quiz.follow_up_questions = [{
        "question": f"The line through {points} has slope {signed(m)}. "
                    f"In y = mx + b, what is b? {ANSWER_TIP}",
        "solution": _as_answer(b),
        "hint": {"kind": "intercept", "m": str(m), "px": x1, "py": y1},
        "after": f"✅ So the line is {line_text(m, b)}",
    }]


def _line_with_points(count):
    """A slope, a whole-number b, and `count` points on the line that land on grid crossings."""
    while True:
        m, b = _slope(), random.randint(-6, 6)
        # x a multiple of the slope's bottom number keeps every y whole; x = 0 would give b away.
        xs = [x for x in range(-8, 9) if x and x % m.denominator == 0 and abs(m * x + b) <= 9]
        if len(xs) >= count:
            return m, b, [(x, int(m * x + b)) for x in random.sample(xs, count)]


def point_slope(quiz):
    """Given the slope and one point, find b."""
    m, b, [(x, y)] = _line_with_points(1)
    quiz.question = f"A line has slope {signed(m)} and goes through ({x}, {y}). In y = mx + b, what is b? {ANSWER_TIP}"
    quiz.solution = b
    quiz.hint = {"kind": "intercept", "m": str(m), "px": x, "py": y}
    quiz.after_correct = f"✅ So the line is {line_text(m, b)}"


def from_graph(quiz):
    """Read a line off the grid: the slope from two marked points, then b where it crosses the y-axis."""
    from .visuals import line_graph_svg
    m, b, [(x1, y1), (x2, y2)] = _line_with_points(2)
    quiz.question = f"Look at the line on the graph. What is its slope? {ANSWER_TIP}"
    quiz.question_svg = line_graph_svg(x1, y1, x2, y2)
    quiz.solution = m if m.denominator > 1 else m.numerator
    quiz.hint = {"kind": "slope", "x1": x1, "y1": y1, "x2": x2, "y2": y2}
    quiz.follow_up_questions = [{
        "question": f"The line on the graph has slope {signed(m)}. Where does it cross the y-axis? "
                    f"In y = mx + b, what is b? {ANSWER_TIP}",
        "solution": b,
        "hint": {"kind": "intercept", "m": str(m), "px": x1, "py": y1},
        "after": f"✅ So the line is {line_text(m, b)}",
    }]


def generate(quiz):
    # Weighted toward point-and-slope and graph problems; reading an equation is the warm-up.
    roll = random.random()
    if roll < 0.1:
        read_line(quiz)
    elif roll < 0.4:
        two_points(quiz)
    elif roll < 0.7:
        point_slope(quiz)
    else:
        from_graph(quiz)
    quiz.clear_plot()
