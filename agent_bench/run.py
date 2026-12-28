"""Run any agent you can start from a command line, and save what happened."""

from __future__ import annotations

import datetime as dt
import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Iterable

from . import VERSION
from .core import Task


def run_trial(command: str, task: Task, timeout: float) -> dict:
    """One attempt in a fresh folder. The folder is not a sandbox, see the README."""
    row = {"task": task.id, "world": task.world, "family": task.family, "condition": task.condition,
           "level": task.level, "status": "fail", "failed": [], "seconds": None,
           "tokens_in": None, "tokens_out": None, "cost": None}
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as side:
        folder, usage, log = Path(work), Path(side, "usage.json"), Path(side, "log.txt")
        task.write(folder)
        started = time.monotonic()
        with log.open("wb") as out:
            process = subprocess.Popen(command, shell=True, cwd=folder, stdin=subprocess.DEVNULL, stdout=out,
                                       stderr=out, start_new_session=True,
                                       env={**os.environ, "BENCH_USAGE": str(usage)})
            try:
                code = process.wait(timeout)
            except subprocess.TimeoutExpired:
                code = None
            try:
                os.killpg(process.pid, signal.SIGKILL)      # nothing keeps running after a trial
            except ProcessLookupError:
                pass
            process.wait()
        row["seconds"] = round(time.monotonic() - started, 2)
        if code in (126, 127):                              # the shell couldn't start the agent
            row["status"] = "error"
            row["failed"] = ["agent_did_not_start"]
        else:
            row["failed"] = [f"{c.name}: {c.detail}".rstrip(": ") for c in task.grade(folder) if not c.ok]
            if code is None:
                row["failed"].insert(0, "timed_out")
            row["status"] = "fail" if row["failed"] else "pass"
        try:
            reported = json.loads(usage.read_text())
            row.update({k: reported.get(k) for k in ("tokens_in", "tokens_out", "cost")})
        except (OSError, ValueError, AttributeError):
            pass
        row["log_tail"] = log.read_bytes()[-2000:].decode(errors="replace") if row["status"] != "pass" else ""
    return row


def run(command: str, name: str, tasks: Iterable[Task], runs: int = 3, timeout: float = 600,
        max_cost: float | None = None, show=lambda row: None) -> dict:
    tasks, trials, spent, complete = list(tasks), [], 0.0, True
    for attempt in range(1, runs + 1):                      # whole suite each time, so a cut-off is spread evenly
        for task in tasks:
            if max_cost is not None and spent >= max_cost:
                complete = False
                break
            row = {**run_trial(command, task, timeout), "attempt": attempt}
            if max_cost is not None and row["cost"] is None and row["status"] != "error":
                raise SystemExit("--max-cost needs the agent to report its cost in $BENCH_USAGE")
            spent += row["cost"] or 0
            trials.append(row)
            show(row)
    return {"suite": {"version": VERSION, "tasks": sorted(t.id for t in tasks), "runs": runs}, "agent": name,
            "date": dt.date.today().isoformat(), "timeout": timeout, "complete": complete, "trials": trials}
