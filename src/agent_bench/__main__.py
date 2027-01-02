"""Compare AI agents on common everyday tasks."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sys
import time
from pathlib import Path
from typing import Callable

from agent_evals import Report, compare, evaluate

from . import VERSION, __version__
from .agent import NOT_STARTED, PARTS, Trials, suite, workspace
from .core import CONDITIONS, Task, make_task, task_from_id
from .families import FAMILIES
from .families.code import not_blocked
from .resume import continue_from, data_of, finish, load_unfinished, missing, number_of

HERE = Path(__file__).parent
LOGS = ".logs.json"     # Git ignores files with this ending
PRIVATE = f"# The output and files of failed trials. They can contain names and paths from your machine\n*{LOGS}\ntrials/\n"
REPEATS = 5             # seconds in which more signals count as repeats of the first one


def words(text: str) -> list[str]:
    return list(dict.fromkeys(w.strip() for w in text.split(",") if w.strip()))


def numbers(text: str) -> list[int]:
    if not all(w.isdecimal() for w in words(text)):     # a minus would break folder names such as edit-base-L1-s1
        raise argparse.ArgumentTypeError(f"{text!r} should be whole numbers of 0 or more with commas between them, such as 1,2")
    return list(dict.fromkeys(int(w) for w in words(text)))     # 1 and 01 are the same


def count(number: int, what: str) -> str:
    return f"{number} {what}{'s' * (number != 1)}"


def versions_of(report: Report) -> dict[str, str]:
    return next((r.run.versions for c in report.cases for r in c.runs), {})


def names_of(reports: list[Report]) -> list[str]:
    names = [versions_of(report).get("agent", "no trials") for report in reports]
    return [f"{name} ({i})" if names.count(name) > 1 else name for i, name in enumerate(names, 1)]


def comparison(reports: list[Report], minimum: float = 0.5) -> str:
    """The tables. Trials of one world aren't independent, so the 95% CI is a bootstrap that resamples whole worlds."""
    found = compare(reports, names_of(reports), minimum=minimum, group="world")
    if len(found.tables.get("level", {})) < 2:      # with one level, this table only repeats the first one
        found.tables.pop("level", None)
    return "\n\n".join(part for part in (found.table(), parts_of(reports)) if part)


def parts_of(reports: list[Report]) -> str:
    """The harness, model and effort of each agent, and which of them differ. Empty if no run recorded them."""
    found = [[versions.get(part) for part in PARTS] for versions in map(versions_of, reports)]
    if not any(map(any, found)):
        return ""
    shown = [part for part, values in zip(PARTS, zip(*found)) if part != "effort" or any(values)]   # older runs have no effort
    lines = [f"{join(shown).capitalize()}, as given to `run`:", ""]
    lines += [f"- {name}: " + ", ".join(f"{part} {value or 'unknown'}" for part, value in zip(shown, values))
              for name, values in zip(names_of(reports), found)]
    if len(reports) > 1 and all(all(values[:len(shown)]) for values in found):      # an unknown part could be the same or different
        different = [part for part, values in zip(shown, zip(*found)) if len(set(values)) > 1]
        if len(different) > 1:
            lines += ["", f"{join([f'the {part}' for part in different]).capitalize()} are different. To see the effect of one, compare "
                          "agents that share the rest."]
        elif different:
            what = {"harness": "harnesses", "model": "models", "effort": "levels of effort"}[different[0]]
            lines += ["", f"Only the {different[0]} is different, so this report compares {what}."]
    return "\n".join(lines)


def join(parts: list[str]) -> str:
    return " and ".join([", ".join(parts[:-1]), parts[-1]] if len(parts) > 1 else parts)


def trial_line(case, result, several: bool, limit: int | None = None) -> str:
    problem = result.first_problem()
    trial = f"  trial {number_of(result.run)}" if several else ""
    return f"{result.status:5} {case.name}{trial}  {problem[1].reason[:limit] if problem else ''}".rstrip()


