import random
from fractions import Fraction

from .balance import X, K, FX, G, D


def _term(n):
    """Format a constant that follows another term: '+ 5' or '- 5'."""
    return f"+ {n}" if n >= 0 else f"- {-n}"


def generate(quiz):
    formats = ["a(x+b)=cx+d", "a(x-b)+c=d(x+e)", "(x+b)/a=c", "p/q x+b=c", "ax+b=c frac",
               "-a(x-b)=c", "(x+b)/a=(x+d)/c", "b-ax=cx+d"]
    # The last three (a minus outside parentheses, a fraction on each side, a minus x) come up twice as often.
    quiz.algebra_format = random.choices(formats, weights=[1, 1, 1, 1, 1, 2, 2, 2])[0]

    if quiz.algebra_format == "a(x+b)=cx+d":
        # a(x + b) = cx + d  ->  distribute, then collect x on one side
        quiz.d = 0
        while quiz.d == 0:
            x_val = random.randint(-10, 12)
            quiz.a = random.randint(2, 9)
            quiz.b = random.choice([n for n in range(-9, 10) if n != 0])
            quiz.c = random.choice([n for n in range(1, 12) if n != quiz.a])
            quiz.d = quiz.a * (x_val + quiz.b) - quiz.c * x_val
        quiz.solution = x_val
        quiz.question = f"{quiz.a}(x {_term(quiz.b)}) = {quiz.c}x {_term(quiz.d)}"
        left, right = [G(quiz.a, [X(1), K(quiz.b)])], [X(quiz.c), K(quiz.d)]

    elif quiz.algebra_format == "a(x-b)+c=d(x+e)":
        quiz.c = 0
        while quiz.c == 0:
            x_val = random.randint(-8, 12)
            quiz.a = random.randint(2, 9)
            d = random.choice([n for n in range(2, 9) if n != quiz.a])
            quiz.b = random.randint(1, 9)
            e = random.randint(1, 9)
            quiz.c = d * (x_val + e) - quiz.a * (x_val - quiz.b)
        quiz.d = d
        quiz.solution = x_val
        quiz.question = f"{quiz.a}(x - {quiz.b}) {_term(quiz.c)} = {d}(x + {e})"
        left, right = [G(quiz.a, [X(1), K(-quiz.b)]), K(quiz.c)], [G(d, [X(1), K(e)])]

    elif quiz.algebra_format == "(x+b)/a=c":
        # (x + b) / a = c  ->  undo the division first
        quiz.a = random.randint(2, 9)
        quiz.c = random.randint(-6, 10)
        quiz.b = random.choice([n for n in range(-12, 13) if n != 0])
        quiz.solution = quiz.a * quiz.c - quiz.b
        quiz.question = f"(x {_term(quiz.b)}) / {quiz.a} = {quiz.c}"
        left, right = [D(quiz.a, [X(1), K(quiz.b)])], [K(quiz.c)]

    elif quiz.algebra_format == "p/q x+b=c":
        # (p/q)x + b = c with x a multiple of q, so the answer is a whole number
        q = random.randint(2, 8)
        p = random.choice([n for n in range(1, q * 2) if Fraction(n, q).denominator == q])
        x_val = q * random.randint(-4, 6)
        quiz.b = random.choice([n for n in range(-15, 16) if n != 0])
        quiz.c = int(Fraction(p, q) * x_val) + quiz.b
        quiz.solution = x_val
        quiz.question = f"({p}/{q})x {_term(quiz.b)} = {quiz.c}"
        left, right = [FX(p, q), K(quiz.b)], [K(quiz.c)]

    elif quiz.algebra_format == "ax+b=c frac":
        # a whole-number equation whose answer is a fraction, e.g. 4x + 3 = 6 -> 3/4
        quiz.a = random.randint(2, 9)
        num = random.choice([n for n in range(-20, 21) if n % quiz.a != 0])
        quiz.solution = Fraction(num, quiz.a)
        quiz.b = random.choice([n for n in range(-15, 16) if n != 0])
        quiz.c = num + quiz.b
        quiz.question = f"{quiz.a}x {_term(quiz.b)} = {quiz.c}"
        left, right = [X(quiz.a), K(quiz.b)], [K(quiz.c)]

    elif quiz.algebra_format == "-a(x-b)=c":
        # A minus outside the parentheses: divide by the negative number first.
        quiz.a, quiz.b = random.randint(2, 6), random.randint(1, 9)
        x_val = random.choice([n for n in range(-5, 13) if n != quiz.b])
        quiz.c = -quiz.a * (x_val - quiz.b)
        quiz.solution = x_val
        quiz.question = f"-{quiz.a}(x - {quiz.b}) = {quiz.c}"
        left, right = [G(-quiz.a, [X(1), K(-quiz.b)])], [K(quiz.c)]

    elif quiz.algebra_format == "(x+b)/a=(x+d)/c":
        # A fraction on each side: multiply both sides by a number both bottoms go into.
        while True:
            x_val, quiz.a = random.randint(-6, 12), random.randint(2, 6)
            quiz.c = random.choice([n for n in range(2, 7) if n != quiz.a])
            share = random.choice([-3, -2, -1, 1, 2, 3, 4, 5])  # what each side equals; 0 gives matching tops
            quiz.b, quiz.d = quiz.a * share - x_val, quiz.c * share - x_val
            if quiz.b and quiz.d:
                break
        quiz.solution = x_val
        quiz.question = f"(x {_term(quiz.b)}) / {quiz.a} = (x {_term(quiz.d)}) / {quiz.c}"
        left, right = [D(quiz.a, [X(1), K(quiz.b)])], [D(quiz.c, [X(1), K(quiz.d)])]

    elif quiz.algebra_format == "b-ax=cx+d":
        # A minus in front of x, and x on both sides: add the x's to both sides to cancel the minus x.
        while True:
            x_val = random.choice([n for n in range(-8, 11) if n != 0])
            quiz.a, quiz.c = random.randint(2, 7), random.randint(1, 7)
            quiz.b = random.choice([n for n in range(-12, 16) if n != 0])
            quiz.d = quiz.b - (quiz.a + quiz.c) * x_val
            if quiz.d:
                break
        cx = "x" if quiz.c == 1 else f"{quiz.c}x"
        if random.random() < 0.5:
            quiz.question = f"{quiz.b} - {quiz.a}x = {cx} {_term(quiz.d)}"
            left = [K(quiz.b), X(-quiz.a)]
        else:
            quiz.question = f"-{quiz.a}x {_term(quiz.b)} = {cx} {_term(quiz.d)}"
            left = [X(-quiz.a), K(quiz.b)]
        quiz.solution = x_val
        right = [X(quiz.c), K(quiz.d)]

    # The balance-scale hint walks through the moves one at a time.
    quiz.hint = {"kind": "scale", "L": left, "R": right}
    quiz.clear_plot()
