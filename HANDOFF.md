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
2. After that, make a run with `--max-cost` save the trials it already has when one of them does not report a cost, since they would have been paid for. Then write a small wrapper for each agent that runs in a container and reports tokens and cost to `$BENCH_USAGE`.
3. Run `--quick` once per agent, read every failure and fix anything that is the fault of the benchmark. Then estimate the cost of the full run and get it approved.
4. Run the full set, save it in `results/v1/` and add the table to the README with the date and exact versions.
5. Once the `agent-evals` package has its command line, saved reports and compare, replace `run.py` and `report.py` with it. The scores for a saved set of workspaces have to come out the same before and after.

Two proposals are also waiting for the owner: the 50% success rate that an agent needs to be ranked, and a private task set that is loaded from a folder outside this repository. The private set is not built and should not be started without a yes.

## Good to know

- The owner chose this benchmark over the smaller one in `bench.py` on `develop` on 2026-12-28. Start from this branch until it is merged into `main`, and do not build on or merge `develop`. That branch is still there, and only the owner decides if it is deleted.
- `code` has five functions and `proofread` has 28 sentences to draw from, so new seeds add less there.
- An agent that always says that the work cannot be done scores 20%, and all of it comes from `impossible`.
- With `--max-cost`, the run stops with an error if a single trial does not report its cost, and none of the trials before it are saved. An agent that times out before it writes its usage would cause this. It was confirmed with a simulated agent and should be fixed before the first paid run.

## Log

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Committed the v1 code as it was handed over, then added these notes and a workflow that runs the tests on Linux and macOS. All 1,133 tests passed locally on Python 3.10 and 3.13. An agent that does nothing scored 0% and one that always gives up scored 20%, which matches the README. No real agent was run. After that, the owner chose this version over the one on `develop`, and the notes were updated.
