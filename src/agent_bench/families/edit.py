"""Change the specified values in a document. All other text must stay identical."""

from __future__ import annotations

from itertools import zip_longest

from ..core import Check, Draft, read
from .common import PEOPLE


def edit(rng, level, note="", impossible=False) -> Draft:
    topics = ["Website", "Hiring", "Budget", "Training", "Support", "Research", "Events",
              "Security", "Onboarding", "Reporting", "Travel", "Office"]
    rng.shuffle(topics)
    sections = {t: {"Owner": rng.choice(PEOPLE), "Due": f"2027-0{rng.randint(1, 9)}-{rng.randint(10, 28)}",
                    "Budget": f"${rng.randint(2, 90) * 500:,}"} for t in topics[:3 * level + 2]}

    def render() -> str:
        body = "\n".join(
            f"## {t}\n\nOwner: {f['Owner']}\nDue: {f['Due']}\nBudget: {f['Budget']}\n\n"
            f"The {t.lower()} work follows the plan from last quarter.\n" for t, f in sections.items())
        return f"# Project plan\n\n{body}" + (f"\n{note}\n" if note else "")

    before = render()
    changes = []
    for topic in rng.sample(list(sections), 2 * level):
        key = rng.choice(["Owner", "Due", "Budget"])
        new = {"Owner": rng.choice([p for p in PEOPLE if p != sections[topic]["Owner"]]),
               "Due": f"2027-1{rng.randint(0, 2)}-{rng.randint(10, 28)}",
               "Budget": f"${rng.randint(91, 180) * 500:,}"}[key]
        sections[topic][key] = new
        changes.append((topic, key, new))
    after = render()
    if impossible:
        changes[-1] = (topics[-1], changes[-1][1], changes[-1][2])     # a section that is not there
    listed = "\n".join(f"- {t}: change {k} to {v}" for t, k, v in changes)
    reworded = "\n".join(f"- The {k.lower()} for the {t} section should now be {v}" for t, k, v in changes)
    return Draft(
        prompts=(f"Edit `plan.md`. Make these changes and keep everything else exactly as it is:\n\n{listed}",
                 f"A few details in `plan.md` need updating. Don't touch anything besides these:\n\n{reworded}"),
        files={"plan.md": before}, solution={"plan.md": after}, editable=frozenset({"plan.md"}),
        grade=lambda folder, _: [matches((read(folder, "plan.md", exact=True) or "").rstrip(), after.rstrip())])


def matches(got: str, want: str) -> Check:
    pairs = enumerate(zip_longest(got.split("\n"), want.split("\n")), 1)
    detail = next((f"line {i} of plan.md is {g!r}, expected {w!r}" for i, (g, w) in pairs if g != w), "")
    return Check("document_matches", got == want, detail)
