# Getting Started

This guide connects your own agent, checks the setup, runs the full benchmark and compares two versions of the agent. It continues where the [quick start](../README.md#quick-start) ends.

- [The Folder](#the-folder)
- [Connect Your Agent](#connect-your-agent)
- [Check the Setup](#check-the-setup)
- [Run the Benchmark](#run-the-benchmark)
- [Compare Two Versions](#compare-two-versions)
- [Examples](#examples)

## The Folder

Run `agent-bench init` in the root of your repository. It writes a `benchmarks/` folder and does not change files that exist. I recommend that you also keep the results in this folder:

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

## Connect Your Agent

Your agent must be able to read files, write files and run commands. An agent that only calls your own API, such as a support bot, cannot do these tasks.

The benchmark starts your command in the folder of each task. The script reads `TASK.md` and gives the text to your agent. This file tells the agent everything that it must do, so you do not have to change your prompt.

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # needs tools to read files, write files and run commands
print(agent.run(Path("TASK.md").read_text()))
```

If your agent is already a command, you do not have to write a script. Use `--agent 'my-agent "$(cat TASK.md)"'`. There are complete examples for [LangChain](../examples/langchain_agent.py) and [Claude Code](../examples/claude_code.py).

A coding agent can write the script for you. [Using a Coding Agent](connecting.md#using-a-coding-agent) explains what it does and what you must review. [Connecting an Agent](connecting.md) gives more information about containers, cost and common problems.

## Check the Setup

Before you pay for a full run, test the setup with the `--quick` option. It runs 14 easy tasks one time each, which are the `base` tasks at level 1:

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

Use full paths, because the command runs in the folder of the task. If your product is not installed as a package, write `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

The command prints each failed trial with the reason. If every trial fails for the same reason, there is probably [a problem with the setup](connecting.md#common-problems). A quick run can show that an agent is very weak. It cannot show that an agent is good, and it does not test the other conditions.

## Run the Benchmark

When the setup works, remove `--quick`. The command then runs all 70 tasks three times each:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

> [!IMPORTANT]
> This is 210 trials, so it costs at least 15 times as much as the quick run. To limit the cost, make your agent [report its cost](connecting.md#reporting-the-cost) and use `--max-cost 20`. The run then stops at approximately 20 dollars.

These 70 tasks are only 14 different problems, each in five conditions. Thus they can show only a large difference between two agents. More seeds make the result more certain. For example, `--seeds 1,2,3 --runs 1` is also 210 trials, but it has 42 problems. For agents that are close, use 8 seeds or more. You cannot add seeds to a completed run, so [select the number of seeds](results.md#how-many-seeds) before you start.

If a run stops early, the tool saves the completed trials, unless the system kills the process. To run only the missing trials, use the same command with [`--resume`](connecting.md#resuming-a-run).

## Compare Two Versions

You can test the effect of a change, such as a different model. Run the benchmark again with the same seeds, a new `--name` and a new `--out`. Then compare the two files:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

You can compare saved results, so you do not have to run the old agent again. The two runs must have the same tasks, the same `--runs` and the same version of the tasks. If they do not, `report` stops with an error. There are more conditions for [a fair comparison](results.md#a-fair-comparison). [Reading Results](results.md) explains the numbers and how to tell if a difference is real.

## Examples

| Example | What it shows |
| --- | --- |
| [Worked example](examples.md) | Two scripted agents, a failed trial and a comparison. It is free to run |
| [`desk_helper`](../examples/desk_helper) | A small product with an agent. Its [notebook](../examples/desk_helper/walkthrough.ipynb) has results from a real model, and you can read it on GitHub without an installation |
| [`claude_models`](../examples/claude_models) | The results of Claude Haiku, Sonnet and Opus in Claude Code, and why trials failed |
| [`langchain_agent.py`](../examples/langchain_agent.py) | A script for an agent in LangChain |
| [`claude_code.py`](../examples/claude_code.py) | A script for Claude Code |
