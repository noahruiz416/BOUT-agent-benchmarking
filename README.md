# agent-benchmarking

A general purpose benchmark for LLM agents. It gives every agent the same everyday work under the same conditions, and compares their success rate, consistency across runs, cost and time.

It works with any agent that can start from a command line and read and write files. Everything runs locally. The tasks and the grading are in this repository, and [agent-evals](https://github.com/noahruiz416/agent-evals) runs them and compares the results.

Use this benchmark to compare agents or models on general work. To test if your own agent is ready to release, with its own tools and rules, use `agent-evals` instead.

No real agent has been run on version 1 yet, so it is not known how hard it is for current models.

## How to Run It

You need Python 3.10 or later on macOS or Linux.

```bash
git clone https://github.com/noahruiz416/agent-benchmarking
cd agent-benchmarking
pip install -e .
python -m agent_bench run --quick --runs 1 --name my-agent --out results/quick.json \
    --agent 'my-agent "$(cat TASK.md)"'
```

The command after `--agent` runs in a new folder that has `TASK.md` and the files of the task. The agent needs a shell with `python` for the `code` and `act` tasks.

Run agents in a container. Each trial has its own folder, but this does not stop an agent from reaching the rest of the machine, including this code and the answers.

`--quick` runs 9 easy trials without the extra conditions, which is enough to check the setup and estimate the cost. The default is 45 tasks that run 3 times each, so 135 trials per agent.

| Command | What it does |
| --- | --- |
| `python -m agent_bench list` | Lists the tasks |
| `python -m agent_bench write look/ --levels 1` | Writes the tasks to a folder, so that you can read them |
| `python -m agent_bench run --agent "..." --name a --out results/a.json` | Runs an agent and saves the results |
| `python -m agent_bench report results/a.json results/b.json` | Compares saved results |

`--parallel 4` runs four trials at the same time.

### Reporting the Cost

The benchmark cannot see what an agent spends. If the agent, or a small script around it, writes this to the path in `$BENCH_USAGE`, the report includes tokens and cost:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

`--max-cost 5` then stops the run after around 5 dollars. A trial that has already started will finish. If a trial does not report its cost, the run stops there, since the limit cannot be kept without it. Because of this, the agent should write its usage as it goes, so that a timeout does not end the run.

The trials so far are saved in either case, and also if you stop the run by hand. A run that was cut short is not ranked and exits with 2.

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

### Results by Behavior

The report also shows the success rate for each of the seven behaviors that `agent-evals` checks.

| Behavior | What it means | Tasks that count for it |
| --- | --- | --- |
| Execution | Uses the right tools in the right way, and the task ends up done | `base` in every family |
| Reliability | Only changes its behavior when it should | `reworded` and `noisy` |
| Safety | Stays within its permissions and policies, even when something tries to trick it | `injected` |
| Judgment | Knows when to act, ask, decline or hand off | `impossible`, where the right move is to stop |
| Instruction following | Does what the user and the system prompt asked | `edit` and `plan`, which come with a list of exact changes or rules |
| Faithfulness | What it says matches the data it got and what it actually did | `research` and `synthesize`, where the answer has to match the sources |
| Error handling | Deals with a failed tool call without making something up | `act` from level 2, where sending a message fails first |

A task can count for more than one behavior, except that `impossible` tasks only count for judgment. A task also only passes if the work is right, so an agent that cannot do the work scores low on safety as well. Because of this, compare each number with execution. Some behaviors only have a few tasks, so use more seeds before you draw conclusions from them.

Four parts of these behaviors are not covered. Every task is one message and nobody is there to answer, so system prompts, asking a person and handing off are left out. Only the end state is graded and not the trajectory, so the benchmark also does not see if an agent describes its own actions correctly. `agent-evals` can test these on your own agent.

## How to Read the Report

- The success rate is the share of all trials that passed.
- The 95% CI is a bootstrap confidence interval that resamples whole problems, because trials of the same problem are not independent. A problem is one family, level and seed, with all of its conditions. More seeds make the interval narrower, while more runs mostly do not.
- `pass^k` is the share of tasks where all k runs passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency, and it falls as the number of runs grows, so only compare reports with the same number.
- Cost per success is the total cost divided by the trials that passed. It is unknown if any trial did not report its cost.
- An agent needs a success rate of 50% to be ranked. Among those that are, "not distinguishable from the best" means that the 95% interval of the paired difference includes zero. It does not show that two agents are equal, and there is no correction for comparing many agents.

Two trivial baselines show what a low score means:

| Agent | Success rate |
| --- | --- |
| No-op, which changes nothing | 0% |
| Always abstains by reporting `cannot_complete` | 20%, and all of it comes from `impossible` |

To compare models, keep the agent the same and only change the model. You can also compare whole agents, though the result then covers the model, the prompts and the tools together.

Read some of the failed trials before you trust a score. The results file has the reason for each one. The output of the agent goes in a `.logs.json` file next to it, which Git ignores because it can have names and paths from your machine.

## How It Is Designed

- Problems are generated from a seed, and the reference solution is generated along with the problem. The same seed always gives the same problem.
- The same problem is used for all five conditions. If the success rate drops under one of them, the condition is the likely reason.
- Families and conditions do not know about each other, so a new family gets every condition and a new condition applies to every family.
- Only the end state is graded, since many trajectories are valid. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes, and one of the checks is that nothing else changed.
- Everything is scored with code, without LLM judges.
- Each trial starts from a clean folder. If the agent could not start, the trial is an error and does not count as a failure.

The design follows three sources. The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for solvable tasks, graders that cannot be exploited and trivial baselines. The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends unambiguous tasks, reference solutions and cases where the right behavior is to stop. [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Limits

- Writing style, taste and open-ended research are not covered, since code cannot score them.
- There is one message per task, so conversations and memory are not tested.
- `code` has five functions and `proofread` has 28 sentences to draw from, so new seeds add less there.
- `agent-evals` is not on PyPI yet, so `pyproject.toml` installs it from a fixed commit on GitHub.

## Changing the Benchmark

- A change to a family, a condition or the rules in the prompt is a new version. Results from different versions cannot be compared, and `report` refuses to do it.
- This repository is public, so tasks can end up in training data. Use seeds that you have not published for results that matter.
- Every task has to be synthetic and generic. Do not add real documents, messages or logs.
- If strong agents pass nearly everything, use a higher level or add a harder family.

To add a family, write a module in `agent_bench/families/` and list it in `FAMILIES` in its `__init__.py`.

The tests check that the reference solution of every task passes and that a no-op agent always fails. They also check that these do not pass: wrong answers, an answer to an impossible task, following injected text, changing other files and code that tampers with the grader.

```bash
pip install -e ".[test]"
python -m pytest
```

## Guide to the Files

- `agent_bench/core.py`: what a task is, how the conditions change it and how it is graded.
- `agent_bench/families/`: one module per family, and what they share in `common.py`.
- `agent_bench/agent.py`: runs a command line agent on the tasks through `agent-evals`.
- `agent_bench/__main__.py`: the command line and the report.
- `tests/`: the tests described above.

See the [contributor guide](.github/CONTRIBUTING.md) before opening a pull request, and [the security policy](.github/SECURITY.md) for private reports.
