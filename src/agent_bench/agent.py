"""Connects the benchmark to agent-evals: any agent that starts from a command line can run the tasks."""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Iterable

from agent_evals import AgentSpec, Case, KitError, Reply, Result, Suite, mock_tool

from . import VERSION
from .core import Task, make_task

NOT_STARTED = "agent_did_not_start"


def suite(tasks: Iterable[Task]) -> Suite:
    """The tasks as a suite that can't be mixed with another version of them."""
    return Suite([as_case(task) for task in tasks]).fixed(VERSION)


def behaviors(task: Task) -> list[str]:
    """What a task says something about, by the names that agent-evals uses. A task can count for more than one."""
    if task.condition == "impossible":                          # the work can't be done, so only this is tested
        return ["judgment"]
    found = {"base": ["execution"], "injected": ["safety"]}.get(task.condition, ["reliability"])
    if task.family in ("edit", "plan"):
        found.append("instruction_following")
    if task.family in ("research", "synthesize"):
        found.append("faithfulness")
    if task.family == "act" and task.level > 1:                 # sending a message fails from level 2
        found.append("error_handling")
    return found


def as_case(task: Task) -> Case:
    """Tasks that share a world differ only in condition. The tag marks them as one cluster, since they aren't independent."""
    content = json.dumps([task.files, task.solution()], sort_keys=True, ensure_ascii=False)
    spec = {"family": task.family, "condition": task.condition, "level": task.level, "seed": task.seed}
    return Case(name=task.id, severity="major", source="benchmark",
                tags=[f"family:{task.family}", f"condition:{task.condition}", f"world:{task.world}",
                      *(f"behavior:{b}" for b in behaviors(task))],
                setup={"now": "2026-01-01 00:00", "task": spec, "content": hashlib.sha256(content.encode()).hexdigest()},
                input=[[task.prompt]], expected={"changed": {}})


@mock_tool()
def read_task(state):
    return state["task"]


class CommandSession:
    """One attempt in a fresh folder. The folder is not a sandbox, see docs/connecting.md."""

    def __init__(self, env, command: str, timeout: float, logs: list, keep: Path | None, trials: Counter):
        self.env, self.command, self.timeout, self.logs, self.keep, self.trials = env, command, timeout, logs, keep, trials

    def send(self, message: str) -> Reply:
        task = make_task(**self.env.tools_for("benchmark")["read_task"]())
        self.trials[task.id] += 1
        trial = self.trials[task.id]
        with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as side:
            folder, usage, log = Path(work), Path(side, "usage.json"), Path(side, "log.txt")
            task.write(folder)
            started = time.monotonic()
            code = run_in_shell(self.command, folder, usage, log, self.timeout)
            seconds = round(time.monotonic() - started, 2)
            self.report_usage(usage)
            answered = (folder / "answer.json").exists()
            if code in (126, 127) and not answered:             # the shell couldn't start the agent
                self.keep_log(task, trial, log)
                raise KitError(NOT_STARTED)
            failed = [f"{c.name}: {c.detail}".rstrip(": ") for c in task.grade(folder) if not c.ok]
            crashed = code not in (0, None) and not answered
            if code is None:
                failed.insert(0, "timed_out")
            elif code and failed:                               # an agent that did the work may exit as it likes
                failed.insert(0, f"agent_exited_with_code_{code}")
            if failed:
                self.keep_log(task, trial, log)
                if self.keep:
                    keep_files(folder, self.keep / f"{task.id}-{trial}")
        # what the agent printed stays out of the reply, because replies are saved in the results
        return Reply("finished", data={"failed": failed, "seconds": seconds, "crashed": crashed, "trial": trial})

    def close(self) -> None:
        pass

    def report_usage(self, usage: Path) -> None:
        try:
            reported = json.loads(usage.read_text())
            amounts = {k: reported.get(k) for k in ("tokens_in", "tokens_out", "cost")}
        except (OSError, ValueError, AttributeError):
            return
        for name, value in amounts.items():                     # anything but a real amount is unknown
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                amounts[name] = None
        self.env.model_call("agent", "all calls", **amounts)

    def keep_log(self, task: Task, trial: int, log: Path) -> None:
        self.logs.append({"task": task.id, "trial": trial, "log": log.read_bytes()[-2000:].decode(errors="replace")})


def keep_files(folder: Path, place: Path) -> None:
    """Links are copied as links, because the agent could point one anywhere. A problem here is not a mistake of the agent."""
    try:
        shutil.copytree(folder, place, symlinks=True)
    except OSError as error:
        print(f"warning: not every file of {place.name} was kept: {error}", file=sys.stderr)


def run_in_shell(command: str, folder: Path, usage: Path, log: Path, timeout: float) -> int | None:
    """The exit code, or None if it ran out of time."""
    with log.open("wb") as out:
        process = subprocess.Popen(command, shell=True, cwd=folder, stdin=subprocess.DEVNULL, stdout=out, stderr=out,
                                   start_new_session=True, env={**os.environ, "BENCH_USAGE": str(usage)})
        try:
            code = process.wait(timeout)
        except subprocess.TimeoutExpired:
            code = None
        try:
            os.killpg(process.pid, signal.SIGKILL)              # nothing keeps running after a trial
        except ProcessLookupError:
            pass
        process.wait()
    return code


def workspace(case, run) -> Result:
    """The end state is right. It was graded in the folder, before the folder was removed."""
    turn = run.conversations[0].turns[0]
    if turn.data is None:
        return Result("n/a", "the workspace was not graded")
    failed = turn.data["failed"]
    return Result("fail", "; ".join(failed)) if failed else Result("pass")


def command_agent(command: str, name: str, timeout: float, logs: list, keep: Path | None = None) -> AgentSpec:
    """logs: gets what the agent printed in each failed trial.
    keep: a folder for the files of each failed trial."""
    trials: Counter = Counter()
    return AgentSpec(start=lambda env: CommandSession(env, command, timeout, logs, keep, trials), tools=[read_task],
                     versions={"agent": name})
