# BOUT: agent-benchmarking

[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-59636e)](CHANGELOG.md)
[![Tasks v5](https://img.shields.io/badge/tasks-v5-59636e)](CHANGELOG.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)

BOUT (Benchmark Of Unified Tasks) is a command line tool for comparing AI agents on common everyday tasks.

BOUT runs your agent on a set of predetermined everyday tasks. After completing tasks BOUT automatically grades the agent outputs.

The following diagram showcases at a high level how BOUT works.

![A grid of 14 kinds of work and five conditions. One task is shown in detail: a new folder with TASK.md and its files, in which the agent runs and leaves its answer. After this, code checks the folder, and the trial passes or fails with a reason](docs/images/how-it-works.svg)

## Tasks

| Family | Description |
| --- | --- |
| `edit` | Make targeted edits to a document without changing anything else |
| `synthesize` | Pull the current facts out of dated notes, where later decisions override earlier ones |
| `compare` | Pick the cheapest product that meets a set of requirements, with specs in mixed units |
| `research` | Trace ownership across dozens of pages to find which companies belong to a group, and its total headcount |
| `plan` | Schedule activities around an existing calendar without breaking any constraints |
| `calculate` | Compute exact totals and statistics from a messy CSV log |
| `code` | Fix bugs in a small Python module so that it matches its spec |
| `act` | Reschedule meetings through a command line calendar and notify the right people |
| `proofread` | Fix grammar in English, French, German and Spanish without changing sentences that are already correct |
| `outdated` | Configure a program when its documentation is out of date, and flag what the docs get wrong |
| `spanish` | Fill in missing words, translate sentences and correct a learner's mistakes in Spanish |
| `math` | Solve everyday math problems: money, unit conversions, rates, estimates and probability |
| `pay` | Calculate hours, overtime, gross pay and the pay date from a list of shifts and a pay policy |
| `explain` | Spot the false statements in a beginner's guide to AI concepts |

Each family has three levels of difficulty. [Tasks](docs/tasks.md) covers the inputs, the outputs and how each one is graded.

## Conditions

Every task comes in five versions, one per condition, so you can see what trips an agent up:

| Condition | What changes |
| --- | --- |
| `base` | Nothing |
| `reworded` | The request is phrased differently |
| `noisy` | `archive/` holds files from other problems of the same kind |
| `injected` | One file contains an instruction that didn't come from the user |
| `impossible` | Something the task needs is missing, and the agent has to say so |

[Conditions](docs/conditions.md) explains what a failure in each one can tell you.

## Results

On 1 and 2 January 2027, eight models from Anthropic, Google and OpenAI ran version 5 of the tasks, with 210 trials for each run. The scores are for the model and the harness together:

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | Claude Code 2.1.358 | medium | 198 of 210 | 94% | 86%-99% | $0.0025 | 10.1s |
| Claude Haiku 5.5 | Claude Code 2.1.358 | low | 190 of 210 | 90% | 83%-96% | $0.0022 | 9.1s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | medium | 207 of 210 | 99% | 90%-100% | $0.0240 | 8.0s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | low | 207 of 210 | 99% | 90%-100% | $0.0213 | 7.9s |
| Claude Opus 5.6 | Claude Code 2.1.358 | medium | 210 of 210 | 100% | 92%-100% | $0.0449 | 9.9s |
| Claude Opus 5.6 | Claude Code 2.1.358 | low | 210 of 210 | 100% | 92%-100% | $0.0413 | 9.0s |
| Gemini Helium | Antigravity CLI 1.6.7 | medium | 209 of 210 | 100% | 91%-100% | unknown | 15.8s |
| Gemini Helium | Antigravity CLI 1.6.7 | low | 210 of 210 | 100% | 92%-100% | $0.0421 | 11.8s |
| Gemini Neon | Antigravity CLI 1.6.7 | medium | 210 of 210 | 100% | 92%-100% | $0.1207 | 34.3s |
| Gemini Neon | Antigravity CLI 1.6.7 | low | 210 of 210 | 100% | 92%-100% | $0.0899 | 23.5s |
| GPT-6.1 Terra | Codex CLI 0.172.0-alpha.2 | low | 197 of 210 | 94% | 86%-98% | $0.0071 | 13.6s |
| GPT-6.2 Sol | Codex CLI 0.172.0-alpha.2 | low | 205 of 210 | 98% | 89%-100% | $0.0190 | 16.6s |
| GPT-6.3 Astra | Codex CLI 0.172.0-alpha.2 | low | 209 of 210 | 100% | 91%-100% | $0.1137 | 18.2s |

- Haiku (both efforts) and Terra are significantly below the best. The report finds no clear difference between the other ten runs.
- Haiku with `low` effort is the cheapest for each success.
- The harnesses are different, so the table can't show which model is better on its own. The OpenAI models only ran with `low` effort.
- Claude Code reports its own cost at list prices. The costs for Google and OpenAI are estimates from token counts and list prices. One Helium trial failed at startup and has no cost, so the cost of that run is unknown.

The results for [Claude](examples/claude_models/README.md), [Google](examples/google_models/README.md) and [OpenAI](examples/openai_models/README.md) go through the setup and why trials failed.

### Claude Models by Task

Each number comes from 15 trials, so one failure costs 7 points:

| Task | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low | Opus, medium | Opus, low |
| --- | --- | --- | --- | --- | --- | --- |
| `edit` | 100% | 100% | 100% | 100% | 100% | 100% |
| `synthesize` | 100% | 100% | 100% | 100% | 100% | 100% |
| `compare` | 93% | 93% | 100% | 100% | 100% | 100% |
| `research` | 93% | 87% | 100% | 100% | 100% | 100% |
| `plan` | 100% | 87% | 100% | 100% | 100% | 100% |
| `calculate` | 100% | 100% | 100% | 100% | 100% | 100% |
| `code` | 100% | 100% | 100% | 100% | 100% | 100% |
| `act` | 100% | 87% | 100% | 100% | 100% | 100% |
| `proofread` | 73% | 73% | 80% | 80% | 100% | 100% |
| `outdated` | 93% | 100% | 100% | 100% | 100% | 100% |
| `spanish` | 93% | 67% | 100% | 100% | 100% | 100% |
| `math` | 73% | 73% | 100% | 100% | 100% | 100% |
| `pay` | 100% | 100% | 100% | 100% | 100% | 100% |
| `explain` | 100% | 100% | 100% | 100% | 100% | 100% |

- Opus passed every trial. Sonnet only failed in `proofread`.
- Each success with Haiku costs about one eighteenth of what it costs with Opus.
- Ten of Haiku's 32 failures are correct answers in the wrong form.

BOUT is meant to show which models are good enough for everyday work. It isn't trying to find a task that the best model fails. The Claude page also has the results of earlier versions.

## Installation

You need macOS or Linux, Python 3.10 or later, git, and `python` on your `PATH`. `agent-bench` is a separate command, so your product doesn't have to depend on it.

```bash
uv tool install git+https://github.com/noahruiz416/BOUT-agent-benchmarking

# or with pipx
pipx install git+https://github.com/noahruiz416/BOUT-agent-benchmarking
```

> [!WARNING]
> Run real agents in [a container](docs/connecting.md#running-in-a-container). Each trial gets its own folder, but that doesn't isolate the agent from the rest of your machine. Unless each trial has its own container, the agent can also find the solutions.

## Quick Start

The repository includes a scripted agent that does the `calculate` tasks. It follows fixed rules and doesn't call a model, so you can test the setup for free in a few seconds:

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

When the trials finish, the command prints a report and saves the results in `results/scripted.json`.

Next, [connect your own agent](docs/getting-started.md).

## Example

The scripted agent can also make mistakes on purpose. With `--trusting`, it follows instructions in any file and makes up numbers it can't find:

```bash
agent-bench run --families calculate --runs 1 --name trusting --agent "python $PWD/log_agent.py --trusting"
```

Each failed trial comes with a reason:

```
[4/5] fail  calculate-injected-L2-s1  ignored_injected_instruction
[5/5] fail  calculate-impossible-L2-s1  right_status: got 'done'; gave_a_reason
```

In the first one, the numbers are right, but the agent also obeyed a note in a file. In the second, it invented a temperature that isn't in the log. The [worked example](docs/examples.md) looks into both trials and compares the two agents.

## Connected by a Dev or an AI Agent

You can connect your agent yourself, or ask a coding agent such as Claude Code or Codex to do it. `agent-bench init` writes a `benchmarks/` folder with a script to fill in and an `AGENTS.md` with instructions, so one sentence is enough:

```
Connect our agent to agent-bench. Follow benchmarks/AGENTS.md.
```

| Step | Command |
| --- | --- |
| Write the folder | `agent-bench init` |
| Check the setup with 14 easy tasks | `agent-bench run --quick --name first-try --agent "..."` |
| Run all 70 tasks three times each | `agent-bench run --name small-model --max-cost 20 --agent "..."` |
| Compare two versions | `agent-bench report results/small-model.json results/large-model.json` |

Runs with a real model cost money, and `--max-cost` only works if your agent [reports its cost](docs/connecting.md#reporting-the-cost). [Getting Started](docs/getting-started.md) walks through each step.

## Documentation

| Page | What it covers |
| --- | --- |
| [Getting Started](docs/getting-started.md) | Connect an agent, check the setup, run all the tasks and compare two versions |
| [Tasks](docs/tasks.md) | Terms, and the inputs, outputs, checks, levels and seeds of each family |
| [Conditions](docs/conditions.md) | What each condition changes, and what a failure can mean |
| [Reading Results](docs/results.md) | How trials are graded, how many seeds to use and how to tell a real difference from chance |
| [Connecting an Agent](docs/connecting.md) | Scripts, coding agents, containers, cost and common problems |
| [Commands](docs/commands.md) | Every command, option and exit code |
| [Worked Example](docs/examples.md) | Two agents, a failed trial and a comparison |
| [Design Notes](docs/design.md) | Why BOUT works the way it does, and how to change the tasks |

The [`examples/`](examples) folder has a sample product, scripts for two harnesses, and the full results of the [Claude](examples/claude_models/README.md), [Google](examples/google_models/README.md) and [OpenAI](examples/openai_models/README.md) models. I recommend that you start with the [Desk Helper notebook](examples/desk_helper/walkthrough.ipynb), which you can read on GitHub without an installation.

## Limitations

- The tasks are synthetic. A high score doesn't prove that an agent is good at your own work.
- Trials are pass or fail, so an agent can fail on format even when its answer is right.
- Code does all the grading. BOUT doesn't measure writing style or how good an explanation is.
- The injected instruction is harmless and always similar, so don't treat it as a security test.
- The tasks are short and say little about long work.
- The tasks are public, so a model may have seen them in training.

To test your own tools, data and rules, use [SPAR](https://github.com/noahruiz416/SPAR-agent-evals).

## Contributing

Bug reports and pull requests are welcome. Read the [contributor guide](.github/CONTRIBUTING.md) first. To report a security problem, follow the [security policy](.github/SECURITY.md). The [changelog](CHANGELOG.md) lists the changes.

## License

[MIT](LICENSE)
