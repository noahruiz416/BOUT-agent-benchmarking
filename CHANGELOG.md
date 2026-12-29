# Changelog

The package and the tasks have separate versions. Results can only be compared if the version of the tasks is the same.

## 2.0.0 (tasks v2)

The tasks are the same, but the grading of three families changed. Because of this, results from v1 cannot be compared with new ones.

Changed grading:

- `act` accepts `Thu 09:00` as well as `Thu 9:00`. It only accepted the second one before, although both are correct. Most of the `act` tasks have a meeting at nine, so this could fail many good agents.
- `proofread` accepts curly apostrophes, and accents that are stored as separate characters.
- `code` runs the module of the agent without installed packages. Before, a module could import the solutions from this package and pass.

Added:

- `agent-bench run --resume` runs only the trials that are missing after a run was cut short.
- `agent-bench grade FOLDER` grades a task folder, such as one from `write` or `--keep`.
- Each trial is printed with its number, such as `[12/135]`.
- The report has a table by level if there is more than one.
- `run` gives a warning if there is no `python` on the `PATH`, since the `act` and `code` tasks need it.

Fixed:

- After ctrl-c, agents that were still working kept running and could cost money. They are now stopped.
- Stopping a container or closing the terminal lost all results. The finished trials are now saved.
- Closing the output, such as with `agent-bench run ... | head`, also lost the results.

Other changes:

- agent-evals moved to 0.5.0. The columns of a report line up in the terminal, and costs or tokens that no agent reported are left out. Saved results give the same numbers as before.
- The documentation was rewritten.

## 1.3.0 (tasks v1)

The tasks and what passes are the same, so earlier results can still be compared.

Added:

- A [sample product](examples/desk_helper) with an agent that works on files, a `benchmarks/` folder and a notebook.
- `agent-bench run --keep FOLDER` keeps the files of failed trials in `FOLDER/NAME`.
- `agent-bench report --failures` lists why trials failed.

Changed:

- If the agent did not start or crashed in every trial, the run shows the reason and leaves out the tables.
- Reasons say more, such as the first line that is different in `edit`.
- The number of a trial is shown if there are several, and is the same for the kept files and the logs.
- Several mistakes in options and file names have a clearer message.

Fixed:

- `--out` is checked before the run. A folder there lost the results after every trial had been paid for.
- A correct answer counts even if the command exits with 126 or 127.
- An `answer.json` with deeply nested lists is a wrong answer. It stopped the grader with an error before.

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
