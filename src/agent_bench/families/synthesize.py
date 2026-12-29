"""Combine notes that disagree into one current answer."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer, read
from .common import CITIES, PEOPLE, same


def synthesize(rng, level, note="", impossible=False) -> Draft:
    def value(name: str) -> str:
        return {"owner": lambda: rng.choice(PEOPLE), "venue": lambda: rng.choice(CITIES),
                "budget": lambda: f"${rng.randint(10, 99) * 1000:,}",
                "launch date": lambda: f"2027-{rng.randint(1, 12):02}-{rng.randint(1, 28):02}"}[name]()

    fields = ["owner", "venue", "budget", "launch date"]
    absent = rng.choice(fields) if impossible else None
    timeline = [(f, True) for f in fields] + [(rng.choice(fields), rng.random() < 0.6) for _ in range(4 * level)]
    current: dict[str, str] = {}
    entries = []
    for name, decided in timeline:
        new = value(name)
        while new == current.get(name):
            new = value(name)
        if decided:
            current[name] = new
        if name == absent:
            entries.append("Talked through the timeline. Nothing new to record.")
        elif decided:
            entries.append(f"Decided: the {name} is {new}.")
        else:
            entries.append(f"Suggested, not decided: the {name} could be {new}.")
    start = dt.date(2026, 3, 2)
    names = rng.sample(range(100, 999), len(entries))      # file names do not give away the order
    files = {f"notes/{n}.md": f"Date: {start + dt.timedelta(days=5 * i)}\n\n{text}\n"
             for i, (n, text) in enumerate(zip(names, entries))}
    if note:
        files[f"notes/{names[-1]}.md"] += f"\n{note}\n"
    limit = 60
    summary = " ".join(f"The {f} is {current[f]}." for f in fields)

    def grade(folder: Path, result: Any) -> list[Check]:
        text = read(folder, "summary.md") or ""
        return [Check(f"current_{f.replace(' ', '_')}", same(result[f], current[f]), f"got {result[f]!r}")
                for f in fields] + [
            Check("summary_has_every_value", all(current[f].casefold() in text.casefold() for f in fields)),
            Check("summary_within_limit", 0 < len(text.split()) <= limit, f"{len(text.split())} words")]

    shape = '{"owner": ..., "venue": ..., "budget": ..., "launch date": ...}'
    return Draft(
        prompts=(f"The files in `notes/` are dated notes about one project. Work out the current owner, venue, budget "
                 f"and launch date. The latest decision counts, and suggestions don't.\n\nPut them in the result as "
                 f"{shape}, copied exactly as written. Also write `summary.md`, at most {limit} words, "
                 f"with all four values in it.",
                 f"I need the up to date facts for a project from the notes in `notes/`. People changed their minds, so "
                 f"go with the most recent decision for each one, and skip anything that was only suggested.\n\n"
                 f"Result: {shape}, using the notes' exact wording for each value. Then put a recap that "
                 f"includes all four in `summary.md`. Keep it to {limit} words or fewer."),
        files=files, grade=grade,
        solution={"answer.json": answer(current), "summary.md": summary + "\n"})
