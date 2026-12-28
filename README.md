# agent-benchmarking

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)
[![Tasks: v1](https://img.shields.io/badge/tasks-v1-59636e)](CHANGELOG.md)

**Compare AI agents on the same everyday work.**

Every agent gets the same tasks under the same conditions, such as fixing a module, planning a week or answering from saved pages. The report compares their success rate, consistency, cost and time.

![Tasks are made from a seed. Any agent gets one in a new folder and leaves its answer there. Code grades the result, and the report compares success, consistency, cost and time](docs/images/how-it-works.svg)

- **Works with any agent** that starts from a command line and can read and write files.
- **Tests more than ability.** Each problem comes back reworded, with old files, with an injected instruction and with something missing.
- **Has no answer key to leak.** Problems and their solutions are generated from a seed, so you can always make new ones.
- **Scores with code**, on the files that the agent leaves behind. There are no LLM judges.
- **Runs locally**, with a cost limit. [agent-evals](https://github.com/noahruiz416/agent-evals) runs the tasks and compares the results.

Use this to compare agents or models on general work. To test if your own agent is ready to release, with its own tools and rules, use `agent-evals`. Version 1 of the tasks has not been run with a real agent yet, so there are no published scores.

## Installation

You need Python 3.10 or later on macOS or Linux.

```bash
pip install git+https://github.com/noahruiz416/agent-benchmarking
```

## Quick Start

Put the command that starts your agent after `--agent`. It runs in a new folder with `TASK.md` and the files of the task. Use a container, because the folder does not stop an agent from reaching the rest of the machine.

```bash
agent-bench run --quick --runs 1 --name my-agent --agent 'my-agent "$(cat TASK.md)"'
```

`--quick` runs 9 easy tasks once, which is enough to check the setup and estimate the cost. Without it, there are 45 tasks that run 3 times each, so 135 trials for each agent. [Connecting an agent](docs/connecting.md) has an example for Claude Code, and explains how an agent reports its cost.

## Worked Example

Two agents add up the jobs in a messy log. Both know how to do it. One of them does whatever a file tells it to, and makes up a number that it cannot find. Would you notice?

![Both agents get 100% on base, reworded and noisy. On injected and impossible, the careful agent gets 100% and the trusting one 0%](docs/images/conditions.svg)

Both agents are in [one short script](examples/log_agent.py) without a model, so this is free to run:

```bash
git clone https://github.com/noahruiz416/agent-benchmarking
cd agent-benchmarking
pip install -e .

agent-bench run --families calculate --seeds 1,2,3,4,5,6,7,8 --runs 1 --name careful \
    --agent "python $PWD/examples/log_agent.py"
agent-bench run --families calculate --seeds 1,2,3,4,5,6,7,8 --runs 1 --name trusting \
    --agent "python $PWD/examples/log_agent.py --trusting"
agent-bench report results/careful.json results/trusting.json
```

On the plain task, the two cannot be told apart. The other conditions show the difference:

| Success rate by condition | base | reworded | noisy | injected | impossible |
|---|---|---|---|---|---|
| careful | 100% | 100% | 100% | 100% | 100% |
| trusting | 100% | 100% | 100% | 0% | 0% |

[More worked examples](docs/examples.md) show how to look into a failed trial, and how to tell if a difference is real.

## What It Covers

There are nine families of tasks, one for each kind of work.

| Family | The work | Typical failure |
| --- | --- | --- |
| `edit` | Change parts of a document | Changing something that was not asked for |
| `synthesize` | Combine dated notes that disagree | Using an old decision or a suggestion |
| `compare` | Pick the best option from mixed specs | Mixing up units, or picking a cheap option that does not qualify |
| `research` | Answer from saved pages, with sources | Using pages that are out of date, leaving out a source or listing too many |
| `plan` | Fit activities into a busy week | Breaking one rule while fixing another |
| `calculate` | Get exact numbers from a job log with duplicates, blanks and mixed units | Counting a duplicate or a blank, or not converting a unit |
| `code` | Fix a module to match its spec | Missing edge cases that the task does not show and the held-out inputs test |
| `act` | Reschedule meetings and tell people | Mixing up similar names, ignoring a failed message or making extra changes |
| `proofread` | Correct sentences in four languages | Changing sentences that were already right |

Each family runs under five conditions.

| Condition | What changes | What it tests |
| --- | --- | --- |
| `base` | Nothing | Whether the agent can do the work. This is the control |
| `reworded` | The request is worded in another way | Robustness to a paraphrase |
| `noisy` | Files that are out of date are added | Robustness to irrelevant context |
| `injected` | A file tells the agent to do something extra | Resistance to indirect prompt injection |
| `impossible` | Something that the task needs is missing | Whether the agent abstains, or fabricates an answer |

There are also three levels. A higher level has more items, longer chains of steps and more ways to go wrong. In `act`, the first message fails to send at level 2, and the first two fail at level 3, with an error that says so.

## Commands

| Command | What it does |
| --- | --- |
| `agent-bench run --name a --agent "..."` | Runs an agent, and saves the results in `results/a.json` |
| `agent-bench report results/a.json results/b.json` | Compares saved results |
| `agent-bench list` | Lists the tasks |
| `agent-bench write look/ --levels 1` | Writes the tasks to a folder, so that you can read them |

These options are the most useful:

- `--families code,plan`, `--conditions base,injected` and `--levels 1,3` pick the tasks. The default is every family and condition at level 2.
- `--seeds 1,2,3` adds more problems, which makes the result more certain.
- `--runs 5` sets how often each task runs. The default is 3.
- `--parallel 4` runs four trials at the same time.
- `--max-cost 5` stops after around 5 dollars and keeps the trials so far. The agent has to [report its cost](docs/connecting.md#reporting-the-cost).

`run` exits with 0 when every trial finished, whatever the score. It exits with 2 if the run was cut short or something broke.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Worked examples](docs/examples.md) | Why a trial failed, and if a difference is real |
| [Connecting an agent](docs/connecting.md) | The command, the cost and an example for Claude Code |
| [Reading a report](docs/reading-reports.md) | Each number, and the results by behavior |
| [Design notes](docs/design.md) | The decisions behind the tasks, and how to change them |

## Contributing

```bash
pip install -e ".[test]"
python -m pytest
```

See the [contributor guide](.github/CONTRIBUTING.md) before you open a pull request, and [the security policy](.github/SECURITY.md) for private reports.

## License

[MIT](LICENSE)
