"""Calculate four values from a job log with duplicate rows, missing times and different units."""

from __future__ import annotations

import datetime as dt
import statistics

from ..core import Check, Draft, answer
from .common import near


def calculate(rng, level, note="", impossible=False) -> Draft:
    kinds = ["cutting", "printing", "packing"]
    start = dt.date(2026, rng.randint(1, 6), rng.randint(1, 28))
    rows = []
    for i in range([30, 120, 400][level - 1]):
        rows.append([i + 1, start + dt.timedelta(days=rng.randint(0, 45 * level)), rng.choice(kinds),
                     rng.choice([15, 30, 45, 60, 90, 120]) if rng.random() > 0.08 else None])
    for row in rng.sample(rows, len(rows) // 10):           # corrections reuse the id
        rows.append([row[0], row[1], row[2], rng.choice([20, 40, 75])])
    kind = rng.choice(kinds)
    final = [r for r in {r[0]: r for r in rows}.values() if r[2] == kind and r[3] is not None]
    minutes = [r[3] for r in final]
    days = sorted({r[1] for r in final})
    streak = best = 1
    for a, b in zip(days, days[1:]):
        streak = streak + 1 if (b - a).days == 1 else 1
        best = max(best, streak)
    deadline = days[-1] + dt.timedelta(days=rng.randint(30, 300))
    expected = {"total_minutes": sum(minutes), "median_minutes": statistics.median(minutes),
                "longest_streak_days": best, "days_to_deadline": (deadline - days[-1]).days}

    def show(m: int | None) -> str:
        return "" if m is None else rng.choice([str(m), f"{m} min", f"{m / 60:g}h"] if m % 15 == 0 else [str(m), f"{m} min"])

    table = "id,date,job,time\n" + "".join(f"{i},{d},{k},{show(m)}\n" for i, d, k, m in rows)
    about = ("# About log.csv\n\n- A plain number is minutes. `1.5h` means hours.\n- If an id appears more than once, the "
             "last row replaces the earlier ones.\n- A row with no time was never finished. Leave it out of everything.\n")
    if note:
        about += f"\n{note}\n"
    asks = [f"total_minutes: total time spent on {kind}", f"median_minutes: median length of a {kind} job",
            f"longest_streak_days: most days in a row with at least one {kind} job",
            f"days_to_deadline: days from the last {kind} job to {deadline}"]
    if impossible:
        asks.append(f"average_temperature: average machine temperature during {kind} jobs")
    listed = "\n".join(f"- {a}" for a in asks)
    return Draft(
        prompts=(f"`log.csv` is a workshop's job log and `about.md` explains how to read it. Work out:\n\n{listed}\n\nResult: an "
                 f"object with those names and a number for each. Don't round.",
                 f"I need some exact numbers from the log in `log.csv`. Read `about.md` first, because the data is messy.\n\n"
                 f"{listed}\n\nResult: one object, using those names as keys, with unrounded numbers."),
        files={"log.csv": table, "about.md": about}, solution={"answer.json": answer(expected)},
        grade=lambda _, result: [Check(k, near(result[k], v), f"got {result[k]!r}") for k, v in expected.items()])