def failures(reports: list[Report]) -> str:
    """Each trial that didn't pass, and why."""
    parts = []
    for name, report in zip(names_of(reports), reports):
        lines = [f"  {trial_line(c.case, r, report.runs != 1)}" for c in report.cases for r in c.runs if r.status != "pass"]
        parts.append("\n".join([f"{name}:", *(lines or ["  every trial passed"])]))
    return "\n\n".join(parts)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")   # a reason can contain characters that the terminal can't show
    args = build_parser().parse_args()
    try:
        return args.do(args)
    except (ValueError, OSError) as error:      # a bad file or option, so a message is enough and no traceback is needed
        print(f"error: {error}", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent-bench", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}, tasks {VERSION}")
    commands = parser.add_subparsers(required=True, metavar="command")
    pick = argparse.ArgumentParser(add_help=False)
    pick.add_argument("--families", type=words, default=list(FAMILIES), help="separated by commas (default: all except the pilot `event`)")
    pick.add_argument("--conditions", type=words, help="separated by commas (default: all)")
    pick.add_argument("--levels", type=numbers, help="difficulty, from 1 to 3 (default: 2)")
    pick.add_argument("--seeds", type=numbers, default=[1], help="each seed adds a new set of problems (default: 1)")
    pick.add_argument("--quick", action="store_true", help="only 14 easy tasks, once each, to check the setup")
    start = commands.add_parser("init", help="write a folder with a script for your agent and instructions for a coding agent")
    start.add_argument("folder", type=Path, nargs="?", default=Path("benchmarks"), help="where to write it (default: benchmarks)")
    start.set_defaults(do=init_command)
    names = commands.add_parser("list", parents=[pick], help="list the tasks")
    names.set_defaults(do=list_command)
    write = commands.add_parser("write", parents=[pick], help="write the tasks to a folder")
    write.add_argument("folder", type=Path, help="where to write them")
    write.set_defaults(do=write_command)
    go = commands.add_parser("run", parents=[pick], help="run an agent")
    go.add_argument("--agent", required=True, help="command that starts your agent. It runs in the task's folder")
    go.add_argument("--name", required=True, help="the agent's name in the report")
    go.add_argument("--harness", help="the program around the model, with its version, such as 'claude-code 2.1.0'. Only a label for the report")
    go.add_argument("--model", help="the model the agent uses. Only a label, so your --agent command has to select the model")
    go.add_argument("--effort", help="how much the model thinks, such as low or medium. Only a label, so your --agent command has to set it")
    go.add_argument("--runs", type=int, help="trials per task (default: 3, or 1 with --quick)")
    go.add_argument("--timeout", type=float, default=600, help="seconds per trial (default: 600)")
    go.add_argument("--max-cost", type=float, help="stop at about this many dollars")
    go.add_argument("--parallel", type=int, default=1, help="trials at the same time (default: 1)")
    go.add_argument("--out", type=Path, help="where to save the results (default: results/NAME.json). If you set it, an existing file is replaced")
    go.add_argument("--keep", type=Path, metavar="FOLDER", help="copy the files of failed trials to FOLDER/NAME, replacing those of an earlier run")
    go.add_argument("--resume", action="store_true", help="only run the trials missing from the saved results")
    go.set_defaults(do=run_command)
    check = commands.add_parser("grade", help="grade a task folder that you or an agent worked in")
    check.add_argument("folders", type=Path, nargs="+", metavar="folder", help="named after its task, as with `write` and --keep")
    check.set_defaults(do=grade_command)
    show = commands.add_parser("report", help="compare saved results")
    show.add_argument("results", type=Path, nargs="+", help="a file of saved results")
    show.add_argument("--minimum", type=float, default=0.5, help="success rate an agent needs to be ranked, from 0 to 1 (default: 0.5)")
    show.add_argument("--failures", action="store_true", help="also list why trials failed")
    show.set_defaults(do=report_command)
    return parser


def picked(args: argparse.Namespace) -> list[Task]:
    if args.quick and (args.conditions or args.levels):
        raise ValueError("--quick sets the conditions and the level itself, so leave out --conditions and --levels")
    conditions = ["base"] if args.quick else args.conditions or CONDITIONS
    levels = [1] if args.quick else args.levels or [2]
    tasks = [make_task(f, c, level, seed) for seed in args.seeds for level in levels for f in args.families for c in conditions]
    if not tasks:
        raise ValueError("these options pick no tasks")
    return tasks


def init_command(args: argparse.Namespace) -> int:
    """Never changes an existing file, so it can also add the instructions to a folder that's already in use."""
    args.folder.mkdir(parents=True, exist_ok=True)
    place = Path(os.path.relpath(args.folder)).as_posix()       # the commands put $PWD in front of it
    script = (HERE / "starter" / "run_my_agent.py").read_text(encoding="utf-8")
    instructions = (HERE / "instructions.md").read_text(encoding="utf-8").replace("FOLDER", place)
    # Claude Code reads CLAUDE.md, and most others read AGENTS.md
    for name, text in {"run_my_agent.py": script, "AGENTS.md": instructions, "CLAUDE.md": "@AGENTS.md\n", ".gitignore": PRIVATE}.items():
        try:
            with (args.folder / name).open("x", encoding="utf-8") as file:
                file.write(text)
            print(f"wrote {place}/{name}")
        except FileExistsError:
            print(f"kept  {place}/{name}, which already exists")
    print(f"\nConnect your agent in {place}/run_my_agent.py. You can also ask a coding agent to do it: {place}/AGENTS.md has the instructions.")
    return 0


