"""Turn saved results into a comparison."""

from __future__ import annotations

import random
import statistics
from collections import defaultdict

from .core import CONDITIONS


def rate(rows: list[dict]) -> float:
    return sum(r["status"] == "pass" for r in rows) / len(rows) if rows else 0.0


def by_world(rows: list[dict]) -> dict[str, float]:
    groups = defaultdict(list)
    for row in rows:
        groups[row["world"]].append(row)
    return {world: rate(group) for world, group in groups.items()}


def interval(values: list[float], draws: int = 4000) -> tuple[float, float]:
    """95% range from resampling whole problems, since runs of one problem aren't independent."""
    if set(values) in ({0.0}, {1.0}):                       # a clean sweep still isn't certainty
        slack = 0.025 ** (1 / len(values))
        return (slack, 1.0) if values[0] else (0.0, 1 - slack)
    rng = random.Random(0)
    means = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(draws))
    return means[int(draws * 0.025)], means[int(draws * 0.975) - 1]


def summarize(result: dict) -> dict:
    rows = [r for r in result["trials"] if r["status"] != "error"]
    tasks = defaultdict(list)
    for row in rows:
        tasks[row["task"]].append(row["status"] == "pass")
    passed = sum(r["status"] == "pass" for r in rows)
    costs = [r["cost"] for r in rows]
    known = bool(costs) and None not in costs               # a missing cost never counts as free
    split = lambda key: {v: rate([r for r in rows if r[key] == v]) for v in dict.fromkeys(r[key] for r in rows)}
    return {"agent": result["agent"], "trials": len(rows), "errors": len(result["trials"]) - len(rows),
            "success": rate(rows), "range": interval(list(by_world(rows).values())) if rows else (0.0, 0.0),
            "every_run": statistics.fmean(all(t) for t in tasks.values()) if tasks else 0.0,
            "cost_per_success": sum(costs) / passed if known and passed else None,
            "seconds": statistics.median(r["seconds"] for r in rows) if rows else None,
            "family": split("family"), "condition": split("condition")}


def report(results: list[dict], minimum: float = 0.5) -> str:
    if any(r["suite"] != results[0]["suite"] for r in results):
        raise ValueError("these results come from different versions, tasks or numbers of runs, so they can't be compared")
    pct = lambda x: f"{x:.0%}"
    pairs = [(summarize(r), r) for r in results]
    out = ["| Agent | Success | 95% range | Passed every run | Cost per success | Median time | Notes |", "|---|---|---|---|---|---|---|"]
    ok = [(s, r) for s, r in pairs if s["success"] >= minimum and r["complete"] and not s["errors"]]
    best = max(ok, key=lambda p: p[0]["success"], default=None)
    priced = [s for s, _ in ok if s["cost_per_success"] is not None]
    cheapest = min(priced, key=lambda s: s["cost_per_success"], default=None)
    for s, r in sorted(pairs, key=lambda p: -p[0]["success"]):
        notes = []
        if not r["complete"]:
            notes.append(f"{r.get('stopped') or 'stopped early'}, not ranked")
        if s["errors"]:
            notes.append(f"{s['errors']} trials didn't start, not ranked")
        if s["success"] < minimum:
            notes.append("below the minimum, not ranked")
        elif best and r is best[1]:
            notes.append("highest success")
        elif best and (s, r) in ok:
            a, b = by_world(best[1]["trials"]), by_world(r["trials"])
            gaps = [a[w] - b[w] for w in a]
            notes.append("behind the best" if any(gaps) and interval(gaps)[0] > 0 else "tied with the best")
        if s is cheapest and len(priced) > 1:
            notes.append("cheapest per success")
        cost = "unknown" if s["cost_per_success"] is None else f"${s['cost_per_success']:.4f}"
        time = "n/a" if s["seconds"] is None else f"{s['seconds']:.1f}s"
        low, high = s["range"]
        out.append(f"| {s['agent']} | {pct(s['success'])} | {pct(low)}-{pct(high)} | {pct(s['every_run'])} | {cost} | {time} | {', '.join(notes)} |")
    for key in ("condition", "family"):
        names = [c for c in CONDITIONS if any(c in s[key] for s, _ in pairs)] if key == "condition" else list(pairs[0][0][key])
        out += ["", f"| Success by {key} | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
        out += [f"| {s['agent']} | " + " | ".join(pct(s[key].get(n, 0)) for n in names) + " |" for s, _ in pairs]
    return "\n".join(out) + "\n"
