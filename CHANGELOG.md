# Changelog

The package and the tasks have separate versions. Results can only be compared if the version of the tasks is the same.

## Unreleased

- Added a [sample product](examples/desk_helper) with an agent that works on files, a `benchmarks/` folder and a notebook.
- Added [how it fits into your project](README.md#how-it-fits-into-your-project): install it as a command of its own, and keep only a script and the results.
- Added `agent-bench run --keep FOLDER`, which keeps the files of failed trials.
- Added `agent-bench report --failures`, which lists why trials failed.

The tasks are the same, so earlier results can still be compared.

## 1.2.0 (tasks v1)

- Added a LangChain example, for an agent that is a Python function and not a command.
- Changed `--quick` to run each task once, unless you set `--runs`. It ran them 3 times before.
- `--quick` now refuses `--conditions` and `--levels`. It ignored them before. It also uses every seed in `--seeds`.
- A failed trial says so if the agent exited with an error. If it crashed in every trial without an answer, the run ends with the last thing it printed and exits with 2.
- If a run stops because the cost is unknown, the output shows what the agent has to write.
- A run starts with the number of trials.
- Rewrote the README around what you need and what to do, and added a guide for containers and for common problems.
- Moved to agent-evals 0.4.0. The tasks are the same, so earlier results can still be compared.

## 1.1.0 (tasks v1)

- Added the `agent-bench` command. `python -m agent_bench` still works.
- Added diagrams, [worked examples](docs/examples.md) and two example agents, one of them for Claude Code.
- `--out` is now optional. Results go in `results/NAME.json`, and a run never replaces them unless you ask for it with `--out`.
- A mistake in an option or a file name now gives a short message, and no traceback.
- If an agent cannot be started, the output says where to find the reason.
- Two results with the same name can be told apart in a report.
- Fixed a crash when a run was stopped before the first trial finished.
- Moved the code to `src/`. The tasks are the same, so results from 1.0.0 can still be compared.

## 1.0.0 (tasks v1)

- First version, with nine families, five conditions and three levels.
