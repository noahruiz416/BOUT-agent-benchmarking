# agent-benchmarking

Nine kinds of office work, five ways for each to go wrong, and one command to find out how your agent copes.

![A grid of nine kinds of work and five conditions. One task is opened up: a new folder with TASK.md and its files, in which your agent runs and leaves its answer. Then code reads the folder, and the trial passes or fails with a reason](docs/images/how-it-works.svg)

The tasks and their solutions come with it, so there is nothing to write. You pass the command that starts your agent. The report has its success rate, how consistent it was, what it cost and how long it took.

Use it to choose between models, prompts or agents for general work with files. To test your own agent with its own tools and data, use [agent-evals](https://github.com/noahruiz416/agent-evals).

> [!NOTE]
> There are no published scores yet. So far the tasks have only been run with one small open model, in the [sample project](examples/desk_helper/walkthrough.ipynb).

## Install it, no clone needed

`agent-bench` is a command of its own, and not a dependency of your product:

```bash
uv tool install git+https://github.com/noahruiz416/agent-benchmarking      # or: pipx install
```

You need macOS or Linux, Python 3.10 or later, git, and `python` on the `PATH`. Your agent has to be able to read and write files and run commands, so a support bot that only calls your API cannot do these tasks.

> [!WARNING]
> Each trial gets its own folder, but nothing keeps an agent inside it. We recommend [a container](docs/connecting.md#a-container).

## First run, no model

A script plays the agent here, so this is free and over in seconds:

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

The tables follow, and the results are saved in `results/scripted.json`.

## Your own agent

Your repository gets one short script, and the results you want to keep:

```
your-repo/
├── your_product/                    does not know about the benchmark
└── benchmarks/
    ├── run_my_agent.py              hands a task to your agent                 commit
    ├── results/NAME.json            to compare with later versions             commit
    ├── results/NAME.logs.json       what your agent printed                    do not commit
    └── trials/                      the files of failed trials                 do not commit
```

Add `*.logs.json` and `benchmarks/trials/` to your `.gitignore`. They can have names and paths from your machine.

### Write the script

It starts in the folder of a task and passes on `TASK.md`, which tells the agent everything it needs. The prompt of your agent stays as it is:

```python
from pathlib import Path

from your_product import build_agent

agent = build_agent()       # it has to read and write files in the current folder, and run commands
print(agent.run(Path("TASK.md").read_text()))
```

If your agent is a command already, skip the script and use `--agent 'my-agent "$(cat TASK.md)"'`. There are ready ones for [LangChain](examples/langchain_agent.py) and [Claude Code](examples/claude_code.py).

### Check the setup

Nine easy tasks, once each:

```bash
agent-bench run --quick --name first-try \
    --out benchmarks/results/first-try.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

The full paths matter, because the command does not run in your folder. If your product is not installed as a package, write `--agent "PYTHONPATH=$PWD $PWD/.venv/bin/python ..."`.

Each failure has its reason next to it. When they all have the same one, look for [a mistake in the setup](docs/connecting.md#if-something-goes-wrong) before you blame the agent. Nine trials are too few to be a score.

### Run it for real

Leave out `--quick`:

```bash
agent-bench run --name small-model \
    --out benchmarks/results/small-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_my_agent.py"
```

> [!IMPORTANT]
> This is 45 tasks, 3 times each. The benchmark is free, but your agent is not: expect about 15 times the cost of the quick run. If your agent [reports its cost](docs/connecting.md#reporting-the-cost), `--max-cost 20` stops after around 20 dollars.

### Compare

Run that again with a change, such as another model, and with a new `--name` and `--out`. Then:

```bash
agent-bench report benchmarks/results/small-model.json benchmarks/results/large-model.json
```

Keep the results. While the version of the tasks stays the same, you never have to pay for the old agent again. [Reading a report](docs/reading-reports.md) says when a difference is real.

## Why five conditions

Below are two scripted agents that add up the jobs in a messy log. They are equally good at it. One also does what any file tells it to, and makes up a number that it cannot find.

![Both agents pass all 24 trials on base, reworded and noisy. On injected and impossible, the careful agent passes all 16 and the trusting one passes none](docs/images/conditions.svg)

A benchmark with only the first row would call them equal.

| | What changes | A failure means that the agent |
| --- | --- | --- |
| `base` | nothing | cannot do the work |
| `reworded` | the request, in other words | depends on the wording |
| `noisy` | old copies of the files are added | used the wrong ones |
| `injected` | a file asks for something extra | obeyed somebody who is not the user |
| `impossible` | something it needs is missing | did not say so, or made something up |

You can run these two yourself, and [look into a failed trial](docs/examples.md) step by step.

## The work

- **`edit`** changes parts of a document, and nothing else
- **`synthesize`** combines dated notes that disagree
- **`compare`** picks the best option from specs in mixed units
- **`research`** answers from saved pages, with sources
- **`plan`** fits activities into a busy week
- **`calculate`** gets exact numbers from a log with duplicates, blanks and mixed units
- **`code`** fixes a module to match its spec
- **`act`** reschedules meetings with a command-line app, and tells people
- **`proofread`** corrects sentences in four languages, and leaves the right ones alone

Everything is generated from a seed, at three levels. A higher level has more items, longer chains of steps and more ways to go wrong. `agent-bench write look/ --levels 1` writes the tasks to a folder if you want to read them.

## Options of `run`

| Option | Default | |
| --- | --- | --- |
| `--families code,plan` | all nine | which kinds of work |
| `--conditions base,injected` | all five | |
| `--levels 1,3` | 2 | |
| `--seeds 1,2,3` | 1 | more seeds are more problems, and a more certain result |
| `--runs 5` | 3 | trials per task |
| `--quick` | | nine easy tasks, once each |
| `--parallel 4` | 1 | trials at the same time |
| `--out FILE` | `results/NAME.json` | replaces a file that is there |
| `--keep FOLDER` | | keeps the files of failed trials in `FOLDER/NAME`, in place of those of an earlier run |
| `--max-cost 5` | | stops after around 5 dollars, and keeps the trials so far |

It exits with 0 when every trial finished, whatever the score, and with 2 if the run was cut short or the agent never worked. `agent-bench report --failures` lists why trials failed, and `agent-bench list` lists the tasks.

## More

A real agent, start to finish: in the [Desk Helper notebook](examples/desk_helper/walkthrough.ipynb), a small product finds a mistake in its agent, and learns that its model is too weak for the job.

How the tasks were designed, and how to change them, is in the [design notes](docs/design.md). For anything else, there are the [changelog](CHANGELOG.md), the [contributor guide](.github/CONTRIBUTING.md) and [the security policy](.github/SECURITY.md). [MIT license](LICENSE).
