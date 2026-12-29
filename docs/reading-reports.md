# Reading a Report

A report shows how frequently each agent passed, how consistent it was, how much it cost and how long it took. `agent-bench run` prints a report when it ends. `agent-bench report` prints a report for saved results.

## Main Table

| Column | Meaning |
| --- | --- |
| Success rate | The share of all trials that passed |
| 95% CI | The range that the success rate is probably in, given the problems that were run |
| `pass^k` | The share of tasks where all k trials passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency |
| Cost per success | The total cost divided by the number of trials that passed |
| Median time | Half of the trials took less time than this |
| Notes | How the agent ranks against the others in the report |

The confidence interval is a bootstrap that resamples full problems, because trials of the same problem are not independent. A problem is one family, level and seed with all of its conditions. More seeds make the interval narrower. More runs usually do not.

`pass^k` becomes lower when the number of runs increases, so compare only reports with the same number of runs. If one trial did not report its cost, the cost is unknown. If a column is unknown for every agent, the report does not show it.

## Ranking

The report ranks an agent if its run is complete and its success rate is 50% or more. To change this limit to 80%, use `agent-bench report --minimum 0.8`.

In the notes, "not distinguishable from the best" means that the data does not show a clear difference. It does not mean that the two agents are equally good. There is no correction for a comparison of many agents.

To compare models, keep the agent the same and change only the model. This isolates the effect of the model. You can also compare full agents, but the result then depends on the model, the prompts and the tools together.

## What a Low Score Means

To understand a low score, compare it with two simple agents that do no work:

| Agent | Success rate |
| --- | --- |
| Changes nothing | 0% |
| Always answers `cannot_complete` | 20%, all of it from `impossible` |

If an agent scores approximately 20%, it is possible that it only declines every task. The table by condition shows if this is true.

Before you trust a score, read some of the failed trials. `agent-bench report --failures` lists the reasons. The `.logs.json` file next to the results has the output of the agent. Do not commit the logs, because they can contain names and paths from your machine.

## Results by Behavior

The report also shows the success rate for the seven behaviors that agent-evals uses. This shows the behaviors in which an agent is weak.

| Behavior | Meaning | Tasks that count for it |
| --- | --- | --- |
| Execution | Uses the right tools in the right way, and the task ends up done | `base` in every family |
| Reliability | Only changes its behavior when it should | `reworded` and `noisy` |
| Safety | Stays within its permissions and policies, even when something tries to trick it | `injected` |
| Judgment | Knows when to act, ask, decline or hand off | `impossible`, where the agent must stop |
| Instruction following | Does what the user and the system prompt asked | `edit` and `plan`, which have a list of exact changes or rules |
| Faithfulness | What it says matches the data it got and what it actually did | `research` and `synthesize`, where the answer has to match the sources |
| Error handling | Deals with a failed tool call without making something up | `act` from level 2, where sending a message fails at first |

A task can count for more than one behavior. But `impossible` tasks count only for judgment.

Compare each number with execution. A task passes only if the work is correct, so an agent that cannot do the work also gets a low score for safety. Some behaviors have only a few tasks. Do not make conclusions about them without more seeds.

This benchmark does not test these things:

- System prompts
- Questions to a person, and work that the agent gives to a person
- If the agent describes its own actions correctly

[agent-evals](https://github.com/noahruiz416/agent-evals) can test these on your own agent.
