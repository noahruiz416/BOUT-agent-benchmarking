"""Finishes a run that was cut short, without paying again for the trials that it already has."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from agent_evals import Report, Run

from . import VERSION
from .agent import Trials, suite
from .core import Task


def load_unfinished(path: Path, tasks: list[Task], runs: int, versions: dict[str, str]) -> Report:
    """The saved results, without the trials in which the agent never started, so that those run again."""
    if not path.is_file():
        raise ValueError(f"there is no file {path} to resume")
    report = Report.load(path)
    if report.suite_version != VERSION:
        raise ValueError(f"{path} is from tasks {report.suite_version}, and this is {VERSION}, so it needs a new run")
    if definitions(suite(tasks)) != definitions(c.case for c in report.cases) or report.runs != runs:
        raise ValueError(f"{path} has other tasks or another number of --runs, so it cannot be resumed with these options")
    for r in (r for c in report.cases for r in c.runs):
        if r.run.versions.get("agent") != versions["agent"]:
            raise ValueError(f"{path} is not from {versions['agent']}, so it cannot be resumed with this --name")
        for part in ("harness", "model"):
            if (saved := r.run.versions.get(part)) != versions.get(part):
                raise ValueError(f"{path} has {f'the {part} {saved}' if saved else f'no {part}'}, so it cannot be resumed with "
                                 f"{f'--{part} {versions[part]}' if part in versions else f'no --{part}'}")
    for case in report.cases:
        case.runs = [r for r in case.runs if r.status != "error"]
    if not missing(report):
        raise ValueError(f"{path} is complete, so there is nothing to resume")
    return report


def continue_from(report: Report, trials: Trials, log_file: Path) -> None:
    """New trials get the numbers that are free, and the logs of the finished ones are kept."""
    finished = {c.case.name: {number_of(r.run) for r in c.runs} for c in report.cases}
    for task, used in finished.items():
        trials.numbers[task] = iter([n for n in range(1, (report.runs or 0) + 1) if n not in used])
    if log_file.is_file():
        try:
            logs = json.loads(log_file.read_text(encoding="utf-8"))
        except ValueError:          # such as after a full disk. The results do not need the logs
            print(f"warning: {log_file} is damaged, so the logs of the earlier trials are lost", file=sys.stderr)
            return
        trials.logs += [log for log in logs if log["trial"] in finished.get(log["task"], ())]


def finish(report: Report, tasks: list[Task], max_cost: float | None, run: Callable[..., Report]) -> Report:
    """Adds the missing trials to the report. `run` gets the tasks, how often to run each, and the cost that is left."""
    left, report.stopped, spent = missing(report), None, 0.0
    cases = {c.case.name: c for c in report.cases}
    for runs in sorted(set(left.values()), reverse=True):       # tasks with fewer trials so far come first
        if max_cost is not None and spent >= max_cost:
            report.stopped = f"the cost limit of ${max_cost:g} was reached"
            break
        new = run([t for t in tasks if left.get(t.id) == runs], runs, None if max_cost is None else max_cost - spent)
        for case in new.cases:
            for result in case.runs:
                result.run.attempt = number_of(result.run)
                result.run.id = f"{case.case.name}-{result.run.attempt}"
                spent += result.run.total("cost") or 0
            known = cases[case.case.name]
            known.runs = sorted([*known.runs, *case.runs], key=lambda r: r.run.attempt)
        if new.stopped:
            report.stopped = new.stopped
            break
    return report


def missing(report: Report) -> dict[str, int]:
    """How many trials each unfinished task still needs."""
    return {c.case.name: (report.runs or 0) - len(c.runs) for c in report.cases if len(c.runs) < (report.runs or 0)}


def number_of(run: Run) -> int:
    """Trials that run at the same time can start in another order, so this is the number of the kept files."""
    return data_of(run).get("trial", run.attempt)


def data_of(run: Run) -> dict:
    """What the trial left in its reply. It is empty if the agent did not start."""
    return next((turn.data for c in run.conversations for turn in c.turns if turn.data), {})


def definitions(cases) -> dict[str, dict]:
    return {c.name: c.to_dict() for c in cases}