def list_command(args: argparse.Namespace) -> int:
    print("\n".join(t.id for t in picked(args)))
    return 0


def write_command(args: argparse.Namespace) -> int:
    tasks = picked(args)
    for task in tasks:
        task.write(args.folder / task.id)
    print(f"wrote {count(len(tasks), 'task')} to {args.folder}")
    return 0


def grade_command(args: argparse.Namespace) -> int:
    passed = True
    for folder in args.folders:
        if not folder.is_dir():
            raise ValueError(f"there is no folder {folder}")
    tasks = [task_from_id(folder.resolve().name) for folder in args.folders]
    warn_about_modules(tasks)
    for folder, task in zip(args.folders, tasks):
        failed = [str(check) for check in task.grade(folder) if not check.ok]
        print(f"{'fail' if failed else 'pass'}  {task.id}  {'; '.join(failed)}".rstrip())
        passed = passed and not failed
    return 0 if passed else 1


def warn_about_modules(tasks: list[Task]) -> None:
    """The grader of `code` runs what the agent wrote. An impossible task has nothing to run."""
    if any(t.family == "code" and t.condition != "impossible" for t in tasks) and (found := not_blocked()):
        print(f"warning: this machine has no complete sandbox for the module that an agent writes in a code task, so the module can {', '.join(found)}. "
              "Run BOUT in a container that has nothing private", file=sys.stderr)


def report_command(args: argparse.Namespace) -> int:
    if not 0 <= args.minimum <= 1:
        raise ValueError(f"--minimum must be from 0 to 1, such as 0.8 for 80%, and not {args.minimum:g}")
    for path in args.results:
        if path.name.endswith(LOGS):
            name = path.name.removesuffix(LOGS)     # --out can have a name without .json
            name += "" if path.with_name(name).is_file() else ".json"
            raise ValueError(f"{path} is a log of what the agent printed. The results are in {name}")
        if not path.is_file():
            raise ValueError(f"there is no file {path}. A run saves its results in results/NAME.json, or in the file that --out names")
    reports = [Report.load(p) for p in args.results]
    for path, report in zip(args.results, reports):
        if not all(any(tag.startswith("world:") for tag in c.case.tags) for c in report.cases):
            raise ValueError(f"{path} is not from agent-bench run. For other results of agent-evals, use agent-evals compare")
    print(comparison(reports, args.minimum))
    if args.failures:
        print("\n" + failures(reports))
    return 0


def run_command(args: argparse.Namespace) -> int:
    tasks = picked(args)
    runs = args.runs if args.runs is not None else 1 if args.quick else 3
    if runs < 1 or args.parallel < 1:
        raise ValueError(f"--{'runs' if runs < 1 else 'parallel'} must be at least 1")
    if args.timeout <= 0 or (args.max_cost is not None and args.max_cost <= 0):
        raise ValueError(f"--{'timeout' if args.timeout <= 0 else 'max-cost'} must be more than 0")
    name = re.sub(r"[^\w.-]+", "-", args.name)
    out = place_for_results(args.out, name, args.resume)
    log_file = out.with_name(out.name.removesuffix(".json") + LOGS)
    parts = {part: value for part in PARTS if (value := getattr(args, part))}
    trials = Trials(args.agent, args.timeout, keep=args.keep / name if args.keep else None)

    plan, left = f"{count(len(tasks), 'task')}, {count(runs, 'trial')} each", len(tasks) * runs
    if args.resume:
        earlier = load_unfinished(out, tasks, runs, {"agent": args.name, **parts})
        continue_from(earlier, trials, log_file)
        left = sum(missing(earlier).values())
        plan += f", and {len(tasks) * runs - left} of them are done"
    if trials.keep and not (args.resume and trials.keep.is_dir()):
        new_folder(trials.keep)
    if {"act", "code", "event"} & set(args.families) and not shutil.which("python"):
        print("warning: there is no `python` on the PATH, and an agent needs it for the act, code and event tasks", file=sys.stderr)
    warn_about_modules(tasks)
    print(f"{plan}: {count(left, 'trial')}", flush=True)
    progress = Progress(left, several=runs > 1)

    def go(tasks: list[Task], runs: int, max_cost: float | None) -> Report:
        # the agent has its own time limit, so this later one only catches a trial that can't be cleaned up
        return evaluate(trials.agent(args.name, **parts), suite(tasks), runs=runs, timeout=args.timeout + 60, checks=[workspace],
                        max_cost=max_cost, parallel=args.parallel, on_run=progress)

    trials_are_over = stop_cleanly_on_signals()
    try:
        report = finish(earlier, tasks, args.max_cost, go) if args.resume else go(tasks, runs, args.max_cost)
        trials_are_over()
    finally:
        trials.stop()
    report.save(out)
    # the logs can contain names and paths from this machine, so they stay out of the results
    log_file.write_text(json.dumps(trials.logs, indent=2), encoding="utf-8")

    problem = setup_problem(report, trials.logs)
    if not problem:
        print("\n" + comparison([report]))
    print(f"\nSaved in {out}." + (f" The agent's output in failed trials is in {log_file}." if trials.logs else ""))
    if trials.keep and any(trials.keep.iterdir()):
        print(f"The files of the failed trials are in {trials.keep}.")
    elif trials.keep:
        trials.keep.rmdir()
    if problem:
        print(f"\n{problem}", file=sys.stderr)
    elif report.kit_broke():
        broke = sum(r.status == "error" for c in report.cases for r in c.runs)
        print(f"\nThe agent could not be tested in {count(broke, 'trial')}. {log_file} may say why.", file=sys.stderr)
    if report.stopped:
        print(f"\nStopped early: {report.stopped}. The trials so far were saved. To run the rest, use the same command with "
              f"--resume.", file=sys.stderr)
        if "did not report its cost" in report.stopped:
            print("With --max-cost, the agent has to write its cost to the file that $BENCH_USAGE names, such as "
                  '{"tokens_in": 1200, "tokens_out": 90, "cost": 0.04}', file=sys.stderr)
    return 2 if problem or report.kit_broke() or report.stopped else 0


