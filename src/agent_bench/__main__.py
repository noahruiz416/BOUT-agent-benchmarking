"""Compare AI agents on the same everyday work."""

import argparse
import json
import re
import sys
from pathlib import Path

from agent_evals import Report, compare, evaluate

from . import VERSION, __version__
from .agent import command_agent, suite, workspace
from .core import CONDITIONS, Task, make_task
from .families import FAMILIES


def numbers(text: str) -> list[int]:
    return [int(x) for x in text.split(",")]


def names_of(reports: list[Report]) -> list[str]:
    names = [next((r.run.versions["agent"] for c in report.cases for r in c.runs), "no trials") for report in reports]
    return [f"{name} ({i})" if names.count(name) > 1 else name for i, name in enumerate(names, 1)]


def comparison(reports: list[Report], minimum: float) -> str:
    """The tables. Runs of one world aren't independent, so the 95% CI is a bootstrap that resamples whole worlds."""
    return compare(reports, names_of(reports), minimum=minimum, group="world").table()


def trial_line(case, result) -> str:
    problem = result.first_problem()
    return f"{result.status:5} {case.name}  {problem[1].reason[:120] if problem else ''}".rstrip()


def failures(reports: list[Report]) -> str:
    """Each trial that did not pass, and why."""
    lines = []
    for name, report in zip(names_of(reports), reports):
        lines += ["", f"{name}:", *(f"  {trial_line(c.case, r)}" for c in report.cases for r in c.runs if r.status != "pass")]
        if lines[-1] == f"{name}:":
            lines.append("  every trial passed")
    return "\n".join(lines)


def main() -> int:
    args = parse()
    try:
        return args.do(args)
    except (ValueError, OSError) as error:      # a mistake in a file or an option, so the message is enough
        print(f"error: {error}", file=sys.stderr)
    return 2


def parse() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="agent-bench", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}, tasks {VERSION}")
    commands = parser.add_subparsers(required=True, metavar="command")
    pick = argparse.ArgumentParser(add_help=False)
    pick.add_argument("--families", default=",".join(FAMILIES), help="separated by commas (default: all)")
    pick.add_argument("--conditions", help="separated by commas (default: all)")
    pick.add_argument("--levels", type=numbers, help="how hard, from 1 to 3 (default: 2)")
    pick.add_argument("--seeds", type=numbers, default=[1], help="each seed is another set of problems (default: 1)")
    pick.add_argument("--quick", action="store_true", help="only 9 easy tasks, once each, to check the setup")
    show = commands.add_parser("list", parents=[pick], help="show the tasks")
    show.set_defaults(do=list_command)
    write = commands.add_parser("write", parents=[pick], help="write tasks to a folder to look at")
    write.add_argument("folder", type=Path)
    write.set_defaults(do=write_command)
    go = commands.add_parser("run", parents=[pick], help="run an agent")
    go.add_argument("--agent", required=True, help="command to run in the task folder")
    go.add_argument("--name", required=True, help="what to call it in the report")
    go.add_argument("--runs", type=int, help="trials per task (default: 3, or 1 with --quick)")
    go.add_argument("--timeout", type=float, default=600, help="seconds per trial (default: 600)")
    go.add_argument("--max-cost", type=float, help="stop after spending this much, in dollars")
    go.add_argument("--parallel", type=int, default=1, help="trials at the same time (default: 1)")
    go.add_argument("--out", type=Path, help="where to save the results (default: results/NAME.json)")
    go.add_argument("--keep", type=Path, metavar="FOLDER", help="copy the files of each failed trial to this folder")
    go.set_defaults(do=run_command)
    show = commands.add_parser("report", help="compare saved results")
    show.add_argument("results", type=Path, nargs="+")
    show.add_argument("--minimum", type=float, default=0.5, help="success rate needed to be ranked (default: 0.5)")
    show.add_argument("--failures", action="store_true", help="also list each trial that failed, and why")
    show.set_defaults(do=report_command)
    return parser.parse_args()


