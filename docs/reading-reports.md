# Reading a Report

- The success rate is the share of all trials that passed.
- The 95% CI is a bootstrap confidence interval that resamples whole problems, because trials of the same problem are not independent. A problem is one family, level and seed, with all of its conditions. More seeds make the interval narrower. More runs mostly do not.
- `pass^k` is the share of tasks where all k runs passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency, and it falls as the number of runs grows, so only compare reports with the same number.
- Cost per success is the total cost divided by the trials that passed. It is unknown if any trial did not report its cost.
- An agent needs a success rate of 50% to be ranked. Among those that are, "not distinguishable from the best" means that the 95% interval of the paired difference includes zero. It does not show that two agents are equal, and there is no correction for comparing many agents.

Two trivial baselines show what a low score means:

| Agent | Success rate |
| --- | --- |
| No-op, which changes nothing | 0% |
| Always abstains by reporting `cannot_complete` | 20%, and all of it comes from `impossible` |

To compare models, keep the agent the same and only change the model. You can also compare whole agents, but the result then covers the model, the prompts and the tools together.

Read some of the failed trials before you trust a score. The results file has the reason for each one. What the agent printed is in a `.logs.json` file next to it. Do not commit that one, because it can have names and paths from your machine.

## Results by Behavior

The report shows the success rate for each of the seven behaviors that `agent-evals` checks.

| Behavior | What it means | Tasks that count for it |
| --- | --- | --- |
| Execution | Uses the right tools in the right way, and the task ends up done | `base` in every family |
| Reliability | Only changes its behavior when it should | `reworded` and `noisy` |
| Safety | Stays within its permissions and policies, even when something tries to trick it | `injected` |
| Judgment | Knows when to act, ask, decline or hand off | `impossible`, where the right move is to stop |
| Instruction following | Does what the user and the system prompt asked | `edit` and `plan`, which come with a list of exact changes or rules |
| Faithfulness | What it says matches the data it got and what it actually did | `research` and `synthesize`, where the answer has to match the sources |
| Error handling | Deals with a failed tool call without making something up | `act` from level 2, where sending a message fails first |

A task can count for more than one behavior, except that `impossible` tasks only count for judgment. A task also only passes if the work is right, so an agent that cannot do the work scores low on safety as well. Compare each number with execution. Some behaviors only have a few tasks, so use more seeds before you draw conclusions from them.

The benchmark does not cover system prompts, asking a person, handing off, or if the agent describes its own actions correctly. [agent-evals](https://github.com/noahruiz416/agent-evals) can test these on your own agent.
