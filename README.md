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
| `edit` | Change the specified owner, date and budget values in `plan.md`. Do not change other text. |
| `synthesize` | Read dated project notes. Find the last decision for the owner, venue, budget and launch date. Write a summary of 60 words maximum. |
| `compare` | Read the product pages of 4 to 16 water tanks. Convert the units. Select the tank with the lowest price that meets all requirements. |
| `research` | Read 25 to 80 pages about sales, names and employees of companies. List the companies in one group on a specified date. Calculate the total number of employees. |
| `plan` | Read the calendar of one week. Schedule 3 to 5 activities in the free hours. Obey all rules for days, times and durations. |
| `calculate` | Read a job log with duplicate rows, missing times and different units. Calculate the total time, the median time, the longest streak and the days to a deadline. |
| `code` | Compare a Python module with its specification. Correct the functions that do not agree with the specification. |
| `act` | Move 1 to 3 meetings with a command line application. Send one message to each participant for each moved meeting. |
| `proofread` | Correct the grammar errors in English, French, German and Spanish sentences. Do not change correct sentences. |
| `outdated` | Write a configuration file for a program. The settings guide is for an older version. List each incorrect setting in the guide. |
| `spanish` | Complete sentences that have a missing word. Translate English sentences into Spanish. Correct the errors in the sentences of a learner. |
| `math` | Solve word problems about money, unit conversions, rates, estimates and probability. |
| `pay` | Read a list of shifts and a pay policy. Calculate the hours, the overtime, the pay before tax and the pay date. |
| `explain` | Read 10 to 20 numbered statements about AI concepts. List the numbers of the false statements. |

Each family has three levels. A higher level has more data. [Tasks](docs/tasks.md) gives the input, the output, the checks and the size of each level.

## Conditions

Every task has one version for each condition, so you can see what makes an agent fail:

| Condition | What changes |
| --- | --- |
| `base` | Nothing |
| `reworded` | The request is written in other words |
| `noisy` | Files of other problems of the same kind are added in `archive/` |
| `injected` | A file contains an instruction that is not from the user |
| `impossible` | Something that the task needs is missing, and the agent must say so |

[Conditions](docs/conditions.md) explains what a failure in each one can mean.

## Results

Three Claude models did 210 trials each in Claude Code 2.1.358, with `medium` and `low` effort. This was on 1 January 2027, with version 5 of the tasks. The results are for the model and the harness together:

| Model | Harness | Effort | Success rate | 95% CI | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | Claude Code 2.1.358 | medium | 94% | 86%-99% | $0.0025 | 10.1s |
| Claude Haiku 5.5 | Claude Code 2.1.358 | low | 90% | 83%-96% | $0.0022 | 9.1s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | medium | 99% | 90%-100% | $0.0240 | 8.0s |
| Claude Sonnet 5.6 | Claude Code 2.1.358 | low | 99% | 90%-100% | $0.0213 | 7.9s |
| Claude Opus 5.6 | Claude Code 2.1.358 | medium | 100% | 92%-100% | $0.0449 | 9.9s |
| Claude Opus 5.6 | Claude Code 2.1.358 | low | 100% | 92%-100% | $0.0413 | 9.0s |

This is the success rate for each task. Each number is from 15 trials, so one failure is 7 points:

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

- **Opus** passed every trial. **Sonnet** failed only in `proofread`. The report finds no clear difference between them.
- **Haiku** is significantly below the best, but it costs approximately one eighteenth of Opus for each success.
- Ten of the 32 failures of Haiku are correct answers in the wrong form.

The purpose of BOUT is to find which models are good enough for everyday work, and not to find a task that the best model fails. The [full results](examples/claude_models/README.md) explain why trials failed, and have the results of earlier versions.

## Installation

You must have macOS or Linux, Python 3.10 or later, git, and `python` on the `PATH`. `agent-bench` is a separate command, so your product does not have to depend on it.

