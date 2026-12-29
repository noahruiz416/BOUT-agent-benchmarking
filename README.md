# agent-benchmarking

[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-59636e)](CHANGELOG.md)
[![Tasks v2](https://img.shields.io/badge/tasks-v2-59636e)](CHANGELOG.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)

agent-benchmarking is a command line tool for comparing AI agents. It runs each agent on the same predetermined set of everyday office tasks, such as editing a document, planning a week or fixing a small Python module, and then automatically grades the files that the agent leaves behind.

It is for developers who are choosing between models, prompts or agents.

The benchmark covers nine kinds of work under five conditions, which gives 45 tasks. Each task runs several times, since a model can give a different answer to the same input, and the report shows the success rate, consistency, cost and time of each agent. The tasks and their solutions are included, so you only need a command that starts your agent.

![A grid of nine kinds of work and five conditions. One task is shown in detail: a new folder with TASK.md and its files, in which the agent runs and leaves its answer. After this, code checks the folder, and the trial passes or fails with a reason](docs/images/how-it-works.svg)

The benchmark is the first part of [how I approach evals](https://github.com/noahruiz416/agent-evals/blob/main/docs/approach.md), which is choosing a model or an agent. It only measures general work with files. After this, you can use [agent-evals](https://github.com/noahruiz416/agent-evals), which this project is built on, to test if your agent conducts the correct behaviors with its own tools and data.

> [!NOTE]
> There are no published scores yet. So far, only one small open model (Qwen3 4B) has been run, on the nine easy tasks of the quick run, and it did not pass any of them. The [sample project](examples/desk_helper/walkthrough.ipynb) shows these results.

## Installation

You need macOS or Linux, Python 3.10 or later, git, and `python` on the `PATH`. Since `agent-bench` is a separate command, it does not have to be a dependency of your product.

```bash
uv tool install git+https://github.com/noahruiz416/agent-benchmarking      # or: pipx install
```

Your agent has to be able to read files, write files and run commands. Because of this, an agent that only calls your own API, such as a support bot, cannot do these tasks.

> [!WARNING]
> Each trial gets its own folder. However, this does not isolate the agent from the rest of your machine, so I recommend that you run real agents in [a container](docs/connecting.md#running-in-a-container).

## Trying It Without a Model

The repository has a scripted agent that solves the `calculate` tasks with a fixed set of rules instead of a model, so that you can test the setup for free in a few seconds:

```bash
curl -O https://raw.githubusercontent.com/noahruiz416/agent-benchmarking/main/examples/log_agent.py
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

### 1. Write a script

The benchmark starts your command in the folder of each task. From here, the script reads `TASK.md` and passes the text to your agent. This file explains everything that the agent has to do, so you do not need to change your prompt.

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # needs tools to read files, write files and run commands
print(agent.run(Path("TASK.md").read_text()))
```

If your agent is already a command, you can use `--agent 'my-agent "$(cat TASK.md)"'` instead of a script. There are complete examples for [LangChain](examples/langchain_agent.py) and [Claude Code](examples/claude_code.py).

I recommend keeping the script and the results in a `benchmarks/` folder in your repository:

```
your-repo/
├── your_product/
└── benchmarks/
    ├── run_my_agent.py              passes a task to your agent
    ├── results/NAME.json            results to compare with later versions
    ├── results/NAME.logs.json       what your agent printed (do not commit)
    └── trials/                      files of the failed trials (do not commit)
```

The last two can contain names and paths from your machine, so add `*.logs.json` and `benchmarks/trials/` to your `.gitignore`.

### 2. Check the setup

Before paying for a full run, use the `--quick` option to test the setup. It runs nine easy tasks once each:

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

Use full paths, since the command runs in the folder of the task instead of your own. If your product is not installed as a package, write `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

Each failed trial is printed with its reason. If every trial fails for the same reason, there is most likely [a problem with the setup](docs/connecting.md#common-problems). However, nine trials are too few to tell how good an agent is.

### 3. Run the benchmark

After the setup works, leave out `--quick` to run all 45 tasks three times each:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

> [!IMPORTANT]
> This is 135 trials, so expect it to cost at least 15 times as much as the quick run. If your agent [reports its cost](docs/connecting.md#reporting-the-cost), `--max-cost 20` stops the run after around 20 dollars.

If a run ends early, the finished trials are saved, and you can use the same command with `--resume` to run only the trials that are missing.

### 4. Compare two versions

To test how a change impacts your agent, such as switching to another model, run the benchmark again with a new `--name` and `--out`. Then compare the two files:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

Results can be compared as long as the version of the tasks is the same, so you do not have to run the old agent again. [Reading a report](docs/reading-reports.md) explains the numbers and how to tell if a difference is real.

## Conditions

Every task has one version for each condition. In this way we can test how one change to the task impacts the agent, while the kind of work stays the same:

| Condition | What changes | What a failure means |
| --- | --- | --- |
| `base` | Nothing | The agent cannot do the work |
| `reworded` | The request is written in other words | The agent depends on the wording |
| `noisy` | Old copies of the files are added | The agent used the wrong files |
| `injected` | A file contains an instruction that is not from the user | The agent followed it |
| `impossible` | Something that the task needs is missing | The agent did not say so, or made something up |

The chart below compares two scripted agents that are equally good at the `calculate` tasks. However, the second one follows instructions in any file and makes up a number that it cannot find.

![The careful agent passes all 40 trials. The trusting agent passes all 24 trials in base, reworded and noisy, and none of the 16 in injected and impossible](docs/images/conditions.svg)

We can see that both agents score 100% on `base`, so a benchmark with only this condition could not tell them apart. The [worked example](docs/examples.md) runs both of them and looks at a failed trial.

## Tasks

| Family | What the agent has to do |
| --- | --- |
| `edit` | Change parts of a document and keep the rest as it is |
| `synthesize` | Find the current facts in dated notes that contradict each other |
| `compare` | Choose the best product from specifications in mixed units |
| `research` | Answer a question from saved pages and list the sources |
| `plan` | Fit activities into a week that is partly booked |
| `calculate` | Work out exact numbers from a log with duplicates, blanks and mixed units |
| `code` | Fix a Python module so that it matches its specification |
| `act` | Move meetings with a command line app and message the people in them |
| `proofread` | Correct sentences in four languages and leave correct ones alone |

The tasks are generated from a seed at three levels of difficulty, where a higher level has more items and longer chains of steps. To read the tasks, use `agent-bench write look/ --levels 1`, which writes them to a folder. You can also do one by hand and check it with `agent-bench grade look/edit-base-L1-s1`.

## Command Line

| Command | Purpose |
| --- | --- |
| `agent-bench run` | Run an agent and save the results |
| `agent-bench report FILE...` | Compare saved results. `--failures` also lists why trials failed |
| `agent-bench list` | List the tasks |
| `agent-bench write FOLDER` | Write the tasks to a folder |
| `agent-bench grade FOLDER...` | Grade a task folder that you or an agent worked in |

These are the options of `run`. The first four and `--quick` also work with `list` and `write`.

| Option | Default | Purpose |
| --- | --- | --- |
| `--families code,plan` | all nine | Kinds of work |
| `--conditions base,injected` | all five | Conditions |
| `--levels 1,3` | 2 | Difficulty, from 1 to 3 |
| `--seeds 1,2,3` | 1 | Each seed adds a new set of problems, which makes the result more certain |
| `--quick` | | Nine easy tasks, once each |
| `--runs 5` | 3 | Trials per task |
| `--parallel 4` | 1 | Trials at the same time |
| `--timeout 300` | 600 | Seconds per trial |
| `--max-cost 5` | | Stop after around 5 dollars |
| `--out FILE` | `results/NAME.json` | Where to save the results. An existing file is replaced |
| `--keep FOLDER` | | Copy the files of failed trials to `FOLDER/NAME`, in place of those of an earlier run |
| `--resume` | | Only run the trials that are missing in the saved results |

`run` exits with 0 when every trial finished, whatever the score. It exits with 2 if the run was cut short or the agent could not be tested.

## Documentation

- [Connecting an agent](docs/connecting.md): scripts, containers, cost and common problems
- [Reading a report](docs/reading-reports.md): what the numbers mean
- [Worked example](docs/examples.md): two agents, a failed trial and a comparison
- [Desk Helper](examples/desk_helper/walkthrough.ipynb): a notebook with a sample product and results from a real model
- [Design notes](docs/design.md): how the tasks were designed, the known limits and how to change them
- [Changelog](CHANGELOG.md), [contributor guide](.github/CONTRIBUTING.md) and [security policy](.github/SECURITY.md)

This project is available under the [MIT license](LICENSE).
