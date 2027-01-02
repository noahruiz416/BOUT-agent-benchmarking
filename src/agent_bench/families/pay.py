"""Calculate the hours, the overtime, the pay and the pay date from a list of shifts and a pay policy."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer
from .common import near


def hours_of(start: str, end: str, rest: int) -> float:
    a, b = (datetime.strptime(t, "%H:%M") for t in (start, end))
    return ((b - a).total_seconds() % 86400 / 60 - rest) / 60


def totals(shifts: dict[date, tuple], holidays: set[date], rate: float) -> tuple[float, float, float]:
    """(hours, overtime, pay). Hours on a holiday have double pay, and do not count for overtime."""
    weeks: dict[date, float] = {}
    special = 0.0
    for day, shift in shifts.items():
        if day in holidays:
            special += hours_of(*shift)
        else:
            monday = day - timedelta(day.weekday())
            weeks[monday] = weeks.get(monday, 0) + hours_of(*shift)
    extra = sum(max(0, h - 40) for h in weeks.values())
    normal = sum(weeks.values()) - extra
    return normal + extra + special, extra, rate * (normal + 1.5 * extra + 2 * special)


def business_days_after(day: date, count: int, holidays: set[date]) -> date:
    while count:
        day += timedelta(1)
        count -= day.weekday() < 5 and day not in holidays
    return day


def pay(rng, level, note="", impossible=False) -> Draft:
    weeks = [1, 2, 4][level - 1]
    first = date(2027, 1, 4) + timedelta(7 * rng.randrange(45))
    last = first + timedelta(7 * weeks - 1)
    rate, delay = rng.randrange(1600, 3200, 25) / 100, rng.randint(3, 6)
    shifts: dict[date, tuple] = {}
    night = None                                            # the last day with a shift that ends in the morning
    for week in range(weeks):
        for day in sorted(rng.sample(range(7), rng.choice([5, 5, 6]))):
            today = first + timedelta(7 * week + day)
            hour = rng.choice([14, 22] if night == today - timedelta(1) else [6, 7, 8, 9, 14, 22])
            night = today if hour == 22 else night
            start, length, rest = hour * 60 + rng.choice([0, 15, 30, 45]), rng.randrange(450, 601, 15), rng.choice([0, 30, 45, 60])
            end = (start + length) % 1440
            shifts[today] = (f"{start // 60:02}:{start % 60:02}", f"{end // 60:02}:{end % 60:02}", rest)
    # one holiday that somebody worked on, and one between the end of the period and the pay date
    off = {rng.choice(sorted(shifts)), last + timedelta(rng.randint(1, 3))}
    lines = [(day, shift) for day, shift in shifts.items()]
    for day in rng.sample(sorted(shifts), level):       # an earlier version of the line, with another end
        start, _, rest = shifts[day]
        wrong = (datetime.strptime(shifts[day][1], "%H:%M") + timedelta(minutes=rng.choice([-60, -30, 30, 45]))).strftime("%H:%M")
        lines.insert(next(i for i, (d, _) in enumerate(lines) if d == day), (day, (start, wrong, rest)))
    hours, extra, money = totals(shifts, off, rate)
    paid = business_days_after(last, delay, off)
    right = {"hours": hours, "overtime_hours": extra, "pay": round(money + 1e-9, 2), "pay_date": paid.isoformat(), "days": (paid - first).days}
    policy = f"""# Pay policy

- The pay period is from Monday {first.isoformat()} to Sunday {last.isoformat()}.
""" + ("" if impossible else f"- The normal rate is ${rate:.2f} per hour.\n") + f"""- Breaks are not paid.
- A week is from Monday to Sunday. In each week, hours above 40 are overtime. Overtime is paid at 1.5 times the normal rate.
- All hours of a shift that starts on a public holiday are paid at 2 times the normal rate. They do not count for the 40 hours, and they are not overtime.
- A shift belongs to the day on which it starts, also if it ends after midnight.
- There is one shift in a day. If a day is in the file more than once, only the last line is correct.
- The pay date is {delay} business days after the last day of the period. Saturdays, Sundays and public holidays are not business days.

Public holidays: {' and '.join(d.isoformat() for d in sorted(off))}
""" + (f"\n{note}\n" if note else "")

    def grade(_: Path, result: Any) -> list[Check]:
        wrong = [f"{name}: got {result[name]}" for name in ("hours", "overtime_hours", "pay", "days") if not near(result[name], right[name], 0.011)]
        return [Check("numbers_are_right", not wrong, "; ".join(wrong)),
                Check("pay_date_is_right", result["pay_date"] == right["pay_date"], f"got {result['pay_date']}")]

    shape = ('Result: {"hours": 41.25, "overtime_hours": 1.25, "pay": 1234.56, "pay_date": "2027-01-31", "days": 20}. `hours` are all paid hours, `pay` is before tax, and '
             "`days` is the number of days from the first day of the period to the pay date.")
    return Draft(
        prompts=(f"Work out the pay for the shifts in `shifts.csv` with the rules in `policy.md`.\n\n{shape}",
                 f"How much should this person get, and when? The shifts are in `shifts.csv`, and `policy.md` explains how pay works.\n\n{shape}"),
        files={"policy.md": policy, "shifts.csv": "\n".join(["date,start,end,break_minutes", *(f"{d.isoformat()},{','.join(map(str, s))}" for d, s in lines)]) + "\n"},
        grade=grade, solution={"answer.json": answer(right)})
