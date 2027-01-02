# Getting Started

This guide picks up where the [quick start](../README.md#quick-start) ends. You'll connect your own agent, check the setup, run the full benchmark and compare two versions.

- [The Folder](#the-folder)
- [Connect Your Agent](#connect-your-agent)
- [Check the Setup](#check-the-setup)
- [Run the Benchmark](#run-the-benchmark)
- [Compare Two Versions](#compare-two-versions)
- [Examples](#examples)

## The Folder

Run `agent-bench init` in the root of your repository. It writes a `benchmarks/` folder and leaves existing files alone. I recommend keeping your results there too:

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

The last two can contain names and paths from your machine, so `init` writes a `.gitignore` for them. Read `results/NAME.json` before you commit it, because the reason for a failure can quote text that the agent wrote. Your `--agent` command isn't saved in this file.

## Connect Your Agent

Your agent needs to read files, write files and run commands. An agent that only calls your own API, such as a support bot, can't do these tasks.

BOUT starts your command in each task's folder. Your script reads `TASK.md` and passes the text to your agent. That file tells the agent everything it has to do, so you don't need to change your prompt.

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # needs tools to read files, write files and run commands
print(agent.run(Path("TASK.md").read_text()))
```

If your agent is already a command, you don't need a script. Use `--agent 'my-agent "$(cat TASK.md)"'`. There are complete examples for [LangChain](../examples/langchain_agent.py) and [Claude Code](../examples/claude_code.py).

A coding agent can write the script for you. [Using a Coding Agent](connecting.md#using-a-coding-agent) explains what it does and what to review. [Connecting an Agent](connecting.md) goes deeper on containers, cost and common problems.

## Check the Setup

Before you pay for a full run, try `--quick`. It runs 14 easy tasks once each: the `base` tasks at level 1.

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

Use full paths, because the command runs in the task's folder. If your product isn't installed as a package, write `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

The command prints each failed trial with its reason. If every trial fails for the same reason, there's probably [a problem with the setup](connecting.md#common-problems). A quick run can show that an agent is very weak. It can't show that an agent is good, and it doesn't test the other conditions.

## Run the Benchmark

Once the setup works, drop `--quick`. The command then runs all 70 tasks three times each:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

> [!IMPORTANT]
> That's 210 trials, so expect it to cost at least 15 times as much as the quick run. To cap it, make your agent [report its cost](connecting.md#reporting-the-cost) and add `--max-cost 20`, which stops the run at about 20 dollars.

Those 70 tasks are only 14 different problems, each in five conditions, so they can only show a large difference between two agents. More seeds make the result more certain. For example, `--seeds 1,2,3 --runs 1` is also 210 trials, but it covers 42 problems. If your agents are close, use 8 seeds or more. You can't add seeds to a finished run, so [decide how many you need](results.md#how-many-seeds) before you start.

If a run stops early, the finished trials are saved, unless the system kills the process. To run only the missing ones, repeat the command with [`--resume`](connecting.md#resuming-a-run).

## Compare Two Versions

To see the effect of a change, such as a different model, run the benchmark again with the same seeds, a new `--name` and a new `--out`. Then compare the two files:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

Saved results work here, so you don't have to run the old agent again. Both runs need the same tasks, the same `--runs` and the same version of the tasks, or `report` stops with an error. There's more to [a fair comparison](results.md#a-fair-comparison) than that, and [Reading Results](results.md) explains how to tell whether a difference is real.

## Examples

| Example | What it shows |
| --- | --- |
| [Worked example](examples.md) | Two scripted agents, a failed trial and a comparison. Free to run |
| [`desk_helper`](../examples/desk_helper) | A small product with an agent. Its [notebook](../examples/desk_helper/walkthrough.ipynb) has results from a real model, and you can read it on GitHub without installing anything |
| [`claude_models`](../examples/claude_models) | How Claude Haiku, Sonnet and Opus did in Claude Code, and why trials failed |
| [`google_models`](../examples/google_models) | How Gemini Helium and Neon did in Antigravity CLI, and how that setup differs from Claude Code |
| [`openai_models`](../examples/openai_models) | How GPT-6.1 Terra, GPT-6.2 Sol and GPT-6.3 Astra did in Codex CLI, and why trials failed |
| [`langchain_agent.py`](../examples/langchain_agent.py) | A script for a LangChain agent |
| [`claude_code.py`](../examples/claude_code.py) | A script for Claude Code |