def picked(args: argparse.Namespace) -> list[Task]:
    if args.quick and (args.conditions or args.levels):
        raise ValueError("--quick picks the conditions and the level itself, so leave out --conditions and --levels")
    conditions = ["base"] if args.quick else args.conditions.split(",") if args.conditions else CONDITIONS
    levels = [1] if args.quick else args.levels or [2]
    return [make_task(f, c, level, seed) for seed in args.seeds for level in levels
            for f in args.families.split(",") for c in conditions]


def list_command(args: argparse.Namespace) -> int:
    print("\n".join(t.id for t in picked(args)))
    return 0


def write_command(args: argparse.Namespace) -> int:
    tasks = picked(args)
    for task in tasks:
        task.write(args.folder / task.id)
    print(f"wrote {len(tasks)} tasks to {args.folder}")
    return 0


def report_command(args: argparse.Namespace) -> int:
    reports = [Report.load(p) for p in args.results]
    print(comparison(reports, args.minimum))
    if args.failures:
        print(failures(reports))
    return 0


def run_command(args: argparse.Namespace) -> int:
    tasks = picked(args)
    runs = args.runs if args.runs is not None else 1 if args.quick else 3
    if not args.out:
        args.out = Path("results", re.sub(r"[^\w.-]+", "-", args.name) + ".json")
        if args.out.exists():       # results cost money, so only an explicit --out replaces them
            raise ValueError(f"{args.out} exists already. Use another --name, or replace it with --out {args.out}")

    def show_trial(case, result) -> None:
        print(trial_line(case, result), flush=True)

    print(f"{len(tasks)} tasks, {runs} trial{'s' * (runs != 1)} each: {len(tasks) * runs} trials", flush=True)
    logs: list = []
    # the agent has its own limit, so the one for the kit only catches a trial that can't be cleaned up
    report = evaluate(command_agent(args.agent, args.name, args.timeout, logs, args.keep), suite(tasks), runs=runs,
                      timeout=args.timeout + 60, checks=[workspace], max_cost=args.max_cost, parallel=args.parallel,
                      on_run=show_trial)
    report.save(args.out)
    # Agent output can hold names and paths from this machine, so it goes in a separate, git-ignored file.
    log_file = args.out.with_suffix(".logs.json")
    log_file.write_text(json.dumps(logs, indent=2))
    print("\n" + comparison([report], 0.5))
    print(f"\nSaved in {args.out}. What the agent printed in failed trials is in {log_file}.")
    if args.keep and args.keep.exists():
        print(f"The files of the failed trials are in {args.keep}.")
    broke = sum(r.status == "error" for c in report.cases for r in c.runs)
    if broke:
        print(f"\nThe agent could not be tested in {broke} trials. If it did not start, {log_file} says why.", file=sys.stderr)
    crashed = never_worked(report)
    if crashed:
        last = next((lines[-1] for log in logs if (lines := log["log"].strip().splitlines())), "nothing")
        print(f"\nThe agent crashed in every trial and never wrote answer.json, so this says nothing about how good it is."
              f"\nThe last thing it printed: {last}", file=sys.stderr)
    if report.stopped:
        print(f"\nCut short: {report.stopped}. The trials so far were saved.", file=sys.stderr)
        if "did not report its cost" in report.stopped:
            print("With --max-cost, the agent has to write its cost to the file in $BENCH_USAGE, such as "
                  '{"tokens_in": 1200, "tokens_out": 90, "cost": 0.04}', file=sys.stderr)
    return 2 if report.kit_broke() or report.stopped or crashed else 0


def never_worked(report: Report) -> bool:
    """A command that fails in the same way each time is most likely wired up wrong."""
    runs = [r for c in report.cases for r in c.runs if r.status != "error"]
    return bool(runs) and all((r.run.conversations[0].turns[0].data or {}).get("crashed") for r in runs)


if __name__ == "__main__":
    raise SystemExit(main())
