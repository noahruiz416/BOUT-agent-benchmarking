"""Command line: python -m agent_bench list | write | run | report"""

import argparse
import json
import sys
from pathlib import Path

from agent_evals import Report, compare, evaluate

from .agent import command_agent, suite, workspace
from .core import CONDITIONS, LEVELS, make_task
from .families import FAMILIES


def numbers(text: str) -> list[int]:
    return [int(x) for x in text.split(",")]


def comparison(reports: list[Report], minimum: float) -> str:
    """The tables. Runs of one world aren't independent, so the 95% CI is a bootstrap that resamples whole worlds."""
    names = [next(r.run.versions["agent"] for c in report.cases for r in c.runs) for report in reports]
    return compare(reports, names, minimum=minimum, group="world").table()


def main() -> int:
    parser = argparse.ArgumentParser(prog="agent_bench", description=__doc__)
    commands = parser.add_subparsers(dest="do", required=True)
    pick = argparse.ArgumentParser(add_help=False)
    pick.add_argument("--families", default=",".join(FAMILIES))
    pick.add_argument("--conditions", default=",".join(CONDITIONS))
    pick.add_argument("--levels", type=numbers, default=[2], help=f"any of {LEVELS}")
    pick.add_argument("--seeds", type=numbers, default=[1], help="more seeds means more problems")
    pick.add_argument("--quick", action="store_true", help="one easy problem per family")
    commands.add_parser("list", parents=[pick], help="show the tasks")
    write = commands.add_parser("write", parents=[pick], help="write tasks to a folder to look at")
    write.add_argument("folder", type=Path)
    go = commands.add_parser("run", parents=[pick], help="run an agent")
    go.add_argument("--agent", required=True, help="command to run in the task folder")
    go.add_argument("--name", required=True)
    go.add_argument("--runs", type=int, default=3)
    go.add_argument("--timeout", type=float, default=600, help="seconds per trial")
    go.add_argument("--max-cost", type=float, help="stop after spending this much, in dollars")
    go.add_argument("--parallel", type=int, default=1, help="trials at the same time")
    go.add_argument("--out", type=Path, required=True)
    show = commands.add_parser("report", help="compare saved results")
    show.add_argument("results", type=Path, nargs="+")
    show.add_argument("--minimum", type=float, default=0.5, help="success rate needed to be ranked")
    args = parser.parse_args()

    if args.do == "report":
        print(comparison([Report.load(p) for p in args.results], args.minimum))
        return 0
    if args.quick:
        args.conditions, args.levels, args.seeds = "base", [1], args.seeds[:1]
    tasks = [make_task(f, c, level, seed) for seed in args.seeds for level in args.levels
             for f in args.families.split(",") for c in args.conditions.split(",")]
    if args.do == "list":
        print("\n".join(t.id for t in tasks))
        return 0
    if args.do == "write":
        for task in tasks:
            task.write(args.folder / task.id)
        print(f"wrote {len(tasks)} tasks to {args.folder}")
        return 0

    def show_trial(case, result) -> None:
        problem = result.first_problem()
        print(f"{result.status:5} {case.name}  {problem[1].reason[:120] if problem else ''}", flush=True)

    logs: list = []
    # the agent has its own limit, so the one for the kit only catches a trial that can't be cleaned up
    report = evaluate(command_agent(args.agent, args.name, args.timeout, logs), suite(tasks), runs=args.runs,
                      timeout=args.timeout + 60, checks=[workspace], max_cost=args.max_cost, parallel=args.parallel,
                      on_run=show_trial)
    report.save(args.out)
    # Agent output can hold names and paths from this machine, so it goes in a separate, git-ignored file.
    args.out.with_suffix(".logs.json").write_text(json.dumps(logs, indent=2))
    print("\n" + comparison([report], 0.5))
    if report.stopped:
        print(f"\nCut short: {report.stopped}. The trials so far were saved.", file=sys.stderr)
    return 2 if report.kit_broke() or report.stopped else 0


if __name__ == "__main__":
    raise SystemExit(main())
