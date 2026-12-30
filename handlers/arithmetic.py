import random
import re


def vertical_question(question):
    """Align place values in addition/subtraction, including restored questions."""
    match = re.fullmatch(r"(\d+) ([+-]) (\d+) = \?", question)
    if not match:
        return question
    first, operator, second = match.groups()
    if operator == '+' and len(second) > len(first):
        first, second = second, first
    width = max(len(first), len(second))
    return f"  {first:>{width}}\n{operator} {second:>{width}}\n{'─' * (width + 2)}"


def restore_hint(quiz):
    """Rebuild the picture hint for a question saved before hints existed."""
    match = re.fullmatch(r"(\d+) ([+×-]) (\d+) = \?", quiz.question)
    if not match:
        return
    x, operator, y = int(match[1]), match[2], int(match[3])
    if operator == "×":
        quiz.hint = {"kind": "dots", "a": x, "b": y}
    else:
        quiz.hint = {"kind": "blocks", "a": x, "b": y, "op": operator}


def plus(quiz):
    x, y = random.randint(1, 100), random.randint(1, 100)
    quiz.solution = x + y
    quiz.question = f"{x} + {y} = ?"
    quiz.hint = {"kind": "blocks", "a": x, "b": y, "op": "+"}
    quiz.clear_plot()


def minus(quiz):
    x = random.randint(1, 100)
    y = random.randint(1, x)
    quiz.solution = x - y
    quiz.question = f"{x} - {y} = ?"
    quiz.hint = {"kind": "blocks", "a": x, "b": y, "op": "-"}
    quiz.clear_plot()


def pick_table(quiz):
    """The times table for this problem, or None: one table, or one picked from a list like [3, 4] evenly or a
    dict like {3: 2, 6: 3} by weight."""
    table = getattr(quiz, "times_table", None)
    if isinstance(table, dict):
        return random.choices(list(table), weights=list(table.values()))[0]
    if isinstance(table, (list, tuple)):
        return random.choice(table)
    return table


def times(quiz):
    table = pick_table(quiz)
    backwards = random.random() < getattr(quiz, "missing_factor", 0)
    # Facts use multiplication_range; a straight × problem can use a bigger multiply_range (like 8 × 65).
    big = getattr(quiz, "multiply_range", None)
    lower, upper = quiz.multiplication_range if backwards or not big else big
    if table:
        # The table goes on either side so both orders get learned.
        x, y = table, random.randint(lower, upper)
        if random.random() < 0.5:
            x, y = y, x
    else:
        x, y = random.randint(lower, upper), random.randint(lower, upper)
    if backwards:
        # The table's number is shown, the other factor is the answer. "4 × __ = 28"
        known, missing = (x, y) if x == table or not table else (y, x)
        quiz.solution = missing
        quiz.question = f"{known} × __ = {x * y}" if known == x else f"__ × {known} = {x * y}"
        quiz.hint = {"kind": "missing", "a": known, "total": x * y}
    else:
        quiz.solution = x * y
        quiz.question = f"{x} × {y} = ?"
        small, other = sorted((x, y))
        # A two-digit number is broken apart into tens and ones (8 × 65 = 8 × 60 + 8 × 5); facts get dots.
        quiz.hint = ({"kind": "split", "a": small, "b": other} if big and other >= 10 and small < 10
                     else {"kind": "dots", "a": x, "b": y})
    quiz.clear_plot()


def divide(quiz):
    """A division fact written as a fraction, 28/4 = ? (shown as 28 over a bar over 4, not with ÷). With times
    tables, it divides by one of them and the answer comes from multiplication_range."""
    table = pick_table(quiz)
    if table:
        divisor, answer = table, random.randint(*quiz.multiplication_range)
    else:
        divisor, answer = random.randint(2, 12), random.randint(2, 9)
    quiz.solution = answer
    quiz.question = f"{divisor * answer}/{divisor} = ?"
    quiz.hint = {"kind": "missing", "a": divisor, "total": divisor * answer}
    quiz.clear_plot()
