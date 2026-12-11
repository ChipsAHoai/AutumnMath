import random
from fractions import Fraction

DOLLARS = "Enter the amount in dollars (like 4.50)."
PERCENT = "Enter the percent as a number (like 25)."

# (setup, name of the part, question for the part, question for the total, +1 adds / -1 takes away, percents)
PART_STORIES = (
    ("A jacket costs {price}. It is on sale for {pct}% off.",
     "discount", "How many dollars is the discount?", "What is the sale price?",
     -1, (10, 12.5, 15, 20, 25, 30, 35, 40, 50, 75)),
    ("Autumn buys a video game for {price}. Sales tax is {pct}%.",
     "sales tax", "How much is the sales tax?", "How much does she pay in total, with tax?",
     1, (5, 6, 8, 10)),
    ("A concert ticket costs {price}. The ticket website adds a {pct}% service fee.",
     "service fee", "How much is the service fee?", "What is the total cost of the ticket with the fee?",
     1, (5, 10, 12, 15, 20)),
    ("Autumn returns a scooter that cost {price}. The store keeps a {pct}% restocking fee.",
     "restocking fee", "How much does the store keep?", "How much money does Autumn get back as a refund?",
     -1, (10, 15, 20, 25)),
    ("A credit card has a balance of {price}. The card charges {pct}% interest for the month.",
     "interest", "How much interest is added?", "What is the new balance after the interest is added?",
     1, (2, 3, 5)),
)

# (story, percents); prices are multiples of 20 so the dollar amounts stay whole.
FIND_PERCENT_STORIES = (
    ("A backpack that costs {price} is on sale for {part} off. What percent is the discount?",
     (10, 15, 20, 25, 30, 40, 50, 75)),
    ("Autumn paid {part} in sales tax on a {price} purchase. What is the sales tax rate?",
     (5, 10)),
    ("Autumn returned a {price} order and got a {part} refund. What percent of her money did she get back?",
     (50, 75, 80, 90)),
)


def money(amount) -> str:
    cents = int(Fraction(amount) * 100)
    return f"${cents // 100}" if cents % 100 == 0 else f"${cents // 100}.{cents % 100:02d}"


# Two-step problems: a sale, then tax on the sale price.
SALE_ITEMS = ("a jacket", "a pair of sneakers", "a board game", "a scooter", "a backpack")

# (story, percents) for a price that changed; old prices are multiples of 20 so the change stays whole.
CHANGE_STORIES = (
    ("A video game cost {old} last year. Now it costs {new}. By what percent did the price go up?", 1,
     (10, 20, 25, 50, 75)),  # not 100: the bar's "100% = ..." label would give it away
    ("A bike cost {old}. Now it is marked down to {new}. By what percent did the price go down?", -1,
     (10, 20, 25, 40, 50)),
    ("Autumn's allowance was {old} a month. Now it is {new} a month. By what percent did it go up?", 1,
     (10, 20, 25, 50)),
)


# (story, +1 if the percent was added on / -1 if it came off, percents) for finding the price before the change.
BACKWARD_STORIES = (
    ("After {pct}% off, a jacket costs {paid}. What was the original price?", -1, (10, 20, 25, 30, 40, 50, 60, 75)),
    ("A video game is on sale for {pct}% off. The sale price is {paid}. What was the price before the sale?", -1,
     (10, 20, 25, 40, 50)),
    ("Autumn's dinner bill came to {paid} after a {pct}% tip. How much was the bill before the tip?", 1, (10, 20, 25)),
    ("With {pct}% sales tax, Autumn paid {paid} for a pair of headphones. What was the price before tax?", 1, (10,)),
    ("A store marks up a lamp by {pct}% and sells it for {paid}. How much did the store pay for the lamp?", 1, (25, 50)),
)

# (story, what the interest is, question for the interest, question for the total)
INTEREST_STORIES = (
    ("Autumn puts {p} in a savings account that pays {r}% simple interest each year.",
     "How much interest does she earn in {t} years?", "How much is in the account after {t} years?"),
    ("Autumn's family borrows {p} at {r}% simple interest per year for {t} years.",
     "How much interest do they pay?", "How much do they pay back in all?"),
    ("Grandma buys a {p} savings bond that pays {r}% simple interest per year.",
     "How much interest does it earn in {t} years?", "What is the bond worth after {t} years?"),
)

# (story, unit for the hint: "$" for money, "" for counts) for percent error; real amounts are multiples of 20.
ERROR_STORIES = (
    ("Autumn guessed there were {guess} jellybeans in the jar. There were really {actual}. "
     "What is her percent error?", ""),
    ("Autumn guessed her desk was {guess} cm long. She measured it, and it is really {actual} cm long. "
     "What is her percent error?", ""),
    ("Autumn estimated the groceries would cost {guess}. The real bill was {actual}. "
     "What is her percent error?", "$"),
)


def generate(quiz):
    # Weighted toward working backwards, the trickiest one, and the two-step problems.
    roll = random.random()
    if roll < 0.12:
        find_percent(quiz)
    elif roll < 0.22:
        percent_error(quiz)
    elif roll < 0.36:
        percent_change(quiz)
    elif roll < 0.52:
        sale_then_tax(quiz)
    elif roll < 0.72:
        working_backwards(quiz)
    elif roll < 0.86:
        simple_interest(quiz)
    else:
        find_part(quiz)
    quiz.clear_plot()


