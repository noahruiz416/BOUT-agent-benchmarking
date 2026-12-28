# Handoff

The current state of this repository, for the next person or agent. AGENTS.md explains when to read and update it.

**Updated:** 2026-12-28

## State

Version 1 of the benchmark is finished, runs on `agent-evals` and is tested with simulated agents. No real agent has been run on it, so it is not known how hard it is for current models.

## In progress

| Task | Branch | Who | Where it stands |
| --- | --- | --- | --- |
| None | | | |

## Next

1. The owner needs to choose the agents or models to compare and a spending limit. Nothing that costs money can run before that.
2. After that, write a small wrapper for each agent that runs in a container and reports tokens and cost to `$BENCH_USAGE`.
3. Run `--quick` once per agent, read every failure and fix anything that is the fault of the benchmark. Then estimate the cost of the full run and get it approved.
4. Run the full set, save it in `results/v1/` and add the table to the README with the date and exact versions.

Two proposals are also waiting for the owner: the 50% success rate that an agent needs to be ranked, and a private task set that is loaded from a folder outside this repository. The private set is not built and should not be started without a yes.

## Good to know

- The owner chose this benchmark over the smaller one in `bench.py` on `develop` on 2026-12-28. Start from `main`, and do not build on or merge `develop`. That branch is still there, and only the owner decides if it is deleted.
- `code` has five functions and `proofread` has 28 sentences to draw from, so new seeds add less there.
- An agent that always says that the work cannot be done scores 20%, and all of it comes from `impossible`.
- With `--max-cost`, the run stops after a trial that does not report a usable cost, since the limit cannot be kept without it. The trials so far are saved, the run is not ranked and the exit code is 2. A wrapper should write its usage as it goes, so that a timeout does not cause this.
- Results are saved when a run ends, and also if it is stopped with Ctrl-C.
- The kit is not on PyPI, so `pyproject.toml` installs it from a commit on GitHub. Change this once it is published.

## Log

**2026-12-28, Codex, `docs/branch-workflow`.** Documented fork contributions, review and cleanup after merge. Checked documentation links and staged files.

**2026-12-28, Codex, `codex/refactor`.** Separated the calendar simulation and grader from the family registry. All 1,142 tests passed. Prompts, inputs, solutions and editable files matched the original for 405 generated tasks.

**2026-12-28, Codex, `codex/organize-docs`.** Moved the contributor guide and security policy into `.github/` to keep the root clear. Checked links and staged files.

**2026-12-28, Codex, `codex/agent-map`.** Grouped the handoff, writing guide and coding map in `agents/` so each task can start with the relevant files. Checked local links and staged files.

**2026-12-28, Codex, `codex/open-source-readiness`.** Added file checks, credential scanning and a contributor guide to keep trial logs, scratch results and private workspaces out of Git. All 1142 tests passed locally, along with file checks, workflow lint and a simulated credential test. No paid model ran.

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Moved the benchmark onto `agent-evals` and removed `run.py` and `report.py`. The tasks and the grading did not change. To check this, we ran a simulated agent with a mix of right answers, wrong answers, timeouts and failed starts on the old and the new code, for 540 trials over all levels. Every result, reason, cost and number in the report was the same.

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Fixed `--max-cost`, which threw away every paid trial if a later one did not report its cost. A cost that is not a real amount, such as text or a negative number, now counts as unknown. The tasks and the scoring did not change. All 1,139 tests passed locally on Python 3.10 and 3.13.

**2026-12-28, Claude Code, `claude/lucid-bohr-hkyz7b`.** Committed the v1 code as it was handed over, then added these notes and a workflow that runs the tests on Linux and macOS. All 1,133 tests passed locally on Python 3.10 and 3.13. An agent that does nothing scored 0% and one that always gives up scored 20%, which matches the README. No real agent was run. After that, the owner chose this version over the one on `develop`, and the notes were updated.
