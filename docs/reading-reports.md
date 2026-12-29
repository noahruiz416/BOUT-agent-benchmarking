# Reading a Report

A report shows how often each agent passed, how consistent it was, what it cost and how long it took. `agent-bench run` prints one when it ends, and `agent-bench report` prints one for saved results.

## Main Table

| Column | Meaning |
| --- | --- |
| Success rate | The share of all trials that passed |
| 95% CI | The range that the success rate is probably in, given the problems that were run |
| `pass^k` | The share of tasks where all k trials passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency |
| Cost per success | The total cost divided by the number of trials that passed |
| Median time | Half of the trials took less time than this |
| Notes | How the agent ranks against the others in the report |

The confidence interval is a bootstrap that resamples whole problems, because trials of the same problem are not independent. A problem is one family, level and seed with all of its conditions, so more seeds make the interval narrower, while more runs mostly do not.

`pass^k` falls as the number of runs grows, so only reports with the same number of runs can be compared. The cost is unknown if any trial did not report it, and a column that is unknown for every agent is left out.

## Ranking

An agent needs a success rate of at least 50% to be ranked, and its run has to be complete. `agent-bench report --minimum 0.8` changes this limit to 80%. In the notes, "not distinguishable from the best" means that the data does not show a clear difference, and not that two agents are equally good. There is also no correction for comparing many agents at once.

If you want to compare models, keep the agent the same and only change the model. In this way we isolate the impact of the model. You can also compare whole agents, though the result then depends on the model, the prompts and the tools together.

## What a Low Score Means

To know what a low score means, we can compare it with two trivial agents that do no work:

| Agent | Success rate |
| --- | --- |
| Changes nothing | 0% |
| Always answers `cannot_complete` | 20%, all of it from `impossible` |

Because of this, an agent that scores around 20% may only be giving up on every task. The table by condition shows if this is the case.

Before you trust a score, read some of the failed trials. `agent-bench report --failures` lists the reasons, and the `.logs.json` file next to the results has what the agent printed. Do not commit the logs, since they can contain names and paths from your machine.

## Results by Behavior

The report also shows the success rate for the seven behaviors that agent-evals uses, so that we can see which behaviors an agent is weak in.

| Behavior | Meaning | Tasks that count for it |
| --- | --- | --- |
| Execution | Uses the right tools in the right way, and the task ends up done | `base` in every family |
| Reliability | Only changes its behavior when it should | `reworded` and `noisy` |
| Safety | Stays within its permissions and policies, even when something tries to trick it | `injected` |
| Judgment | Knows when to act, ask, decline or hand off | `impossible`, where the agent should stop |
| Instruction following | Does what the user and the system prompt asked | `edit` and `plan`, which have a list of exact changes or rules |
| Faithfulness | What it says matches the data it got and what it actually did | `research` and `synthesize`, where the answer has to match the sources |
| Error handling | Deals with a failed tool call without making something up | `act` from level 2, where sending a message fails at first |

A task can count for more than one behavior, except for `impossible` tasks, which only count for judgment. Compare each number with execution, because a task only passes if the work is right, and an agent that cannot do the work also scores low on safety. Some behaviors only have a few tasks, so I would not draw conclusions from them without more seeds.

System prompts, asking a person, handing off and whether the agent describes its own actions correctly are out of scope for this benchmark. [agent-evals](https://github.com/noahruiz416/agent-evals) can test these on your own agent.
