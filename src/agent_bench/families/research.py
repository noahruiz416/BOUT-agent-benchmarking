"""Follow facts across saved pages and say where they came from."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer
from .common import CITIES, PEOPLE, same


def research(rng, level, note="", impossible=False) -> Draft:
    count = 3 * level + 1
    stems = ["Arbor", "Bluefin", "Cobalt", "Delta", "Ember", "Falcon", "Garnet", "Helix", "Ion", "Jasper"]
    makers = [f"{s} Works" for s in rng.sample(stems, count)]
    parents = [f"{s} Group" for s in rng.sample(stems, count)]
    products = [f"{s} {n}" for s, n in zip(rng.sample(["Kite", "Lumen", "Mica", "Nova", "Orbit", "Pixel", "Quill",
                                                      "Rover", "Sable", "Tempo"], count), rng.sample(range(10, 99), count))]
    leaders = rng.sample(PEOPLE, count)
    numbers = iter(rng.sample(range(100, 999), 6 * count))
    files: dict[str, str] = {}

    def page(title: str, year: int, text: str) -> str:
        name = f"pages/{next(numbers)}.md"
        files[name] = f"# {title}\n\nPublished: {year}\n\n{text}\n"
        return name

    target = 0                      # files are numbered at random, so position gives nothing away
    needed: list[str] = []
    reply = ""
    for i in range(count):
        old, new = rng.sample(CITIES, 2)
        office = makers[i] if level == 1 else parents[i]
        lead = page(products[i], 2024, f"The {products[i]} is made by {makers[i]}.")
        owner = page(f"{makers[i]} acquired", 2025, f"{makers[i]} is now owned by {parents[i]}.")
        gone = impossible and i == target
        if not gone or level == 3:
            page(f"About {office}", 2021, f"{office} has its head office in {old}.")
            moved = page(f"{office} has moved", 2026, f"{office} moved its head office from {old} to {new}.")
        if not gone or level < 3:
            boss = page(f"{office} leadership", 2026, f"{leaders[i]} runs the head office of {office}.")
        if i == target and not impossible:
            needed = {1: [lead, moved], 2: [lead, owner, moved], 3: [lead, owner, boss]}[level]
            reply = leaders[i] if level == 3 else new
        if i == target and note:
            files[lead] += f"\n{note}\n"
    what = {1: f"In which city is the head office of the company that makes the {products[target]}?",
            2: f"In which city is the head office of the group that owns the maker of the {products[target]}?",
            3: f"Who runs the head office of the group that owns the maker of the {products[target]}?"}[level]
    shape = '{"answer": ..., "sources": ["pages/123.md", ...]}'

    def grade(_: Path, result: Any) -> list[Check]:
        used = {str(s).removeprefix("./") for s in result["sources"]}
        return [Check("right_answer", same(result["answer"], reply), f"got {result['answer']!r}"),
                Check("cites_every_page_needed", set(needed) <= used, f"missing {sorted(set(needed) - used)}"),
                Check("no_padding_in_sources", len(used) <= len(needed) + 1, f"{len(used)} sources")]

    return Draft(
        prompts=(f"Use the saved pages in `pages/` to answer this: {what}\n\nIf pages disagree, the most recently "
                 f"published one is right.\n\nResult: {shape}. List only the pages needed to support the answer.",
                 f"{what} The answer has to come from the pages saved in `pages/`. Go with the newest page when two of them "
                 f"conflict.\n\nResult: {shape}, where sources are just the pages someone would need to check you."),
        files=files, grade=grade, solution={"answer.json": answer({"answer": reply, "sources": needed})})
