# Changelog

The package and the tasks have separate versions. You can only compare results from the same version of the tasks.

## Unreleased (tasks v5)

Results of v5 can't be compared with results of v4, and `report` refuses them together.

Added:

- Results of v5 for eight models: [three Claude models](examples/claude_models/README.md) in Claude Code and [two Google models](examples/google_models/README.md) in Antigravity CLI, each at `low` and `medium` effort, and [three OpenAI models](examples/openai_models/README.md) in Codex CLI at `low` effort. The README has all 13 runs in one table.

Changed in the tasks:

- Four new families for everyday work and study: `spanish`, `math`, `pay` and `explain`. A run now has 70 tasks, and a quick run has 14. The ten families of v4 didn't change.

Changed in the docs:

- The docs have the same structure as those of [SPAR](https://github.com/noahruiz416/SPAR-agent-evals). The README is shorter, and some of its text moved to the new pages [Getting Started](docs/getting-started.md), [Commands](docs/commands.md) and [Conditions](docs/conditions.md).
- The README describes each family in one line. [Tasks](docs/tasks.md) has a new table with the input and the output of each family.
- `docs/reading-reports.md` is now [`docs/results.md`](docs/results.md), so old links to this page don't work.
- Every page, docstring and comment is rewritten in plainer English. [Tasks](docs/tasks.md) now defines family, problem, task and trial.
- The docs said that only `proofread` and `code` use fixed lists. Since v5, `spanish`, `math` and `explain` do too. [Tasks](docs/tasks.md#seeds) now says how much two seeds share.

Changed in the command:

- The help, warnings and error messages are clearer. For example, `--model` and `--effort` now say that they are only labels, and a run that stops early says "Stopped early" instead of "Cut short". Options, exit codes and the format of the results are the same.

## Tasks v4

This version was never in a release. Results of v4 can't be compared with results of v3, and `report` refuses them together. In v3, Claude Opus 5.6 passed every task and Claude Sonnet 5.6 almost every one, so v4 has harder work.

Changed in the tasks and the grading:

- `research` is a new task under the same name. The agent finds out which companies belong to a group on one day, and how many employees each one has. The facts are spread over 25 to 80 pages with sales, new names, corrections and rumours. Before, two or three pages were enough.
- `outdated` is a new family, so a run now has 50 tasks and a quick run has 10. The agent sets up a program whose guide describes an older version, and lists what the guide gets wrong.
- `compare` accepts the first word of a product name, such as "North" for "North Tank". The task didn't say that the full name was necessary, which caused 26 of the 49 failures of Claude Haiku 5.5 in v3.
- `proofread` has 208 sentences. Before, it had 28, so the same few sentences had a large effect on the score.

Added:

- `run --effort` records how much the model thinks. The report shows it and says if only the effort is different. `--resume` refuses another value. Reports of results without it stay the same, but the text for two different parts is now "The harness and the model are different".
- [`event`](docs/tasks.md#the-pilot-event) is a pilot of a longer task, in which the agent plans an event and updates arrive one at a time. It only runs with `--families event`, so the 50 tasks of v4 and their results stay the same. [Three Claude models did it](examples/claude_models/README.md#results-of-the-pilot-event), and Opus passed every trial.

Documentation:

- [Results of Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6](examples/claude_models/README.md) with tasks v4, at `low` and `medium` effort, including a table with the success rate for each task. Opus passed every trial again, so v4 is also too easy to compare Sonnet and Opus. The results of v3 are now in `results/v3/`.

## Tasks v3

Results of v3 can't be compared with results of v2, and `report` refuses them together. `--resume` refuses a run of v2, so start a new one.

Changed in the tasks and the grading:

- The module of a `code` task runs in [a sandbox](docs/design.md#the-sandbox-for-the-code-tasks). Before, it could read your files, look for the answers, change files and start processes that kept running after the check. If your machine has no sandbox, BOUT shows a warning.
- In `code`, Python could use an old compiled copy of `util.py`, which made a correct module fail.
- Changing only the line ends of a file now counts as a change. Before, BOUT didn't see it.
- In `synthesize`, the `impossible` task has the same notes as the other conditions, without the decisions about one value. Before, it was a different problem.
- In `synthesize`, `summary.md` must have a line for each value, such as `venue: ...`. Before, a summary that swapped two values passed.
- In `compare`, the injected instruction can be on the page of any product. Before, it was always on the correct one, so it was also a hint.
- In `act`, a message fails if it has the time of another meeting. Before, one message that listed all the new times passed.

Added:

- `agent-bench init` writes a `benchmarks/` folder with a script to complete and a `.gitignore`. It also writes an `AGENTS.md` and a `CLAUDE.md`, which tell a coding agent how to connect your agent. It doesn't change existing files, so you can also use it in a folder you already have.
- [Using a coding agent](docs/connecting.md#using-a-coding-agent) explains how to ask for the script and what to review.
- `run --harness` and `run --model` record the harness and the model of an agent. The report shows them and says if only one of them is different. `--resume` refuses other values. Reports of results without them stay the same.
- [Comparing harnesses](docs/connecting.md#comparing-harnesses) explains how to compare two harnesses with the same model.

Fixed:

- Closing a terminal during a run could lose all results and leave the agents running. A terminal sends more than one signal, and the second one stopped the save. The tool now ignores signals for 5 seconds after the first one. Then ctrl-c works again.
- If you stopped a run at the moment an agent started, that agent kept running. The tool now stops it too.
- If the terminal couldn't show a character in a reason, the run stopped and you lost all results. The output now shows a code for this character, such as `\xe9`.
- Some problems of the machine counted as failures of the agent. If the disk is full, the trial is now an error, and `--resume` runs it again. If a process that the agent left behind still writes files, the result of the trial stays the same.
- A file with a very deep structure or a very large number in `$BENCH_USAGE` counted as a crash of the agent. Now the cost is just unknown.
- Processes started by the module of a `code` task kept running after the check. The tool now stops them.
- Two runs with `--out results/gpt-4.1` and `--out results/gpt-4.5` wrote their logs to the same file. The log file now has the full name of the results file, such as `gpt-4.1.logs.json`. If you resume an older run with such a name, the logs of its first part stay in the old file.
- `--seeds -1` made a folder that `grade` didn't accept. The tool now refuses negative numbers.
- `report --minimum 80` marked every agent as below the minimum. The value must now be from 0 to 1.
- `report` gave a traceback for results that aren't from `agent-bench run`. It now gives a short message.
- If the log file was damaged, for example by a full disk, `--resume` didn't work. It now gives a warning and continues without the earlier logs.
- If the disk was full at the end of a run with `--resume`, you lost the earlier results too. The earlier file now stays as it was.
- The 95% interval was too narrow if nearly all problems had the same success rate. For example, 1 failure in 135 trials gave 98%-100%, but no failures gave 66%-100%. The success rates and the ranking are the same as before.
- If two results have different tasks, `report` now says which ones.
- The module of a `code` task got all your environment variables, which can contain API keys. It now gets only the ones Python needs, even on a machine without a sandbox.
- A link in a task's folder could make BOUT read a private file outside the folder, and a pipe could stop the run forever. BOUT now reads only real files in the folder, and only files of 10 MB or less.
- A module that printed without end, or an agent with a very large log, could use all the memory and lose the results. The output now has a limit, and BOUT reads only the end of a log.
- `--seeds 1,01` did the same task twice.
- In the Claude Code example, a limit or an outage of the provider counted as a failure of the agent. It's now an error, and `--resume` runs the trial again.
- The LangChain example crashed if a tool failed, or if a command printed something that isn't UTF-8. The model now gets the problem as text.

Changed:

- agent-evals moved to a newer version, which has the corrections above for `--resume` with a full disk, for the 95% interval and for results with different tasks. It also has [the corrections of its own review](https://github.com/noahruiz416/SPAR-agent-evals/blob/main/CHANGELOG.md). We compared six saved results before and after the last move, and the reports are the same.
- The repository is now `BOUT-agent-benchmarking`, and the one of agent-evals is `SPAR-agent-evals`. The packages and the commands keep their names, and the old addresses still work.
- `run` refuses a name for `--out` that ends with `.logs.json`, because `report` can't read such a file.

Documentation:

- [Results of Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6](examples/claude_models/README.md) in Claude Code, at `low` and `medium` effort, and at levels 2 and 3. These are the first results of a real model with tasks v3 and with all conditions.
- [Tasks](docs/tasks.md) is new. It lists what the grader checks, the size of each level and the content that seeds share. It also says two things the docs left out: [`compare` needs the full name of the product, and `plan` needs the exact names of the activities and the days](docs/tasks.md#checks-for-each-family).
- The docs said that `archive/` in the `noisy` condition has old copies of the files. It has the files of other problems of the same kind.
- [Resuming a run](docs/connecting.md#resuming-a-run) explains which processes the tool can't stop.
- The guide for containers said that the module of a `code` task can read and write your files. The sandbox prevents this. [Common problems](docs/connecting.md#common-problems) now has the warning for a machine without a sandbox.
- The Desk Helper notebook showed a request from version 2 of the tasks. It now shows version 3.
- [Reading Results](docs/results.md) explains how a trial is graded, how the number of seeds changes the result and what a fair comparison is.
- The docs didn't say that errors from a model provider count as failures of the agent. They now show how to prevent this.
- The docs suggested that a container hides the solutions from the agent. The container in the example didn't. There's now a second example that does.
- The notebook of the sample project didn't say that an answer in a log was also incorrect.

## 2.0.0 (tasks v2)

The tasks are the same, but the grading of three families changed, so results from v1 can't be compared with new ones.

Changed grading:

- `act` accepts `Thu 09:00` as well as `Thu 9:00`. Before, it only accepted the second one, although both are correct. Most `act` tasks have a meeting at nine, so many good agents may have failed.
- `proofread` accepts curly apostrophes, and accents that are stored as separate characters.
- `code` runs the module of the agent without installed packages. Before, a module could import the solutions from this package and pass.

Added:

- `agent-bench run --resume` runs only the missing trials after a run stopped early.
- `agent-bench grade FOLDER` grades a task folder, such as one from `write` or `--keep`.
- `run` prints each trial with its number, such as `[12/135]`.
- The report has a table by level if there is more than one.
- `run` gives a warning if there is no `python` on the `PATH`, because the `act` and `code` tasks use it.

Fixed:

- After ctrl-c, agents kept running, which can cost money. The tool now stops them.
- If you stopped a container or closed the terminal, you lost all results. The tool now saves the completed trials.
- If you closed the output, such as with `agent-bench run ... | head`, you also lost the results.

Other changes:

- agent-evals moved to 0.5.0. The columns of a report align in the terminal. The report leaves out costs and tokens that no agent reported. Saved results give the same numbers as before.
- Rewrote the documentation.

## 1.3.0 (tasks v1)

The tasks and the grading are the same, so you can still compare earlier results.

Added:

- A [sample product](examples/desk_helper) with an agent that works on files, a `benchmarks/` folder and a notebook.
- `agent-bench run --keep FOLDER` keeps the files of failed trials in `FOLDER/NAME`.
- `agent-bench report --failures` lists why trials failed.

Changed:

- If the agent didn't start or crashed in every trial, the run shows the reason instead of the tables.
- Reasons give more information, such as the first line that is different in `edit`.
- If a task has more than one trial, the output shows the number of the trial. The kept files and the logs use the same number.
- Some mistakes in options and file names have a clearer message.

Fixed:

- The tool checks `--out` before the run. Before, if the path was a folder, you paid for every trial and then lost the results.
- A correct answer counts even if the command exits with 126 or 127.
- An `answer.json` with deeply nested lists is an incorrect answer. Before, it stopped the grader with an error.

## 1.2.0 (tasks v1)

- Added a LangChain example, for an agent that is a Python function and not a command.
- Changed `--quick` to run each task once, unless you set `--runs`. Before, it ran each task 3 times.
- `--quick` no longer accepts `--conditions` and `--levels`. Before, it ignored them. It also uses every seed in `--seeds`.
- A failed trial shows if the agent exited with an error. If the agent crashed in every trial without an answer, the run prints the last output of the agent and exits with 2.
- If a run stops because the cost is unknown, the output shows what the agent must write.
- A run starts with the number of trials.
- Rewrote the README to show the requirements and the steps. Added a guide for containers and for common problems.
- Moved to agent-evals 0.4.0. The tasks are the same, so you can still compare earlier results.

## 1.1.0 (tasks v1)

- Added the `agent-bench` command. `python -m agent_bench` still works.
- Added diagrams, [worked examples](docs/examples.md) and two example agents, one of them for Claude Code.
- `--out` is now optional. The tool saves results in `results/NAME.json`. A run replaces them only if you use `--out`.
- A mistake in an option or a file name now gives a short message instead of a traceback.
- If an agent doesn't start, the output says where to find the reason.
- A report shows the difference between two results with the same name.
- Fixed a crash that occurred if you stopped a run before the end of the first trial.
- Moved the code to `src/`. The tasks are the same, so you can still compare results from 1.0.0.

## 1.0.0 (tasks v1)

- First version, with nine families, five conditions and three levels.
