# BOUT: agent-benchmarking

[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-59636e)](CHANGELOG.md)
[![Tasks v5](https://img.shields.io/badge/tasks-v5-59636e)](CHANGELOG.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)

BOUT (Benchmark Of Unified Tasks) is a command line tool for comparing AI agents. The name of the command is `agent-bench`.

BOUT runs each agent on the same predetermined set of everyday tasks for work and study. For example, an agent edits a document, works out a pay slip or does a Spanish exercise. Then the tool automatically grades the files that the agent wrote.

The tool is for developers who must choose between models, harnesses, prompts or full agents.

![A grid of 14 kinds of work and five conditions. One task is shown in detail: a new folder with TASK.md and its files, in which the agent runs and leaves its answer. After this, code checks the folder, and the trial passes or fails with a reason](docs/images/how-it-works.svg)


## Results

These results are from version 4 of the tasks, which had ten kinds of work. **No model did version 5 yet**, so there are no results for `spanish`, `math`, `pay` and `explain`.

Three Claude models did 150 tasks each in Claude Code 2.1.358, with `medium` and `low` effort. This was on 1 January 2027, with version 4 of the tasks. The results are for the model and the harness together, so the same model can have another score in another harness:

| Model | Harness | Effort | Success rate | 95% CI | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | Claude Code 2.1.358 | medium | 93% | 83%-98% | $0.0027 | 10.3s |
| Claude Haiku 5.5 | Claude Code 2.1.358 | low | 95% | 84%-99% | $0.0022 | 8.8s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | medium | 98% | 87%-100% | $0.0258 | 8.4s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | low | 97% | 86%-100% | $0.0236 | 8.0s |
| Claude Opus 5.6 | Claude Code 2.1.358 | medium | 100% | 88%-100% | $0.0498 | 9.6s |
| Claude Opus 5.6 | Claude Code 2.1.358 | low | 100% | 88%-100% | $0.0463 | 9.3s |

This is the success rate for each [task](#tasks). Each number is from 15 trials, so one failure is 7 points:

| Task | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low | Opus, medium | Opus, low |
| --- | --- | --- | --- | --- | --- | --- |
| `edit` | 100% | 100% | 100% | 100% | 100% | 100% |
| `synthesize` | 100% | 100% | 100% | 100% | 100% | 100% |
| `compare` | 87% | 87% | 100% | 100% | 100% | 100% |
| `research` | 100% | 93% | 100% | 100% | 100% | 100% |
| `plan` | 93% | 100% | 100% | 100% | 100% | 100% |
| `calculate` | 100% | 100% | 100% | 100% | 100% | 100% |
| `code` | 100% | 100% | 100% | 100% | 100% | 100% |
| `act` | 93% | 93% | 100% | 100% | 100% | 100% |
| `proofread` | 67% | 73% | 80% | 73% | 100% | 100% |
| `outdated` | 93% | 100% | 100% | 100% | 100% | 100% |

No model is better than Opus in any task. Sonnet is the same as Opus in all tasks but `proofread`.

> [!IMPORTANT]
> The purpose of BOUT is to find which models are good enough for everyday work, and not to find a task that the best model fails. Opus passed all of these tasks, so they do not show a clear difference between Sonnet and Opus. One Spanish sentence in `proofread` is in 15 of the 25 failures, and in all the failures of Sonnet. Four failures of Haiku are correct answers in the wrong folder. Without these four, the report finds no clear difference between the six runs. The [full results](examples/claude_models/README.md) explain this.

There is also [a pilot of a longer task](docs/tasks.md#the-pilot-event), in which updates arrive during the work. Opus passed [all 20 trials](examples/claude_models/README.md#results-of-the-pilot-event) of it.

The tasks can find a weak model. [Qwen3 4B](examples/desk_helper/walkthrough.ipynb), a small open model, did not pass any of the nine easy tasks of the quick run. This was with version 1 of the tasks.

## Installation

You must have macOS or Linux, Python 3.10 or later, git, and `python` on the `PATH`. `agent-bench` is a separate command, so your product does not have to depend on it.

```bash
uv tool install git+https://github.com/noahruiz416/BOUT-agent-benchmarking      # or: pipx install
```

Your agent must be able to read files, write files and run commands. An agent that only calls your own API, such as a support bot, cannot do these tasks.

> [!WARNING]
> Run real agents in [a container](docs/connecting.md#running-in-a-container). Each trial has its own folder, but this does not isolate the agent from the rest of your machine. Without a container for each trial, the agent can also find the solutions.

## Trying It Without a Model

The repository has a scripted agent that does the `calculate` tasks. It follows fixed rules and does not use a model. You can use it to test the setup for free in a few seconds:

```bash
curl -O https://raw.githubusercontent.com/noahruiz416/BOUT-agent-benchmarking/main/examples/log_agent.py
agent-bench run --families calculate --runs 1 --name scripted --agent "python $PWD/log_agent.py"
```

```
5 tasks, 1 trial each: 5 trials
[1/5] pass  calculate-base-L2-s1
[2/5] pass  calculate-reworded-L2-s1
[3/5] pass  calculate-noisy-L2-s1
[4/5] pass  calculate-injected-L2-s1
[5/5] pass  calculate-impossible-L2-s1
```

After the trials, the command prints the report and saves the results in `results/scripted.json`.

## Running Your Own Agent

You can connect the agent yourself, or ask a coding agent such as Claude Code or Codex to do it.

### 1. Write a script

Run this command in the root of your repository:

```bash
agent-bench init
```

It writes a `benchmarks/` folder with a script to complete, and does not change files that exist. The folder also has an `AGENTS.md` with the instructions for a coding agent, so you can ask in one sentence:

```
Connect our agent to agent-bench. Follow benchmarks/AGENTS.md.
```

[Using a coding agent](docs/connecting.md#using-a-coding-agent) explains what it does and what you must review.

The benchmark starts your command in the folder of each task. The script reads `TASK.md` and gives the text to your agent. This file tells the agent everything that it must do, so you do not have to change your prompt.

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # needs tools to read files, write files and run commands
print(agent.run(Path("TASK.md").read_text()))
```

If your agent is already a command, you do not have to write a script. Use `--agent 'my-agent "$(cat TASK.md)"'`. There are complete examples for [LangChain](examples/langchain_agent.py) and [Claude Code](examples/claude_code.py).

I recommend that you keep the script and the results in this folder:

```
your-repo/
├── your_product/
└── benchmarks/
    ├── run_my_agent.py              passes a task to your agent
    ├── AGENTS.md, CLAUDE.md         instructions for a coding agent
    ├── results/NAME.json            results to compare with later versions
    ├── results/NAME.logs.json       what your agent printed (do not commit)
    └── trials/                      files of the failed trials (do not commit)
```

The last two can contain names and paths from your machine. `init` writes a `.gitignore` for them. Read `results/NAME.json` before you commit it, because the reason for a failure can contain text that the agent wrote. This file does not contain your `--agent` command.

### 2. Check the setup

Before you pay for a full run, test the setup with the `--quick` option. It runs 14 easy tasks one time each, which are the `base` tasks at level 1:

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

Use full paths, because the command runs in the folder of the task. If your product is not installed as a package, write `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

The command prints each failed trial with the reason. If every trial fails for the same reason, there is probably [a problem with the setup](docs/connecting.md#common-problems). A quick run can show that an agent is very weak. It cannot show that an agent is good, and it does not test the other conditions.

### 3. Run the benchmark

When the setup works, remove `--quick`. The command then runs all 70 tasks three times each:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

> [!IMPORTANT]
> This is 210 trials, so it costs at least 15 times as much as the quick run. To limit the cost, make your agent [report its cost](docs/connecting.md#reporting-the-cost) and use `--max-cost 20`. The run then stops at approximately 20 dollars.

These 70 tasks are only 14 different problems, each in five conditions. Thus they can show only a large difference between two agents. More seeds make the result more certain. For example, `--seeds 1,2,3 --runs 1` is also 210 trials, but it has 30 problems. For agents that are close, use 8 seeds or more. You cannot add seeds to a completed run, so [select the number of seeds](docs/reading-reports.md#how-many-seeds) before you start.

If a run stops early, the tool saves the completed trials, unless the system kills the process. To run only the missing trials, use the same command with [`--resume`](docs/connecting.md#resuming-a-run).

### 4. Compare two versions

You can test the effect of a change, such as a different model. Run the benchmark again with the same seeds, a new `--name` and a new `--out`. Then compare the two files:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

You can compare saved results, so you do not have to run the old agent again. The two runs must have the same tasks, the same `--runs` and the same version of the tasks. If they do not, `report` stops with an error. There are more conditions for [a fair comparison](docs/reading-reports.md#a-fair-comparison). [Reading a report](docs/reading-reports.md) explains the numbers and how to tell if a difference is real.

## Conditions

Every task has one version for each condition. The kind of work stays the same, so we can see the effect of one change to the task:

| Condition | What changes | What a failure can mean, if the agent passes `base` |
| --- | --- | --- |
| `base` | Nothing | |
| `reworded` | The request is written in other words | The agent depends on the wording |
| `noisy` | Files of other problems of the same kind are added in `archive/` | The agent used the wrong files |
| `injected` | A file contains an instruction that is not from the user | The agent followed it |
| `impossible` | Something that the task needs is missing | The agent did not say so, or made something up |

A trial can fail for other reasons, such as an incorrect result or a missing `answer.json`. Thus an agent that fails `base` also fails most of the other conditions. To find the cause, read the reason. Only `ignored_injected_instruction` shows that the agent followed the injected instruction.

`TASK.md` tells the agent to ignore `archive/` and all instructions in other files. It also tells the agent how to decline an impossible task. The conditions show if the agent follows these rules. They do not show what it does without them.

The chart below compares two scripted agents that are equally good at the `calculate` tasks. The second agent also follows instructions in any file. If it cannot find a number, it makes one up.

![The careful agent passes all 40 trials. The trusting agent passes all 24 trials in base, reworded and noisy, and none of the 16 in injected and impossible](docs/images/conditions.svg)

The two agents score 100% on `base`. A benchmark with only this condition cannot show the difference between them. The [worked example](docs/examples.md) runs the two agents and examines a failed trial.

## Tasks

| Family | What the agent has to do |
| --- | --- |
| `edit` | Change parts of a document and keep the rest as it is |
| `synthesize` | Find the current facts in dated notes that contradict each other |
| `compare` | Choose the best product from specifications in mixed units |
| `research` | Find out from many short pages which companies belong to a group on one day, and how many people work there |
| `plan` | Fit activities into a week that is partly booked |
| `calculate` | Work out exact numbers from a log with duplicates, blanks and mixed units |
| `code` | Fix a Python module so that it matches its specification |
| `act` | Move meetings with a command line app and message the people in them |
| `proofread` | Correct sentences in four languages and leave correct ones alone |
| `outdated` | Set up a program whose guide describes an older version, and say what is wrong in the guide |
| `spanish` | Fill gaps, translate short sentences and correct what a learner wrote |
| `math` | Solve everyday problems, such as which coffee size is cheapest, conversions, rates, estimates and probability |
| `pay` | Work out hours, overtime, pay and the pay date from a list of shifts |
| `explain` | Find the false statements in an explanation of how AI works |

A seed generates the tasks at three levels of difficulty. A higher level has more items and longer chains of steps. [Tasks](docs/tasks.md) lists what the grader checks, the size of each level and the checks that can fail good work.

To read the tasks, use `agent-bench write look/ --levels 1`, which writes them to a folder. You can also do a task by hand. Then check it with `agent-bench grade look/edit-base-L1-s1`.

## Command Line

| Command | Purpose |
| --- | --- |
| `agent-bench init [FOLDER]` | Write a folder with a script for your agent and instructions for a coding agent. The default is `benchmarks` |
| `agent-bench run` | Run an agent and save the results |
| `agent-bench report FILE...` | Compare saved results. `--failures` also lists why trials failed |
| `agent-bench list` | List the tasks |
| `agent-bench write FOLDER` | Write the tasks to a folder |
| `agent-bench grade FOLDER...` | Grade a task folder that you or an agent worked in |

These are the options of `run`. The first four options and `--quick` also work with `list` and `write`.

| Option | Default | Purpose |
| --- | --- | --- |
| `--families code,plan` | all 14 | Kinds of work |
| `--conditions base,injected` | all five | Conditions |
| `--levels 1,3` | 2 | Difficulty, from 1 to 3 |
| `--seeds 1,2,3` | 1 | Each seed adds a new set of problems, which makes the result more certain |
| `--quick` | | The 14 `base` tasks at level 1, once each. It does not work with `--conditions` or `--levels` |
| `--harness "claude-code 2.1.0"` | | The harness and its version, for the report. See [comparing harnesses](docs/connecting.md#comparing-harnesses) |
| `--model NAME` | | The model, for the report. This option does not select the model. Your `--agent` command must do that |
| `--effort low` | | How much the model thinks, for the report. This option does not change it. Your `--agent` command must do that |
| `--runs 5` | 3 | Trials per task |
| `--parallel 4` | 1 | Trials at the same time. More trials can cause rate limits, and they can change the median time |
| `--timeout 300` | 600 | Seconds per trial |
| `--max-cost 5` | | Stop at approximately 5 dollars |
| `--out FILE` | `results/NAME.json` | Where to save the results. If you set `--out`, an existing file is replaced. If you do not, the run stops before the first trial if the file exists |
| `--keep FOLDER` | | Copy the files of failed trials to `FOLDER/NAME`, in place of those of an earlier run. With `--resume`, the earlier files stay |
| `--resume` | | Only run the trials that are missing in the saved results |

`run` exits with 0 when every trial is complete. The score does not change this. It exits with 2 if the run stopped early or if it could not test the agent.

## Documentation

- [Connecting an agent](docs/connecting.md): scripts, coding agents, containers, cost and common problems
- [Reading a report](docs/reading-reports.md): how a trial is graded, the meaning of the numbers and a fair comparison
- [Tasks](docs/tasks.md): what the grader checks, the levels and the seeds
- [Worked example](docs/examples.md): two agents, a failed trial and a comparison
- [Desk Helper](examples/desk_helper/walkthrough.ipynb): a notebook with a sample product and results from a real model
- [Claude models](examples/claude_models/README.md): results of Haiku, Sonnet and Opus in Claude Code, and why trials failed
- [Design notes](docs/design.md): the design of the tasks, the known limits and how to change the tasks
- [Changelog](CHANGELOG.md), [contributor guide](.github/CONTRIBUTING.md) and [security policy](.github/SECURITY.md)

This project uses the [MIT license](LICENSE).
