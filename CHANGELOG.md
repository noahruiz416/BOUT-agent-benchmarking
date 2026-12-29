# Changelog

The package and the tasks have separate versions. You can only compare results that have the same version of the tasks.

## Unreleased (tasks v2)

Only the documentation changed:

- [Tasks](docs/tasks.md) is new. It lists what the grader checks, the size of each level and the content that seeds share.
- [Reading a Report](docs/reading-reports.md) explains how a trial is graded, how the number of seeds changes the result and what a fair comparison is.
- The docs did not say that errors from a model provider count as failures of the agent. They now show how to prevent this.
- The docs suggested that a container hides the solutions from the agent. The container in the example did not do this. There is now a second example that does.
- The notebook of the sample project did not say that an answer in a log was also incorrect.

## 2.0.0 (tasks v2)

The tasks are the same, but the grading of three families changed. For this reason, you cannot compare results from v1 with new results.

Changed grading:

- `act` accepts `Thu 09:00` as well as `Thu 9:00`. Before, it only accepted the second one, but the two are correct. Most of the `act` tasks have a meeting at nine, so it was possible that many good agents failed.
- `proofread` accepts curly apostrophes, and accents that are stored as separate characters.
- `code` runs the module of the agent without installed packages. Before, it was possible for a module to import the solutions from this package and pass.

Added:

- `agent-bench run --resume` runs only the missing trials after a run stopped early.
- `agent-bench grade FOLDER` grades a task folder, such as one from `write` or `--keep`.
- `run` prints each trial with its number, such as `[12/135]`.
- The report has a table by level if there is more than one.
- `run` gives a warning if there is no `python` on the `PATH`, because the `act` and `code` tasks use it.

Fixed:

- After ctrl-c, agents continued to run, and this can cost money. The tool now stops them.
- If you stopped a container or closed the terminal, you lost all results. The tool now saves the completed trials.
- If you closed the output, such as with `agent-bench run ... | head`, you also lost the results.

Other changes:

- agent-evals moved to 0.5.0. The columns of a report align in the terminal. The report does not show costs or tokens that no agent reported. Saved results give the same numbers as before.
- Rewrote the documentation.

## 1.3.0 (tasks v1)

The tasks and the grading are the same, so you can still compare earlier results.

Added:

- A [sample product](examples/desk_helper) with an agent that works on files, a `benchmarks/` folder and a notebook.
- `agent-bench run --keep FOLDER` keeps the files of failed trials in `FOLDER/NAME`.
- `agent-bench report --failures` lists why trials failed.

Changed:

- If the agent did not start or crashed in every trial, the run shows the reason and does not show the tables.
- Reasons give more information, such as the first line that is different in `edit`.
- If a task has more than one trial, the output shows the number of the trial. The kept files and the logs use the same number.
- Some mistakes in options and file names have a clearer message.

Fixed:

- The tool checks `--out` before the run. Before, if the path was a folder, you paid for every trial and then lost the results.
- A correct answer counts even if the command exits with 126 or 127.
- An `answer.json` with deeply nested lists is an incorrect answer. Before, it stopped the grader with an error.

## 1.2.0 (tasks v1)

- Added a LangChain example, for an agent that is a Python function and not a command.
- Changed `--quick` to run each task one time, unless you set `--runs`. Before, it ran each task 3 times.
- `--quick` does not accept `--conditions` and `--levels` now. Before, it ignored them. It also uses every seed in `--seeds`.
- A failed trial shows if the agent exited with an error. If the agent crashed in every trial without an answer, the run prints the last output of the agent and exits with 2.
- If a run stops because the cost is unknown, the output shows what the agent must write.
- A run starts with the number of trials.
- Rewrote the README to show the requirements and the steps. Added a guide for containers and for common problems.
- Moved to agent-evals 0.4.0. The tasks are the same, so you can still compare earlier results.

## 1.1.0 (tasks v1)

- Added the `agent-bench` command. `python -m agent_bench` still works.
- Added diagrams, [worked examples](docs/examples.md) and two example agents, one of them for Claude Code.
- `--out` is now optional. The tool saves results in `results/NAME.json`. A run replaces them only if you use `--out`.
- A mistake in an option or a file name now gives a short message, and no traceback.
- If an agent does not start, the output says where to find the reason.
- A report shows the difference between two results with the same name.
- Fixed a crash that occurred if you stopped a run before the end of the first trial.
- Moved the code to `src/`. The tasks are the same, so you can still compare results from 1.0.0.

## 1.0.0 (tasks v1)

- First version, with nine families, five conditions and three levels.
