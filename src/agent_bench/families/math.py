"""Solve everyday math problems: money, conversions, rates, estimates and probability, from easy to difficult."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer

# Each problem gives a text and (answer, lowest accepted, highest accepted).
# Without the part in [[ ]], nobody can solve the problem. Estimates have no such part.


def within(value: float, slack: float) -> tuple[float, float, float]:
    return value, value - slack, value + slack


def money(value: float) -> tuple[float, float, float]:
    return within(value, 0.011)


def chance(value: float) -> tuple[float, float, float]:
    return within(value, 0.0002)


def one_place(value: float) -> tuple[float, float, float]:
    return within(value, 0.06)


def converted(value: float) -> tuple[float, float, float]:
    """2% of slack, because people round the factors: a US cup is 236.6 ml, or 240 ml on a food label."""
    return within(value, max(0.06, 0.02 * value))


# Money
def coffee_sizes(rng):
    cents = rng.sample(range(250, 306, 5), 3)            # for 10 ounces. A larger size always costs more
    prices = [round(size * c / 1000, 2) for size, c in zip((12, 16, 20), cents)]
    return (f"A cafe sells coffee in three sizes: 12 oz for ${prices[0]:.2f}, 16 oz for ${prices[1]:.2f} and 20 oz[[ for ${prices[2]:.2f}]]. Take the size that costs the "
            f"least per ounce. What does one ounce of it cost, in cents?", one_place(min(100 * p / size for p, size in zip(prices, (12, 16, 20)))))


def split_bill(rng):
    bill, tip, people = rng.randrange(4000, 18000, 5) / 100, rng.choice([15, 18, 20, 22]), rng.randint(3, 7)
    return (f"{people} friends have a restaurant bill of ${bill:.2f}. They add a tip[[ of {tip}%]] and split the total equally. How many dollars does each person pay?",
            money(bill * (100 + tip) / 100 / people))


def sale_and_tax(rng):
    price, off, coupon, tax = rng.randrange(60, 241, 5), rng.choice([15, 20, 25, 30]), rng.choice([5, 10]), rng.choice([6, 7.5, 8.25, 9])
    return (f"A pair of shoes has a price of ${price}. The shop takes {off}% off, and then a coupon takes off another ${coupon}. At the end, it adds sales tax[[ of {tax}%]]. "
            f"How many dollars do you pay?", money((price * (100 - off) / 100 - coupon) * (100 + tax) / 100))


def before_discount(rng):
    price, off = rng.randrange(40, 301, 10), rng.choice([15, 20, 30, 35, 40])
    return (f"A jacket is on sale with a discount[[ of {off}%]]. It now costs ${price * (100 - off) / 100:.2f}. How many dollars did it cost before the sale?", money(price))


def savings(rng):
    start, rate, years = rng.randrange(1000, 9001, 500), rng.choice([3, 3.6, 4.2, 4.8]), rng.randint(2, 6)
    return (f"You put ${start:,} in a savings account. [[It pays {rate}% interest per year, and adds a twelfth of that rate every month.]] You do not touch the money. How many "
            f"dollars are in the account after {years} years?", within(start * (1 + rate / 1200) ** (12 * years), 0.05))


def car_loan(rng):
    amount, rate, years = rng.randrange(8000, 30001, 1000), rng.choice([4.8, 6, 7.2, 8.4]), rng.randint(3, 6)
    r = rate / 1200
    return (f"You borrow ${amount:,} for a car and pay it back in {12 * years} equal payments, one at the end of each month. [[The interest is {rate}% per year, so a twelfth of "
            f"that each month.]] How many dollars is one payment?", within(amount * r / (1 - (1 + r) ** (-12 * years)), 0.05))


# Conversions
def cups_of_milk(rng):
    cups = rng.choice([1.5, 2.5, 3.5, 1.25, 2.25, 0.75])
    return f"A recipe gives the milk in US cups[[: {cups} cups]]. How many milliliters is that?", converted(cups * 236.588)


def oven(rng):
    f = rng.randrange(300, 476, 25)
    return f"A recipe gives the temperature of the oven in Fahrenheit[[: {f} °F]]. What is it in degrees Celsius?", within((f - 32) / 1.8, 0.6)


def fuel_use(rng):
    use = rng.randrange(45, 111) / 10
    return f"The papers of a car give its fuel use in liters per 100 km[[: {use}]]. How many miles does the car go on one US gallon?", converted(235.215 / use)


def fuel_price(rng):
    price, dollars = rng.randrange(140, 201, 3) / 100, rng.randrange(104, 120) / 100
    return (f"On a trip in Europe, you see the price of a liter of fuel[[: {price:.2f} euros]]. One euro is {dollars:.2f} dollars. What is the price in dollars for one US gallon?",
            converted(price * dollars * 3.78541))


def brew(rng):
    cups, size, ratio = rng.randint(6, 14), rng.choice([8, 10, 12]), rng.randint(15, 18)
    return (f"You want to brew coffee for {cups} people, with {size} US fluid ounces of water for each one. [[You use 1 gram of coffee for {ratio} grams of water.]] A milliliter "
            f"of water weighs 1 gram. How many ounces of coffee, by weight, do you need?", converted(cups * size * 29.5735 / ratio / 28.3495))


def rain_barrel(rng):
    roof, rain = rng.randrange(600, 2001, 100), rng.choice([0.5, 0.75, 1.25, 1.5, 2])
    return (f"Rain falls on a flat roof of {roof:,} square feet. [[The rain is {rain} inches deep.]] All the water runs into a tank. How many US gallons does the tank get?",
            converted(roof * rain / 12 * 7.48052))


# Rates and averages
def drive(rng):
    speed, minutes = rng.choice([40, 50, 60, 80]), rng.randrange(45, 200, 15)
    return f"You drive {speed * minutes / 60:g} miles[[ at {speed} miles per hour]] without a stop. How many minutes does the drive take?", one_place(minutes)


def average(rng):
    scores = [rng.randint(61, 99) for _ in range(4)]
    return (f"A student took four tests. The first three scores are {scores[0]}, {scores[1]} and {scores[2]}. [[The fourth one is {scores[3]}.]] What is the average of the four scores?",
            one_place(sum(scores) / 4))


def there_and_back(rng):
    miles, out, back = rng.randrange(60, 181, 20), rng.choice([60, 65, 70]), rng.choice([30, 40, 45, 50])
    return (f"You drive {miles} miles to a city at {out} miles per hour. You drive back on the same road[[ at {back} miles per hour]], because there is traffic. What is your "
            f"average speed for all the time on the road, in miles per hour?", one_place(2 * out * back / (out + back)))


def final_exam(rng):
    homework, midterm, goal = rng.randint(80, 95), rng.randint(65, 85), rng.choice([78, 80, 82])
    return (f"In a course, the homework is 30% of the grade, the midterm is 30% and the final exam is 40%. You have {homework} in the homework[[ and {midterm} in the midterm]]. What score "
            f"do you need in the final exam for a grade of exactly {goal}?", one_place((goal - 0.3 * homework - 0.3 * midterm) / 0.4))


def together(rng):
    a, b = rng.sample(range(3, 10), 2)
    return (f"One person needs {a} hours to paint a fence alone. A second person works at a different speed[[ and needs {b} hours alone]]. They work together and do not slow each other down. "
            f"How many minutes do they need?", one_place(60 * a * b / (a + b)))


def stronger_mix(rng):
    have, weak, strong, goal = rng.randint(2, 9), rng.choice([5, 10, 15]), rng.choice([60, 70, 80]), rng.choice([25, 30, 40])
    return (f"You have {have} liters of a cleaner that is {weak}% alcohol. You want to make it {goal}% alcohol. To do this, you add another cleaner[[ that is {strong}% alcohol]]. How many "
            f"liters of it do you add?", one_place(have * (goal - weak) / (strong - goal)))


# Estimates
def seats(rng):
    rows, usual = rng.randint(28, 64), rng.randint(18, 34)
    counts = [usual + d for d in rng.sample(range(-3, 4), 4)]
    value = rows * sum(counts) / 4
    return (f"A theater has {rows} rows of almost the same length. You count the seats in four of them: {', '.join(map(str, counts))}. About how many seats does the theater have?",
            within(value, 0.12 * value))


def steps(rng):
    km = rng.randint(3, 12)
    return f"About how many steps does an adult take to walk {km} km?", (1350 * km, 1050 * km, 1800 * km)


def coffee_year(rng):
    cups = rng.randint(2, 5)
    return (f"A person drinks {cups} cups of filter coffee each day, with 240 ml in each cup. About how many kilograms of ground coffee is that in a year?",
            (cups * 5.1, cups * 3.2, cups * 7.3))            # 14 g for a cup, or 9 to 20


def paint(rng):
    long, wide, high = rng.randint(4, 8), rng.randint(3, 5), rng.choice([2.4, 2.5, 2.7])
    area = 2 * 2 * (long + wide) * high
    return (f"You want to paint the four walls of a room twice. The room is {long} m long, {wide} m wide and {high} m high. Ignore the doors and the windows. About how many liters of "
            f"normal wall paint do you need?", (area / 10.5, area / 16, area / 6.5))


def table_tennis(rng):
    a, b, c = rng.randrange(60, 121, 10), rng.randrange(50, 81, 10), rng.randrange(40, 61, 10)
    most = a * b * c / 33.51                                 # the volume of a ball in cubic centimeters
    return (f"A box is {a} cm long, {b} cm wide and {c} cm high. You pour in table tennis balls, which are 40 mm wide, until it is full. About how many balls are in the box?",
            (0.62 * most, 0.48 * most, 0.76 * most))


def read_aloud(rng):
    pages = rng.randrange(180, 461, 20)
    return (f"A novel has {pages} normal pages. About how many hours does a person need to read all of it aloud?",
            (pages * 0.031, pages * 0.019, pages * 0.05))    # 280 words on a page and 150 in a minute


# Probability
def marbles(rng):
    red, blue, green = (rng.randint(2, 9) for _ in range(3))
    return (f"A bag has {red} red marbles, {blue} blue marbles and some green ones[[: {green} of them]]. There are no others. You take one at random. What is the probability that it is red?",
            chance(red / (red + blue + green)))


def dry_weekend(rng):
    a, b = (rng.randrange(10, 75, 5) for _ in range(2))
    return (f"The chance of rain is {a}% on Saturday[[ and {b}% on Sunday]]. The two days are independent. What is the probability that both days are dry?",
            chance((100 - a) * (100 - b) / 10_000))


def late_bus(rng):
    late, days = rng.choice([5, 8, 10, 12, 15, 20]), rng.randint(4, 10)
    return (f"[[A bus is late on {late}% of the days.]] The days are independent. You take the bus on {days} days. What is the probability that it is late at least once?",
            chance(1 - (1 - late / 100) ** days))


def chocolates(rng):
    total, nuts = rng.randint(10, 20), rng.randint(3, 6)
    return (f"A box has {total} chocolates. Some of them have nuts[[: {nuts} of them]]. You eat two at random. What is the probability that neither of them has nuts?",
            chance((total - nuts) * (total - nuts - 1) / (total * (total - 1))))


def medical_test(rng):
    sick, finds, false = rng.choice([1, 2, 4, 5]), rng.choice([90, 92, 95, 98]), rng.choice([3, 5, 8, 10])
    return (f"[[{sick}% of the people in a group have a condition.]] A test is positive for {finds}% of the people who have it, and for {false}% of the people who do not. A random "
            f"person from the group has a positive result. What is the probability that this person has the condition?",
            chance(sick * finds / (sick * finds + (100 - sick) * false)))


def warranty(rng):
    price, repair, new = rng.randrange(40, 100, 5), rng.choice([150, 200, 250]), rng.choice([600, 800, 900])
    a, b = rng.choice([8, 10, 12, 15]), rng.choice([2, 3, 4])
    return (f"A laptop comes with an optional warranty for ${price}. It pays for all repairs. [[The chance of a repair for ${repair} is {a}%, and the chance of a repair for ${new} is "
            f"{b}%.]] There is never more than one repair. How many dollars do you gain on average if you buy the warranty? A loss is negative.", money((a * repair + b * new) / 100 - price))


# For each kind: the easy problems, the ones with some steps, and the difficult ones. Level 1 has one easy problem of each kind,
# level 2 adds one with some steps, and level 3 adds a difficult one.
KINDS = {
    "money": [(coffee_sizes, split_bill), (sale_and_tax, before_discount), (savings, car_loan)],
    "conversions": [(cups_of_milk, oven), (fuel_use, fuel_price), (brew, rain_barrel)],
    "rates": [(drive, average), (there_and_back, final_exam), (together, stronger_mix)],
    "estimates": [(seats, steps), (coffee_year, paint), (table_tennis, read_aloud)],
    "probability": [(marbles, dry_weekend), (late_bus, chocolates), (medical_test, warranty)],
}


def math(rng, level, note="", impossible=False) -> Draft:
    drawn = [rng.choice(KINDS[kind][step])(rng) for step in range(level) for kind in rng.sample(list(KINDS), len(KINDS))]
    gone = rng.choice([i for i, (text, _) in enumerate(drawn) if "[[" in text])
    texts = [text.split("[[")[0] + text.split("]]")[1] if impossible and i == gone else text.replace("[[", "").replace("]]", "")
             for i, (text, _) in enumerate(drawn)]
    texts = [" ".join(text.split()) for text in texts]
    right = [numbers for _, numbers in drawn]

    def grade(_: Path, result: Any) -> list[Check]:
        got = list(result["answers"])
        fits = lambda g, low, high: isinstance(g, (int, float)) and not isinstance(g, bool) and low <= g <= high
        wrong = [f"{i}: got {g}, expected {f'{low:g} to {high:g}' if high - low > 1 else f'{value:.4f}'}"
                 for i, (g, (value, low, high)) in enumerate(zip(got, right), 1) if not fits(g, low, high)]
        return [Check("every_problem_answered", len(got) == len(right), f"{len(got)} of {len(right)}"),
                Check("answers_are_right", not wrong, "; ".join(wrong[:3]))]

    shape = ('Result: {"answers": [12.5, ...]}, with one number for each problem, in the same order and without units. Round money in dollars to 2 places, probabilities to 4 places, '
             'and other numbers to 1 place. Write a probability of 12.5% as 0.125. If a problem asks "about how many", a sensible estimate is enough.')
    return Draft(
        prompts=(f"Solve the problems in `problems.md`.\n\n{shape}", f"`problems.md` has some everyday math questions. Work out the answer to each one.\n\n{shape}"),
        files={"problems.md": "# Problems\n\n" + "\n\n".join(f"{i}. {text}" for i, text in enumerate(texts, 1)) + "\n" + (f"\n{note}\n" if note else "")},
        grade=grade, solution={"answer.json": answer({"answers": [round(value, 4) for value, _, _ in right]})})
