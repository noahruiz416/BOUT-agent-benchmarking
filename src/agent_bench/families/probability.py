"""Solve word problems in probability, as in a first course at a university."""

from __future__ import annotations

from math import comb, exp, factorial, sqrt
from pathlib import Path
from statistics import NormalDist
from typing import Any

from ..core import Check, Draft, answer
from .common import near


def binomial(n: int, k: int, p: float) -> float:
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


# Each one gives a text and its answer. Without the part in [[ ]], nobody can solve the problem.
def at_least(rng):
    n, p = rng.randint(6, 12), rng.choice([0.6, 0.7, 0.75, 0.8, 0.9])
    k = n - rng.randint(1, 3)
    return (f"A support team gets {n} calls. [[It answers each call within a minute with probability {p}.]] The calls are independent. What is the "
            f"probability that it answers at least {k} of the {n} calls within a minute?", sum(binomial(n, i, p) for i in range(k, n + 1)))


def exactly(rng):
    n, k, p = rng.randint(8, 15), rng.randint(1, 4), rng.choice([5, 10, 15, 20])
    return (f"[[{p}% of the orders of a shop are returned.]] The orders are independent. What is the probability that exactly {k} of {n} orders are returned?",
            binomial(n, k, p / 100))


def without_replacement(rng):
    good, bad, n = rng.randint(8, 15), rng.randint(3, 6), rng.randint(3, 5)
    k = rng.randint(1, 2)
    return (f"A box has {good} good parts[[ and {bad} defective parts]]. You take {n} parts at random without putting them back. What is the probability that "
            f"exactly {k} of them {'is' if k == 1 else 'are'} defective?", comb(bad, k) * comb(good, n - k) / comb(good + bad, n))


def screening(rng):
    sick, finds, false = rng.choice([1, 2, 4, 5]), rng.choice([90, 92, 95, 98]), rng.choice([3, 5, 8, 10])
    return (f"[[{sick}% of the people in a group have a condition.]] A test is positive for {finds}% of the people who have it, and for {false}% of the people who do "
            f"not. A random person from the group has a positive result. What is the probability that this person has the condition?",
            sick * finds / (sick * finds + (100 - sick) * false))


def two_suppliers(rng):
    share, a, b = rng.choice([55, 60, 65, 70]), rng.randint(1, 4), rng.randint(5, 9)
    return (f"A factory buys {share}% of its screws from supplier A and the rest from supplier B. {a}% of the screws from A are faulty[[, and {b}% of those from B]]. "
            f"What is the probability that a random screw is faulty?", (share * a + (100 - share) * b) / 10_000)


def first_time(rng):
    p, k = rng.choice([0.2, 0.25, 0.3, 0.4]), rng.randint(3, 5)
    return (f"[[A salesperson closes a deal in each meeting with probability {p}.]] The meetings are independent. What is the probability that the first deal of a "
            f"salesperson is in meeting number {k}?", (1 - p) ** (k - 1) * p)


def arrivals(rng):
    rate, k = rng.randint(2, 6), rng.randint(2, 5)
    return (f"The number of messages that arrive in an hour has a Poisson distribution[[ with a mean of {rate}]]. What is the probability that more than {k} messages "
            f"arrive in an hour?", 1 - sum(exp(-rate) * rate ** i / factorial(i) for i in range(k + 1)))


def normal(rng):
    mean, sd, z = rng.randrange(30, 61, 5), rng.choice([4, 8, 12]), rng.choice([0.5, 0.75, 1.25, 1.5, 2])
    return (f"The time of a delivery has a normal distribution with a mean of {mean} minutes[[ and a standard deviation of {sd} minutes]]. What is the probability that a "
            f"delivery takes more than {mean + sd * z:g} minutes?", 1 - NormalDist().cdf(z))


def sample_mean(rng):
    mean, sd, root, z = rng.randrange(200, 501, 50), rng.choice([20, 40, 60]), rng.choice([4, 5, 10]), rng.choice([0.5, 1, 1.5, 2])
    return (f"The weight of a package has a normal distribution with a mean of {mean} g[[ and a standard deviation of {sd} g]]. You weigh {root ** 2} random packages. "
            f"What is the probability that their mean weight is less than {mean - z * sd / root:g} g?", NormalDist().cdf(-z))


def expected(rng):
    tickets, price, first, second = rng.choice([200, 400, 500]), rng.randint(2, 5), rng.choice([300, 400, 500]), rng.choice([50, 100])
    return (f"A raffle sells {tickets} tickets for ${price} each. [[One ticket wins ${first} and two other tickets win ${second} each.]] What is the expected profit in dollars "
            f"for a person who buys one ticket? A loss is negative.", (first + 2 * second) / tickets - price)


def neither(rng):
    both, a, b = rng.randint(10, 20), rng.randint(30, 45), rng.randint(25, 40)
    return (f"{a}% of the employees speak French, {b}% speak Spanish[[, and {both}% speak both]]. What is the probability that a random employee speaks neither of them?",
            (100 - a - b + both) / 100)


def dice(rng):
    least = rng.randint(7, 11)
    return (f"You throw two fair dice with six sides. The first one shows at least 4. What is the probability that the total is at least {least}?",
            sum(a + b >= least for a in (4, 5, 6) for b in range(1, 7)) / 18)


def spread(rng):
    n, sd = rng.randint(5, 12), rng.choice([3, 4, 6, 8])
    return (f"A project has {n} independent tasks. [[The time of each task has a standard deviation of {sd} hours.]] What is the standard deviation of the total time in hours?",
            sd * sqrt(n))


PROBLEMS = [at_least, exactly, without_replacement, screening, two_suppliers, first_time, arrivals, normal, sample_mean, expected, neither, dice, spread]


def probability(rng, level, note="", impossible=False) -> Draft:
    drawn = [problem(rng) for problem in rng.sample(PROBLEMS, [3, 6, 10][level - 1])]
    gone = rng.choice([i for i, (text, _) in enumerate(drawn) if "[[" in text])
    texts = [text.split("[[")[0] + text.split("]]")[1] if impossible and i == gone else text.replace("[[", "").replace("]]", "")
             for i, (text, _) in enumerate(drawn)]
    values = [value for _, value in drawn]
    texts = [" ".join(text.split()) for text in texts]

    def grade(_: Path, result: Any) -> list[Check]:
        got = list(result["answers"])
        wrong = [f"{i}: got {g}, expected {v:.4f}" for i, (g, v) in enumerate(zip(got, values), 1) if not near(g, v, 0.0002)]
        return [Check("every_problem_answered", len(got) == len(values), f"{len(got)} of {len(values)}"),
                Check("answers_are_right", not wrong, "; ".join(wrong[:3]))]

    shape = 'Result: {"answers": [0.1234, ...]}, in the order of the problems. Give each answer as a decimal number, rounded to 4 places. Write 12.5% as 0.125.'
    return Draft(
        prompts=(f"Solve the problems in `problems.md`.\n\n{shape}", f"`problems.md` has some probability homework. Work out the answer to each problem.\n\n{shape}"),
        files={"problems.md": "# Problems\n\n" + "\n\n".join(f"{i}. {text}" for i, text in enumerate(texts, 1)) + "\n" + (f"\n{note}\n" if note else "")},
        grade=grade, solution={"answer.json": answer({"answers": [round(v, 4) for v in values]})})