def find_part(quiz):
    setup, name, ask_part, ask_total, sign, percents = random.choice(PART_STORIES)
    price, pct = random.randint(12, 200), random.choice(percents)
    if pct == 12.5 and price % 2:
        price += 1  # 12.5% of an even price comes out in whole cents
    part = Fraction(price) * Fraction(str(pct)) / 100
    intro = setup.format(price=money(price), pct=pct)
    quiz.question = f"{intro} {ask_part} {DOLLARS}"
    quiz.solution = part
    # Saved progress is JSON, so the follow-up keeps its answer as text.
    quiz.follow_up_questions = [{
        "question": f"{intro} The {name} is {money(part)}. {ask_total} {DOLLARS}",
        "solution": str(price + sign * part),
    }]
    quiz.hint = {"kind": "percent", "whole": price, "pct": pct, "sign": sign}


def find_percent(quiz):
    story, percents = random.choice(FIND_PERCENT_STORIES)
    price, pct = 20 * random.randint(2, 10), random.choice(percents)
    part = price * pct // 100
    quiz.question = f"{story.format(price=money(price), part=money(part))} {PERCENT}"
    quiz.solution = pct
    quiz.hint = {"kind": "percent", "whole": price, "part": part}


def sale_then_tax(quiz):
    """Two steps on one price: take the discount off, then add tax to what's left."""
    while True:
        price = random.randint(20, 150)
        off, tax = random.choice((10, 20, 25, 30, 40)), random.choice((5, 6, 8, 10))
        sale = Fraction(price * (100 - off), 100)
        total = sale * (100 + tax) / 100
        if (total * 100).denominator == 1:  # whole cents at every step
            break
    setup = (f"{random.choice(SALE_ITEMS).capitalize()} costs {money(price)}. It is on sale for {off}% off, "
             f"and then {tax}% sales tax is added to the sale price.")
    quiz.question = f"{setup} What is the sale price, before tax? {DOLLARS}"
    quiz.solution = sale
    quiz.hint = {"kind": "percent", "whole": price, "pct": off, "sign": -1}
    quiz.follow_up_questions = [{
        "question": f"{setup} The sale price is {money(sale)}. What is the total with tax? {DOLLARS}",
        "solution": str(total),
        # The second step's 100% is the sale price, not the original price.
        "hint": {"kind": "percent", "whole": float(sale), "pct": tax, "sign": 1},
    }]


def percent_change(quiz):
    """How much a price went up or down, as a percent of the old price."""
    story, direction, percents = random.choice(CHANGE_STORIES)
    old, pct = 20 * random.randint(1, 10), random.choice(percents)
    change = old * pct // 100
    new = old + direction * change
    quiz.question = f"{story.format(old=money(old), new=money(new))} {PERCENT}"
    quiz.solution = pct
    later, earlier = (new, old) if direction > 0 else (old, new)
    quiz.hint = {"kind": "percent", "whole": old, "part": change,
                 "note": f"First the change: {money(later)} − {money(earlier)} = {money(change)}. "
                         f"Compare it with the old price, {money(old)}."}


def working_backwards(quiz):
    """The price after a sale or tip is known; find the price before. The trap is taking the percent of the new price."""
    story, sign, percents = random.choice(BACKWARD_STORIES)
    pct = random.choice(percents)
    share = 100 + sign * pct  # the known price is this percent of the original
    box = next(b for b in (50, 25, 10) if share % b == 0)  # cut the original into boxes of this percent
    per_box = random.randint(max(2, box // 5), 2 * box)  # dollars in one box; keeps the original from $20 to $200
    original, paid = per_box * 100 // box, per_box * share // box
    quiz.question = f"{story.format(pct=pct, paid=money(paid))} {DOLLARS}"
    quiz.solution = original
    quiz.hint = {"kind": "percent_back", "paid": paid, "pct": pct, "sign": sign}


def simple_interest(quiz):
    """Simple interest: the same amount every year, r% of the starting money. Then the total."""
    story, ask_interest, ask_total = random.choice(INTEREST_STORIES)
    p, r, t = 100 * random.randint(2, 10), random.choice((2, 3, 4, 5, 6, 8)), random.randint(2, 5)
    interest = p * r * t // 100
    setup = story.format(p=money(p), r=r, t=t)
    quiz.question = f"{setup} {ask_interest.format(t=t)} {DOLLARS}"
    quiz.solution = interest
    quiz.hint = {"kind": "interest", "p": p, "r": r, "t": t}
    quiz.follow_up_questions = [{
        "question": f"{setup} The interest is {money(interest)}. {ask_total.format(t=t)} {DOLLARS}",
        "solution": p + interest,
    }]


def percent_error(quiz):
    """How far off a guess was, as a percent of the real amount."""
    story, unit = random.choice(ERROR_STORIES)
    actual, pct = 20 * random.randint(2, 10), random.choice((5, 10, 15, 20, 25, 30))
    off = actual * pct // 100
    guess = actual + random.choice((-1, 1)) * off
    shown = money if unit == "$" else str
    quiz.question = f"{story.format(guess=shown(guess), actual=shown(actual))} {PERCENT}"
    quiz.solution = pct
    high, low = max(guess, actual), min(guess, actual)
    quiz.hint = {"kind": "percent", "whole": actual, "part": off, "money": unit == "$",
                 "note": f"First how far off: {shown(high)} − {shown(low)} = {shown(off)}. "
                         f"Compare it with the real amount, {shown(actual)}, not the guess."}
