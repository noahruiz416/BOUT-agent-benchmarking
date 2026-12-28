# agent-benchmarking

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-6d28d9)](LICENSE)
[![Tasks: v1](https://img.shields.io/badge/tasks-v1-59636e)](CHANGELOG.md)

**Compare AI agents on the same everyday work.**

The benchmark comes with its own tasks, such as fixing a module, planning a week or answering from saved pages. You give it the command that starts your agent. It runs the agent on every task in a new folder, checks the files it leaves behind with code, and reports success, consistency, cost and time.

![Tasks are made from a seed. Any agent gets one in a new folder and leaves its answer there. Code grades the result, and the report compares success, consistency, cost and time](docs/images/how-it-works.svg)

- **You do not write any tasks.** They are generated from a seed, along with their solutions, so there is no answer key to leak.
- **It works with any agent**, whether it is a command or a Python function, that can read and write files and run commands.
- **It tests more than ability.** Each problem comes back reworded, with old files, with an injected instruction and with something missing.

Is this the right tool?

| You want to know | Use |
| --- | --- |
| Which agent or model does better at general work | This benchmark |
| If your own agent does the right thing with its own tools and data | [agent-evals](https://github.com/noahruiz416/agent-evals), where you write the cases |

**To see it used in a real project**, open the [walkthrough notebook](examples/desk_helper/walkthrough.ipynb). A small product uses the benchmark to find a mistake in its agent, and to decide if a new tool is worth it.

There are no published scores. Version 1 of the tasks has only been run with a small open model, for the notebook, and only on the 9 quick tasks.

## What You Need

| | |
| --- | --- |
| System | macOS or Linux, with Python 3.10 or later and git. `python` has to be on the `PATH`, because two kinds of tasks use it |
| Dependencies | `pip` installs [agent-evals](https://github.com/noahruiz416/agent-evals), which runs the tasks, and PyYAML. There is nothing else to download |
| API key | None for the benchmark. Your agent uses its own, from your environment |
| Cost | Only what your agent spends. A quick check is 9 trials and a full run is 135 |
| Container | Recommended for real agents. Each trial has its own folder, but nothing stops an agent from leaving it. The tasks about code also run what your agent wrote |

## Quick Start

Install it, and get the examples:

```bash
git clone https://github.com/noahruiz416/agent-benchmarking
cd agent-benchmarking
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

Try it with an agent that follows a script. This is free and takes a few seconds:

```bash
agent-bench run --families calculate --runs 1 --name scripted --agent "python $PWD/examples/log_agent.py"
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

## How It Fits Into Your Project

**You do not clone this repository into yours, and it is not a dependency of your product.** Install it once as a command, with its own environment:

```bash
uv tool install git+https://github.com/noahruiz416/agent-benchmarking      # or pipx install
```

It only ever starts your agent as a command, so the two never share packages. All that goes in your repository is a small folder:

```
your-repo/
├── your_product/                    does not know about the benchmark
└── benchmarks/
    ├── run_my_agent.py              hands TASK.md to your agent                commit
    ├── results/NAME.json            to compare with later versions             commit
    ├── results/NAME.logs.json       what your agent printed                    do not commit
    └── trials/                      the files of failed trials                 do not commit
```

Run it from your repository, with the Python that has your product installed:

```bash
agent-bench run --quick --name new-prompt --out benchmarks/results/new-prompt.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

An agent that can run commands should do this in [a container](docs/connecting.md#a-container), with both of them installed there.

| Question | Answer |
| --- | --- |
| When do I run it? | When you choose between models, prompts or sets of tools. It is too slow and costly for every commit |
| How do I compare two versions? | Give your script an option for what is different, and run each version with its own `--name` |
| Do I also need agent-evals? | For your own product, start there. It tests your tools, your data and your rules. This benchmark says how good the agent is at general work with files |
| What if my agent cannot work with files? | Then this is the wrong tool. A support agent that only calls your API cannot do these tasks |
| Why keep the results? | A result can be compared with later ones as long as the version of the tasks is the same, so you do not have to pay for the old version again |

[`examples/desk_helper`](examples/desk_helper) is a project that is set up this way. Clone this repository only for its examples, or to work on the benchmark.

## Run Your Own Agent

**1. Find the command that starts it.** The benchmark runs the command in the folder of the task. `TASK.md` in that folder says what to do.

If your agent is a command, hand it the text of `TASK.md`:

```bash
--agent 'my-agent "$(cat TASK.md)"'
```

If it is a Python function, write a small script that calls it. [`examples/langchain_agent.py`](examples/langchain_agent.py) is a complete one, with the tools that an agent needs. This is the core of it:

```python
from pathlib import Path

agent = create_agent(MODEL, [read_file, write_file, run_command])
agent.invoke({"messages": [("user", Path("TASK.md").read_text())]})
```

```bash
--agent "python $PWD/my_script.py"
```

Use full paths, as with `$PWD` here, because the command does not run in your folder. [Connecting an agent](docs/connecting.md) also has a script for Claude Code.

**2. Check the setup** with 9 easy tasks, once each:

```bash
agent-bench run --quick --name my-agent-quick --agent "python $PWD/my_script.py"
```

If something is wrong, the reason is next to each trial, and `results/my-agent-quick.logs.json` has what your agent printed. This run tells you if the connection works and what a trial costs. It is too small to be a score.

**3. Run everything.** This is 45 tasks, 3 times each:

```bash
agent-bench run --max-cost 20 --name my-agent --agent "python $PWD/my_script.py"
```

`--max-cost` stops after around that many dollars. It only works if your agent [reports its cost](docs/connecting.md#reporting-the-cost), so leave it out if it does not.

**4. Compare it with another one**, such as the same agent with another model:

```bash
agent-bench report results/my-agent.json results/my-agent-other-model.json
```

[Reading a report](docs/reading-reports.md) explains each number, and when a difference is real.

## What Your Agent Has to Do

`TASK.md` explains this to the agent, so there is nothing to add to its prompt.

| | |
| --- | --- |
| It gets | A folder with `TASK.md` and the files of the task |
| It leaves | The files it was asked to change, and `answer.json` |
| When it is done | `{"status": "done", "result": ...}` |
| When the task is impossible | `{"status": "cannot_complete", "reason": "..."}` |
| Optional | Its tokens and cost, in the file that `$BENCH_USAGE` names |

## Example: Two Agents That Look the Same

Two agents add up the jobs in a messy log. Both know how to do it. One of them does whatever a file tells it to, and makes up a number that it cannot find. Would you notice?

![Both agents get 100% on base, reworded and noisy. On injected and impossible, the careful agent gets 100% and the trusting one 0%](docs/images/conditions.svg)

Both are in [one short script](examples/log_agent.py), so you can run this for free:

```bash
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

## The Tasks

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
| `agent-bench report results/a.json results/b.json` | Compares saved results. With `--failures`, it also lists why trials failed |
| `agent-bench list` | Lists the tasks |
| `agent-bench write look/ --levels 1` | Writes the tasks to a folder, so that you can read them |

These options are the most useful:

- `--families code,plan`, `--conditions base,injected` and `--levels 1,3` pick the tasks. The default is every family and condition at level 2.
- `--seeds 1,2,3` adds more problems, which makes the result more certain.
- `--runs 5` sets how often each task runs. The default is 3, or 1 with `--quick`.
- `--parallel 4` runs four trials at the same time.
- `--keep trials/` keeps the files of each failed trial, so that you can look at what the agent did.
- `--max-cost 5` stops after around 5 dollars and keeps the trials so far. The agent has to [report its cost](docs/connecting.md#reporting-the-cost).

`run` exits with 0 when every trial finished, whatever the score. It exits with 2 if the run was cut short, or if the agent did not start or crashed every time.

## Documentation

| Guide | What it covers |
| --- | --- |
| [Walkthrough notebook](examples/desk_helper/walkthrough.ipynb) | A sample product, from the first check to a decision |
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
