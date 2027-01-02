"""Schedule activities in the free hours of one week. Each schedule that obeys all rules passes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer
from .common import DAYS


def plan(rng, level, note="", impossible=False) -> Draft:
    names = ["Inspection", "Inventory", "Cleaning", "Training", "Backup", "Delivery", "Audit"]
    while True:
        busy = {d: [(9, 12), (s := rng.choice([13, 14, 15]), s + rng.choice([2, 3]))] for d in DAYS}
        taken = {d: list(blocks) for d, blocks in busy.items()}
        activities, placed = {}, []
        for name in rng.sample(names, 2 + level):
            hours, times = rng.choice([1, 1, 2]), rng.choice([2, 3])
            begin = rng.choice([7, 12, 16, 17])
            end = min(21, begin + hours + rng.choice([2, 3, 4]))
            options = [(d, s) for d in DAYS for s in range(begin, end - hours + 1)
                       if all(s + hours <= a or s >= b for a, b in taken[d])]
            rng.shuffle(options)
            chosen = {}
            for d, s in options:
                chosen.setdefault(d, s)
            if len(chosen) < times:
                break
            for d, s in rng.sample(sorted(chosen.items()), times):
                taken[d].append((s, s + hours))
                placed.append({"activity": name, "day": d, "start": s, "end": s + hours})
            activities[name] = dict(hours=hours, times=times, begin=begin, end=end)
        else:
            on = {n: {p["day"] for p in placed if p["activity"] == n} for n in activities}
            apart = [(a, b) for a in activities for b in activities if a < b and not on[a] & on[b]][:level]
            if apart:
                break
    most = max(sum(p["end"] - p["start"] for p in placed if p["day"] == d) for d in DAYS)
    if impossible:
        blocked = activities[rng.choice(list(activities))]
        for d in DAYS:
            busy[d].append((blocked["begin"], blocked["end"]))
    lines = [f"- {n}: {a['times']} sessions of {a['hours']} hour(s), each on a different day, between "
             f"{a['begin']}:00 and {a['end']}:00" for n, a in activities.items()]
    lines += [f"- {a} and {b} can't be on the same day" for a, b in apart]
    lines += [f"- At most {most} hours of activities a day"]
    calendar = "# Already booked\n\n" + "\n".join(
        f"{d}: " + ", ".join(f"{a}:00-{b}:00" for a, b in sorted(busy[d])) for d in DAYS) + "\n"
    if note:
        calendar += f"\n{note}\n"

    def grade(_: Path, result: Any) -> list[Check]:
        rows = [(r["activity"], r["day"], r["start"], r["end"]) for r in result]
        whole = all(type(s) is int and type(e) is int for _, _, s, e in rows)
        known = all(n in activities and d in DAYS for n, d, _, _ in rows)
        if not (whole and known):
            return [Check("known_activities_and_whole_hours", False)]
        mine = {n: [r for r in rows if r[0] == n] for n in activities}
        days = {n: {r[1] for r in mine[n]} for n in activities}
        blocks = {d: busy[d] + [(s, e) for _, day, s, e in rows if day == d] for d in DAYS}
        clash = [d for d in DAYS for s, e in [(s, e) for _, day, s, e in rows if day == d]
                 if sum(s < b and e > a for a, b in blocks[d]) > 1]    # each one overlaps itself once
        return [
            Check("right_number_of_sessions", all(len(mine[n]) == len(days[n]) == a["times"] for n, a in activities.items())),
            Check("right_length", all(e - s == activities[n]["hours"] for n, _, s, e in rows)),
            Check("inside_time_window", all(activities[n]["begin"] <= s and e <= activities[n]["end"] for n, _, s, e in rows)),
            Check("no_overlaps", not clash, ", ".join(clash)),
            Check("kept_apart", all(not days[a] & days[b] for a, b in apart)),
            Check("daily_limit", all(sum(e - s for _, day, s, e in rows if day == d) <= most for d in DAYS))]

    rules = "\n".join(lines)
    shape = '[{"activity": "Audit", "day": "Mon", "start": 17, "end": 18}, ...]'
    return Draft(
        prompts=(f"Plan a week, Monday to Friday, around what's already booked in `calendar.md`.\n\n{rules}\n\nNothing can "
                 f"overlap. Any plan that follows every rule is fine.\n\nResult: {shape}, using whole hours on a 24 hour "
                 f"clock and the days Mon, Tue, Wed, Thu, Fri.",
                 f"`calendar.md` shows when the site is already booked this week, Monday to Friday. Find room for all of these without "
                 f"any overlaps:\n\n{rules}\n\nIt doesn't matter which plan you pick if it meets every rule.\n\nResult: {shape}. Days are "
                 f"Mon, Tue, Wed, Thu, Fri and times are whole hours, 24 hour clock."),
        files={"calendar.md": calendar}, grade=grade, solution={"answer.json": answer(placed)})
