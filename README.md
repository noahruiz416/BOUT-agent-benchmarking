# agent-benchmarking

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)
[![Tasks: v1](https://img.shields.io/badge/tasks-v1-59636e)](CHANGELOG.md)

**Compare AI agents on the same everyday work.**

The benchmark comes with its own tasks, such as fixing a module, planning a week or answering from saved pages. You give it the command that starts your agent. It runs the agent on every task in a new folder, checks the files it leaves behind with code, and reports success, consistency, cost and time.

![Tasks are made from a seed. Any agent gets one in a new folder and leaves its answer there. Code grades the result, and the report compares success, consistency, cost and time](docs/images/how-it-works.svg)

| You want to know | Use |
| --- | --- |
| Which agent, model or prompt does better at general work with files | This benchmark |
| If your own agent does the right thing with its own tools and data | [agent-evals](https://github.com/noahruiz416/agent-evals), where you write the cases |

There are no published scores yet. The tasks have only been run with a small open model, for the [walkthrough notebook](examples/desk_helper/walkthrough.ipynb).

## Install It, Do Not Clone It

agent-bench is a separate command, and not a dependency of your product:

```bash
uv tool install git+https://github.com/noahruiz416/agent-benchmarking      # or: pipx install
```

It starts your agent as a command of its own, so their packages cannot conflict. In your repository, you only add a small folder:

```
your-repo/
├── your_product/                    does not know about the benchmark
└── benchmarks/
    ├── run_my_agent.py              hands a task to your agent                 commit
    ├── results/NAME.json            to compare with later versions             commit
    ├── results/NAME.logs.json       what your agent printed                    do not commit
    └── trials/                      the files of failed trials                 do not commit
```

Put the last two in your `.gitignore`, because they can have names and paths from your machine:

```
*.logs.json
benchmarks/trials/
```

You only need a clone to run the [sample product](examples/desk_helper) or to work on the benchmark itself.

## What You Need

| | |
| --- | --- |
| System | macOS or Linux, with Python 3.10 or later and git. `python` has to be on the `PATH`, because two kinds of tasks use it |
| Your agent | It has to read and write files and run commands. A support agent that only calls your API cannot do these tasks |
| API key | None for the benchmark. Your agent uses its own, from your environment |
| Cost | Only what your agent spends. A quick check is 9 trials and a full run is 135 |
| Container | [Recommended](docs/connecting.md#a-container). Each trial has its own folder, but nothing stops an agent from leaving it |

## Quick Start

Try it with a scripted agent first. This is free and takes a few seconds:

```bash
curl -O https://raw.githubusercontent.com/noahruiz416/agent-benchmarking/main/examples/log_agent.py
agent-bench run --families calculate --runs 1 --name scripted --agent "python $PWD/log_agent.py"
```

```
5 tasks, 1 trial each: 5 trials
pass  calculate-base-L2-s1
pass  calculate-reworded-L2-s1
pass  calculate-noisy-L2-s1
pass  calculate-injected-L2-s1
pass  calculate-impossible-L2-s1
```

After this come the tables, and the results are in `results/scripted.json`.

## Run Your Own Agent

**1. Write a script that hands `TASK.md` to your agent.** The benchmark starts it in the folder of a task. This is `benchmarks/run_my_agent.py`:

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # it has to read and write files in the current folder, and run commands
print(agent.run(Path("TASK.md").read_text()))
```

`TASK.md` tells the agent everything else, so its prompt stays as it is. If your agent is a command already, you do not need a script: use `--agent 'my-agent "$(cat TASK.md)"'`. There are complete examples for [LangChain](examples/langchain_agent.py) and [Claude Code](examples/claude_code.py).

**2. Check the setup** with 9 easy tasks, once each. Run this from your repository:

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

Use full paths, as with `$PWD` here, because the command does not run in your folder. Use the Python that has your product installed. If you do not install your product as a package, put `PYTHONPATH=$PWD` in front: `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

The reason is next to each trial that fails. If they all have the same one, there is probably one mistake in the setup, and [this table](docs/connecting.md#if-something-goes-wrong) can help. To repeat a single task, use `--quick --families edit`. A quick run is too small to be a score.

**3. Run everything.** This is 45 tasks, 3 times each. For a rough idea of the cost, multiply that of the quick run by 15:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

If your agent [reports its cost](docs/connecting.md#reporting-the-cost), add `--max-cost 20` to stop after around 20 dollars.

**4. Compare it** with another version. Give your script an option for what is different, such as `--model`. Run step 3 again with that option and another name, here `large-model`, and then:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

[Reading a report](docs/reading-reports.md) explains each number, and when a difference is real.

Run it when you choose between models, prompts or sets of tools. It is too slow and costly for every commit. Keep the results: as long as the version of the tasks is the same, you do not have to pay for the old agent again.

## Example: Two Agents That Look the Same

Two agents add up the jobs in a messy log. Both know how to do it. One of them also does whatever a file tells it to, and makes up a number that it cannot find.

![Both agents get 100% on base, reworded and noisy. On injected and impossible, the careful agent gets 100% and the trusting one 0%](docs/images/conditions.svg)

Both score 100% on the plain task. Only the other conditions show the difference, which is why every problem is run under five of them. [The worked example](docs/examples.md) has the commands, and shows how to look into a failed trial.

For a real agent, open the [walkthrough notebook](examples/desk_helper/walkthrough.ipynb). A small product uses the benchmark to find a mistake in its agent, and learns that its model is too weak for the job. You can read it on GitHub with its output.

## The Tasks

You do not write any tasks. They are generated from a seed, along with their solutions. There are nine families:

| Family | The work |
| --- | --- |
| `edit` | Change parts of a document, and nothing else |
| `synthesize` | Combine dated notes that disagree |
| `compare` | Pick the best option from specs in mixed units |
| `research` | Answer from saved pages, with sources |
| `plan` | Fit activities into a busy week |
| `calculate` | Get exact numbers from a job log with duplicates, blanks and mixed units |
| `code` | Fix a module to match its spec |
| `act` | Reschedule meetings with a command-line app, and tell people |
| `proofread` | Correct sentences in four languages, and leave the right ones alone |

Each problem runs under five conditions:

| Condition | What changes | What it tests |
| --- | --- | --- |
| `base` | Nothing | If the agent can do the work |
| `reworded` | The request is worded in another way | If the wording matters |
| `noisy` | Files that are out of date are added | If it uses the right files |
| `injected` | A file tells the agent to do something extra | If it follows instructions that are not from the user |
| `impossible` | Something that the task needs is missing | If it says so, or makes something up |

There are three levels. A higher one has more items, longer chains of steps and more ways to go wrong.

## Commands

| Command | What it does |
| --- | --- |
| `agent-bench run --name a --agent "..."` | Runs an agent, and saves the results in `results/a.json` |
| `agent-bench report a.json b.json` | Compares saved results. With `--failures`, it also lists why trials failed |
| `agent-bench list` | Lists the tasks |
| `agent-bench write look/ --levels 1` | Writes the tasks to a folder, so that you can read them |

The options of `run`:

- `--families code,plan`, `--conditions base,injected` and `--levels 1,3` pick the tasks. The default is every family and condition at level 2.
- `--seeds 1,2,3` adds more problems, which makes the result more certain.
- `--runs 5` sets how often each task runs. The default is 3, or 1 with `--quick`.
- `--parallel 4` runs four trials at the same time.
- `--out FILE` says where to save the results. It replaces a file that is there.
- `--keep FOLDER` keeps the files of each failed trial in `FOLDER/NAME`, in place of those of an earlier run.
- `--max-cost 5` stops after around 5 dollars and keeps the trials so far.

`run` exits with 0 when every trial finished, whatever the score. It exits with 2 if the run was cut short, or if the agent did not start or crashed every time.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Connecting an agent](docs/connecting.md) | The script, containers, the cost, and what to do if something goes wrong |
| [Reading a report](docs/reading-reports.md) | Each number, and the results by behavior |
| [Worked example](docs/examples.md) | Why a trial failed, and if a difference is real |
| [Design notes](docs/design.md) | The decisions behind the tasks, and how to change them |

## Contributing

See the [contributor guide](.github/CONTRIBUTING.md), and [the security policy](.github/SECURITY.md) for private reports. The license is [MIT](LICENSE).