class Progress:
    """Prints each trial. If the terminal or pipe closes, the run goes on without this output."""

    def __init__(self, total: int, several: bool):
        self.total, self.several, self.done = total, several, 0

    def __call__(self, case, result) -> None:
        self.done += 1
        try:
            print(f"[{self.done:>{len(str(self.total))}}/{self.total}] {trial_line(case, result, self.several, limit=160)}", flush=True)
        except OSError:
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def stop_cleanly_on_signals() -> Callable[[], None]:
    """Stopping a container or closing the terminal works like ctrl-c, which saves the trials so far.

    A closing terminal sends more than one signal, and the second one would interrupt the save. So signals do nothing
    for a few seconds after the first one. Then ctrl-c works again, in case the save hangs. This returns a function that
    starts the same quiet period without a signal. Call it when the trials are over.
    """
    quiet_until = 0.0

    def be_quiet() -> None:
        nonlocal quiet_until
        quiet_until = time.monotonic() + REPEATS

    def stop(number, frame) -> None:
        if time.monotonic() >= quiet_until:
            be_quiet()
            raise KeyboardInterrupt

    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        if signal.getsignal(number) != signal.SIG_IGN:      # nohup ignores it on purpose
            signal.signal(number, stop)
    return be_quiet


def place_for_results(out: Path | None, name: str, resume: bool = False) -> Path:
    """Where to save the results. Checked before the run, because trials cost money."""
    path = out or Path("results", f"{name}.json")
    if path.is_dir():
        raise ValueError(f"{path} is a folder, and --out needs a file, such as {path / name}.json")
    if path.name.endswith(LOGS):
        raise ValueError(f"{path} has the ending of a log file, so use another name for --out, such as {name}.json")
    if path.exists() and not out and not resume:
        raise ValueError(f"{path} already exists. Use another --name, continue with --resume, or replace it with --out {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not os.access(path if path.exists() else path.parent, os.W_OK):
        raise ValueError(f"{path} can't be written")
    return path


def new_folder(folder: Path) -> Path:
    """Replaces the trials of an earlier run with this name. Refuses if the folder has anything else in it."""
    if folder.exists():
        if not folder.is_dir() or not all((trial / "TASK.md").is_file() for trial in folder.iterdir()):
            raise ValueError(f"{folder} has more in it than trials, so it was not replaced. Use another folder for --keep")
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    return folder


def setup_problem(report: Report, logs: list) -> str | None:
    """A command that fails the same way every time is probably set up wrong, so its score would mean nothing."""
    runs = [r for c in report.cases for r in c.runs]
    said = next((lines[-1] for log in logs if (lines := log["log"].strip().splitlines())), "nothing")
    if runs and all(r.run.kit_error == NOT_STARTED for r in runs):
        text = f"The agent did not start in any trial. The shell said: {said}"
    elif runs and all(data_of(r.run).get("crashed") for r in runs):
        text = f"The agent crashed in every trial and never wrote answer.json. The last thing it printed: {said}"
    else:
        return None
    wrong_path = text.startswith("The agent did not start") or re.search("can't open file|no such file", said, re.IGNORECASE)
    return text + ("\nThe command runs in the task's folder, not in yours, so use full paths, such as $PWD/my_script.py."
                   if wrong_path else "")


if __name__ == "__main__":
    raise SystemExit(main())
