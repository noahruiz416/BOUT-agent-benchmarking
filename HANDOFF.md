# Handoff

The current state of this repository, for the next person or agent. AGENTS.md explains when to read and update it.

**Updated:** 2026-12-28

## State

Version 1 of the benchmark is finished and tested with simulated agents. No real agent has been run on it, so it is not known how hard it is for current models.

## In progress

| Task | Branch | Who | Where it stands |
| --- | --- | --- | --- |
| None | | | |

## Next

1. The owner needs to choose the agents or models to compare and a spending limit. Nothing that costs money can run before that.
2. After that, write a small wrapper for each agent that runs in a container and reports tokens and cost to `$BENCH_USAGE`.
3. Run `--quick` once per agent, read every failure and fix anything that is the fault of the benchmark. Then estimate the cost of the full run and get it approved.
4. Run the full set, save it in `results/v1/` and add the table to the README with the date and exact versions.
5. Once the `agent-evals` package has its command line, saved reports and compare, replace `run.py` and `report.py` with it. The scores for a saved set of workspaces have to come out the same before and after.

Two proposals are also waiting for the owner: the 50% success rate that an agent needs to be ranked, and a private task set that is loaded from a folder outside this repository. The private set is not built and should not be started without a yes.

## Good to know

- The owner chose this benchmark over the smaller one in `bench.py` on `develop` on 2026-12-28. Start from this branch until it is merged into `main`, and do not build on or merge `develop`. That branch is still there, and only the owner decides if it is deleted.
- `code` has five functions and `proofread` has 28 sentences to draw from, so new seeds add less there.
- An agent that always says that the work cannot be done scores 20%, and all of it comes from `impossible`.
- With `--max-cost`, the run stops after a trial that does not report a usable cost, since the limit cannot be kept without it. The trials so far are saved, the run is not ranked and the exit code is 2. A wrapper should write its usage as it goes, so that a timeout does not cause this.
- Results are saved when a run ends. Stopping it by hand still loses the trials so far.

## Log

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Fixed `--max-cost`, which threw away every paid trial if a later one did not report its cost. A cost that is not a real amount, such as text or a negative number, now counts as unknown. The tasks and the scoring did not change. All 1,139 tests passed locally on Python 3.10 and 3.13.

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Committed the v1 code as it was handed over, then added these notes and a workflow that runs the tests on Linux and macOS. All 1,133 tests passed locally on Python 3.10 and 3.13. An agent that does nothing scored 0% and one that always gives up scored 20%, which matches the README. No real agent was run. After that, the owner chose this version over the one on `develop`, and the notes were updated.
