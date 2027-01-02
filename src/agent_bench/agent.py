"""Connects BOUT to agent-evals, so any agent that starts from a command line can do the tasks."""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from itertools import count
from pathlib import Path
from typing import Any, Iterable, Iterator

from agent_evals import AgentSpec, Case, KitError, Reply, Result, Suite, mock_tool

from . import VERSION
from .core import Task, kill, make_task, read, read_end

PARTS = ("harness", "model", "effort")      # what a run can record about its agent
NOT_STARTED = "agent_did_not_start"


def suite(tasks: Iterable[Task]) -> Suite:
    """The tasks as a suite, fixed to this version so that results of another one can't be mixed in."""
    return Suite([as_case(task) for task in tasks]).fixed(VERSION)


def behaviors(task: Task) -> list[str]:
    """The behaviors that a task counts for, by the names agent-evals uses. There can be more than one."""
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
    """Tasks that share a world differ only in condition. The tag marks them as one cluster, because they aren't independent."""
    content = json.dumps([task.files, task.solution()], sort_keys=True, ensure_ascii=False)
    spec = {"family": task.family, "condition": task.condition, "level": task.level, "seed": task.seed}
    return Case(name=task.id, severity="major", source="benchmark",
                tags=[f"family:{task.family}", f"condition:{task.condition}", f"level:{task.level}", f"world:{task.world}",
                      *(f"behavior:{b}" for b in behaviors(task))],
                setup={"now": "2026-01-01 00:00", "task": spec, "content": hashlib.sha256(content.encode()).hexdigest()},
                input=[[task.prompt]], expected={"changed": {}})


@mock_tool()
def read_task(state):
    return state["task"]


@dataclass
class Trials:
    """What the trials of one run share."""

    command: str
    timeout: float
    logs: list = field(default_factory=list)                        # what the agent printed in each failed trial
    keep: Path | None = None                                        # a folder for the files of each failed trial
    numbers: dict[str, Iterator[int]] = field(default_factory=dict) # the trial numbers that are still free, by task
    running: set[subprocess.Popen] = field(default_factory=set)
    stopped: bool = False
    starting: threading.Lock = field(default_factory=threading.Lock)    # held while an agent starts

    def agent(self, name: str, **parts: str) -> AgentSpec:
        """The parts, such as the harness and the model, are saved with every trial."""
        return AgentSpec(start=lambda env: CommandSession(env, self), tools=[read_task], versions={"agent": name, **parts})

    def stop(self) -> None:
        """Stops every running agent. Otherwise they would keep working after ctrl-c and cost money."""
        self.stopped = True
        with self.starting:                                     # wait for an agent that is just starting, so it is in the list too
            for process in list(self.running):
                kill(process)


class CommandSession:
    """One attempt in a fresh folder. The folder isn't a sandbox: see docs/connecting.md."""

    def __init__(self, env, trials: Trials):
        self.env, self.trials = env, trials

    def send(self, message: str) -> Reply:
        try:
            return self.trial()
        except PermissionError:                                 # the agent removed the access to its own folder
            raise
        except OSError as error:                                # such as a full disk
            raise KitError(f"this machine could not do the trial: {error}") from error

    def trial(self) -> Reply:
        task = make_task(**self.env.tools_for("benchmark")["read_task"]())
        trial = next(self.trials.numbers.setdefault(task.id, count(1)))
        with temporary_folder() as folder, temporary_folder() as side:
            usage, log = side / "usage.json", side / "log.txt"
            task.write(folder)
            started = time.monotonic()
            with hosted(task, folder) as host:
                code = run_in_shell(self.trials, folder, usage, log)
            if self.trials.stopped:
                raise KitError("the run was stopped")
            seconds = round(time.monotonic() - started, 2)
            self.report_usage(usage)
            answered = os.path.exists(folder / "answer.json")        # Path.exists() can raise an error for a strange link
            if code in (126, 127) and not answered:             # the shell could not start the agent
                self.keep_log(task, trial, log)
                raise KitError(NOT_STARTED)
            failed = [str(check) for check in [*task.grade(folder), *(host.checks() if host else [])] if not check.ok]
            crashed = code not in (0, None) and not answered
            if code is None:
                failed.insert(0, "timed_out")
            elif code and failed:                               # if the work is right, the exit code does not matter
                failed.insert(0, f"agent_exited_with_code_{code}")
            if failed:
                self.keep_log(task, trial, log)
                if self.trials.keep:
                    keep_files(folder, self.trials.keep / f"{task.id}-{trial}")
        # what the agent printed stays out of the reply, because replies are saved in the results
        return Reply("finished", data={"failed": failed, "seconds": seconds, "crashed": crashed, "trial": trial})

    def report_usage(self, usage: Path) -> None:
        try:
            reported = json.loads(read(usage.parent, usage.name) or "")
            amounts = {k: reported.get(k) for k in ("tokens_in", "tokens_out", "cost")}
            for name, value in amounts.items():                 # anything but a real amount is unknown
                if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                    amounts[name] = None
        except (OSError, ValueError, AttributeError, RecursionError, OverflowError):
            return
        self.env.model_call("agent", "all calls", **amounts)

    def keep_log(self, task: Task, trial: int, log: Path) -> None:
        said = (read_end(log.parent, log.name, 2000) or b"").decode(errors="replace")      # the agent can delete it
        self.trials.logs.append({"task": task.id, "trial": trial, "log": said})


@contextmanager
def hosted(task: Task, folder: Path) -> Iterator[Any]:
    """Some tasks react to the agent during the trial. This watches the folder until the agent ends."""
    if not task.draft.host:
        yield None
        return
    host, over = task.draft.host(folder), threading.Event()

    def watch() -> None:
        while not over.wait(0.05):
            host.look()

    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    try:
        yield host
    finally:
        over.set()
        watcher.join()


@contextmanager
def temporary_folder() -> Iterator[Path]:
    """Stays behind if it can't be removed, because that must not change the result. A process that the agent left behind
    can still write files, and a container can leave files of another user."""
    folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    try:
        yield Path(folder.name)
    finally:
        with suppress(OSError, RecursionError):     # Python 3.10 and 3.11 don't ignore every error
            folder.cleanup()


def keep_files(folder: Path, place: Path) -> None:
    """Copies links as links, because the agent could point one anywhere. A problem here isn't the agent's mistake."""
    try:
        shutil.copytree(folder, place, symlinks=True)
    except OSError as error:
        print(f"warning: not every file of {place.name} was kept: {error}", file=sys.stderr)


def run_in_shell(trials: Trials, folder: Path, usage: Path, log: Path) -> int | None:
    """The exit code, or None if it ran out of time."""
    with log.open("wb") as out:
        with trials.starting:
            if trials.stopped:
                raise KitError("the run was stopped")
            process = subprocess.Popen(trials.command, shell=True, cwd=folder, stdin=subprocess.DEVNULL, stdout=out, stderr=out,
                                       start_new_session=True, env={**os.environ, "BENCH_USAGE": str(usage)})
            trials.running.add(process)
        try:
            return process.wait(trials.timeout)
        except subprocess.TimeoutExpired:
            return None
        finally:
            kill(process)                                       # also stop what the agent started
            process.wait()
            trials.running.discard(process)


def workspace(case, run) -> Result:
    """Whether the end state is right. It was graded in the folder, before the folder was removed."""
    turn = run.conversations[0].turns[0]
    if turn.data is None:
        return Result("n/a", "the workspace was not graded")
    failed = turn.data["failed"]
    return Result("fail", "; ".join(failed)) if failed else Result("pass")
