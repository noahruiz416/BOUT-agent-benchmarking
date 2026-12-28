"""Command line: python -m agent_bench list | write | run | report"""

import argparse
import json
from pathlib import Path

from .core import CONDITIONS, LEVELS, make_task
from .families import FAMILIES
from .report import report
from .run import run


def numbers(text: str) -> list[int]:
    return [int(x) for x in text.split(",")]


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
    go.add_argument("--out", type=Path, required=True)
    show = commands.add_parser("report", help="compare saved results")
    show.add_argument("results", type=Path, nargs="+")
    show.add_argument("--minimum", type=float, default=0.5, help="success rate needed to be ranked")
    args = parser.parse_args()

    if args.do == "report":
        print(report([json.loads(p.read_text()) for p in args.results], args.minimum))
        return 0
    if args.quick:
        args.conditions, args.levels, args.seeds = "base", [1], args.seeds[:1]
    tasks = [make_task(f, c, level, seed) for seed in args.seeds for level in args.levels
             for f in args.families.split(",") for c in args.conditions.split(",")]
    if args.do == "list":
        print("\n".join(t.id for t in tasks))
    elif args.do == "write":
        for task in tasks:
            task.write(args.folder / task.id)
        print(f"wrote {len(tasks)} tasks to {args.folder}")
    else:
        result = run(args.agent, args.name, tasks, args.runs, args.timeout, args.max_cost,
                     lambda row: print(f"{row['status']:5} {row['task']}  {'; '.join(row['failed'])[:120]}", flush=True))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        # Agent output can hold names and paths from this machine, so it goes in a separate, git-ignored file.
        logs = [{k: row[k] for k in ("task", "attempt")} | {"log": row.pop("log_tail")} for row in result["trials"]]
        args.out.with_suffix(".logs.json").write_text(json.dumps([x for x in logs if x["log"]], indent=2))
        args.out.write_text(json.dumps(result, indent=2))
        print("\n" + report([result]))
        missing_cost = args.max_cost is not None and any(
            r["cost"] is None and r["status"] != "error" for r in result["trials"])
        if missing_cost:
            print("--max-cost needs the agent to report its cost in $BENCH_USAGE. The trials so far were saved.")
        if missing_cost or any(r["status"] == "error" for r in result["trials"]):
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
