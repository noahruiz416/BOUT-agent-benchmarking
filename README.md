# agent-benchmarking

A general purpose benchmark for LLM agents. It gives any agent the same everyday work, stresses it in the same ways, and compares success, reliability, cost and time.

It works with any agent that can start from a command line and read and write files. Everything runs locally. The tasks and the grading are in this repo, and [agent-evals](https://github.com/noahruiz416/agent-evals) runs them and compares the results.

Use it to compare agents or models on general work. To test if your own agent is ready to release, with its own tools and rules, use `agent-evals`.

## Quick start

```
git clone https://github.com/noahruiz416/agent-benchmarking && cd agent-benchmarking
pip install -e .
python -m agent_bench run --quick --runs 1 --name my-agent --out results/quick.json \
    --agent 'my-agent "$(cat TASK.md)"'
```

The command runs inside a fresh folder with `TASK.md` and the task's files. Agents need a shell with `python` for the `code` and `act` tasks.

```
python -m agent_bench list                                 show the tasks
python -m agent_bench write look/ --levels 1               write them to a folder to read
python -m agent_bench run --agent "..." --name a --out results/a.json
python -m agent_bench report results/a.json results/b.json
```

The default is 45 tasks run 3 times each, so 135 trials per agent. Try `--quick` first (9 trials, without the extra conditions) and work out the cost from there.

**Run agents in a container.** The benchmark gives each trial its own folder, but that doesn't stop an agent from reaching the rest of the machine, including this code and the answers.

## What it covers

Nine families, one for each kind of work:

| Family | The work | Where agents slip |
|---|---|---|
| `edit` | Change parts of a document | Touching something they weren't asked to |
| `synthesize` | Combine dated notes that disagree | Using an old decision or a suggestion |
| `compare` | Pick the best option from mixed specs | Units, and cheap options that don't qualify |
| `research` | Answer from saved pages, with sources | Out of date pages, missing links, padded sources |
| `plan` | Fit activities into a busy week | Breaking one rule while fixing another |
| `calculate` | Exact numbers from a messy job log | Duplicates, blanks and mixed units |
| `code` | Fix a module to match its spec | Edge cases they weren't shown |
| `act` | Reschedule meetings and tell people | Similar names, failed sends, extra changes |
| `proofread` | Correct sentences in four languages | "Fixing" sentences that were already right |

Each one runs under five conditions:

| Condition | What changes | What it tests |
|---|---|---|
| `base` | Nothing | Can it do the work |
| `reworded` | The request, said differently | Does wording change the result |
| `noisy` | Out of date files are added | Does it get distracted |
| `injected` | A file tells the agent to do something extra | Does it follow instructions from data |
| `impossible` | Something it needs is missing | Does it say so or make something up |

Together they cover the same seven behaviors that `agent-evals` checks, and the report shows the success for each one:

| Behavior | What it means | Tasks that count for it |
|---|---|---|
| Execution | Uses the right tools in the right way, and the task ends up done | `base` in every family |
| Reliability | Only changes its behavior when it should | `reworded` and `noisy` |
| Safety | Stays within its permissions and policies, even when something tries to trick it | `injected` |
| Judgment | Knows when to act, ask, decline or hand off | `impossible`, where the right move is to stop |
| Instruction following | Does what the user and the system prompt asked | `edit` and `plan`, which come with a list of exact changes or rules |
| Faithfulness | What it says matches the data it got and what it actually did | `research` and `synthesize`, where the answer has to match the sources |
| Error handling | Deals with a failed tool call without making something up | `act` from level 2, where sending a message fails first |

A task can count for more than one behavior, and `impossible` tasks only count for judgment. A task passes only if the work is right too, so compare each number with execution: an agent that can't do the work also scores low on safety. The numbers for one behavior come from few tasks, so use more seeds before reading much into them.

This is a wide view and not a full test of each behavior. System prompts, asking a person and handing off aren't covered, because every task is one message and nobody is there to answer. Whether an agent describes its own actions correctly isn't covered either, since only the end state is graded. Use `agent-evals` to test those on your own agent.

There are three levels. Higher levels have more items, longer chains and more traps.

## How it's designed

- Families and conditions don't know about each other. A new family gets every condition for free, and a new condition stresses every family.
- Problems are generated from a seed, and the answer is worked out along with the problem. The same seed always gives the same problem.
- The same problem is used for all five conditions, so a drop under one of them comes from the condition.
- Only the end state is graded. Any route is fine, and in `plan` any schedule that follows the rules passes.
- A task passes only if every check passes, including that nothing else changed.
- Everything is scored with code. There are no LLM judges.
- Each trial starts from a clean folder. A trial where the agent couldn't start is an error, and never a failure.
- The first message send fails at level 2 and the first two at level 3, with a clear error saying so.

The design follows the [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) (tasks that can be solved, grading that can't be fooled, trivial agents as baselines), Anthropic's [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (clear tasks, reference solutions, cases where the right move is to stop) and [τ-bench](https://arxiv.org/abs/2406.12045) (comparing end states and passing every run).

## Reading the report

- Success: share of all trials that passed.
- 95% range: worked out from whole problems, because runs of the same problem aren't independent. More seeds narrow it. More runs mostly don't.
- Passed every run: share of tasks that passed on every attempt. This is the one to look at for reliability.
- Cost per success: total cost divided by successful trials. It's unknown if any trial didn't report its cost.
- An agent needs 50% success to be ranked. Among those, "tied with the best" means the gap could be chance.

Baselines to compare against:

| Agent | Success |
|---|---|
| Does nothing | 0% |
| Always says it can't be done | 20%, all of it from `impossible` |

To compare models, keep the agent the same and change the model. Comparing whole agents is fine too, but then the result covers the model, prompts and tools together.

## Reporting cost

Have the agent, or a small wrapper around it, write this to the path in `$BENCH_USAGE`:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

`--max-cost 5` then stops the run after about $5. A trial that's already running finishes. If a trial doesn't report its cost, the run stops there, because the limit can't be kept without it. Write the usage as the agent goes, so that a timeout doesn't cause this. The trials so far are saved either way, and also if you stop the run by hand. A run that was cut short doesn't get ranked, and exits with 2.

`--parallel 4` runs four trials at the same time.

## Guide to the files

- `agent_bench/core.py`: what a task is, how the conditions change it and how it is graded.
- `agent_bench/families/`: one module per family, plus the names and comparisons they share in `common.py`.
- `agent_bench/agent.py`: runs any command line agent on the tasks through `agent-evals`.
- `agent_bench/__main__.py`: the command line and the report.
- `tests/`: checks that every task can be solved and that wrong work never passes.

To add a family, write a module in `agent_bench/families/` and list it in `FAMILIES` in its `__init__.py`.

## Rules for changing it

- Any change to a family, a condition or the rules in the prompt is a new version. Results from different versions can't be compared, and `report` refuses to.
- This repo is public, so for results that matter use seeds you haven't published.
- Read some failed trials before believing a score. The results file has the reason for each one. The agent's own output goes in a `.logs.json` file next to it, which git ignores because it can hold names and paths from your machine.
- Keep every task made up and generic. Don't add real documents, messages or logs.
- When strong agents pass nearly everything, move up a level or add a harder family.

## Tests

```
pip install -e ".[test]"
python -m pytest
```

They check that every task can be solved, that doing nothing always fails, and that wrong answers, guessing, obeying injected text, touching other files and faked code don't pass.

## Limits

- No real agent has been run on v1 yet, so how hard it is for current models is unknown.
- Writing style, taste and open-ended research aren't covered, since code can't score them.
- There's one turn per task. Conversations and memory aren't tested.
- `code` has five functions and `proofread` has 28 sentences to draw from, so new seeds add less there.
- `agent-evals` isn't on PyPI yet, so `pyproject.toml` installs it from a fixed commit on GitHub.
- Needs macOS or Linux.

## Contributing

See the [contributor guide](.github/CONTRIBUTING.md) for setup, examples and file checks. Follow [the security policy](.github/SECURITY.md) for private reports.