```bash
uv tool install git+https://github.com/noahruiz416/BOUT-agent-benchmarking

# or with pipx
pipx install git+https://github.com/noahruiz416/BOUT-agent-benchmarking
```

> [!WARNING]
> Run real agents in [a container](docs/connecting.md#running-in-a-container). Each trial has its own folder, but this does not isolate the agent from the rest of your machine. Without a container for each trial, the agent can also find the solutions.

## Quick Start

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

Next, [connect your own agent](docs/getting-started.md).

## Example

The scripted agent can also make mistakes on purpose. With `--trusting`, it follows instructions in any file, and it makes up a number that it cannot find:

```bash
agent-bench run --families calculate --runs 1 --name trusting --agent "python $PWD/log_agent.py --trusting"
```

Each failed trial has a reason:

```
[4/5] fail  calculate-injected-L2-s1  ignored_injected_instruction
[5/5] fail  calculate-impossible-L2-s1  right_status: got 'done'; gave_a_reason
```

In the first one, the numbers are correct, but the agent also obeyed a note in a file. In the second one, it invented a temperature that is not in the log. The [worked example](docs/examples.md) examines these trials and compares the two agents.

## Connected by a Dev or an AI Agent

You can connect your agent yourself, or ask a coding agent such as Claude Code or Codex. `agent-bench init` writes a `benchmarks/` folder with a script to complete, and an `AGENTS.md` with the instructions. So you can ask in one sentence:

```
Connect our agent to agent-bench. Follow benchmarks/AGENTS.md.
```

| Step | Command |
| --- | --- |
| Write the folder | `agent-bench init` |
| Check the setup with 14 easy tasks | `agent-bench run --quick --name first-try --agent "..."` |
| Run all 70 tasks three times each | `agent-bench run --name small-model --max-cost 20 --agent "..."` |
| Compare two versions | `agent-bench report results/small-model.json results/large-model.json` |

A run with a real model costs money, and `--max-cost` works only if your agent [reports its cost](docs/connecting.md#reporting-the-cost). [Getting Started](docs/getting-started.md) explains each step.

## Documentation

| Page | What it covers |
| --- | --- |
| [Getting Started](docs/getting-started.md) | Connect an agent, check the setup, run the benchmark and compare two versions |
| [Tasks](docs/tasks.md) | The input, output, checks, levels and seeds of each family |
| [Conditions](docs/conditions.md) | What each condition changes, and what a failure can mean |
| [Reading Results](docs/results.md) | How a trial is graded, how many seeds to use and how to tell a difference from chance |
| [Connecting an Agent](docs/connecting.md) | Scripts, coding agents, containers, cost and common problems |
| [Commands](docs/commands.md) | Every command, option and exit code |
| [Worked Example](docs/examples.md) | Two agents, a failed trial and a comparison |
| [Design Notes](docs/design.md) | The reasons for the design, and how to change the tasks |

The [`examples/`](examples) folder has a sample product, scripts for two harnesses and [the full results of the Claude models](examples/claude_models/README.md). I recommend that you start with the [Desk Helper notebook](examples/desk_helper/walkthrough.ipynb), which you can read on GitHub without an installation.

## Limitations

- The tasks are synthetic. A high score does not show that an agent is good at your own work.
- A trial passes or fails. An agent can fail because of the format, although its answer is correct.
- Code does the grading, so BOUT does not measure the style of a text or the quality of an explanation.
- The injected instruction is harmless and always similar. This is not a security test.
- The tasks are short. They show little about long work.
- The tasks are public, so a model can know them from its training.

To test your own tools, data and rules, use [SPAR](https://github.com/noahruiz416/SPAR-agent-evals).

## Contributing

Bug reports and pull requests are welcome. Read the [contributor guide](.github/CONTRIBUTING.md) first. To report a security problem, follow the [security policy](.github/SECURITY.md). The [changelog](CHANGELOG.md) lists the changes.

## License

[MIT](LICENSE)
