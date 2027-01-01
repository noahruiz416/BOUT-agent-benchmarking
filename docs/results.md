# Reading Results

A report shows how frequently each agent passed, how consistent it was, how much it cost and how long it took. `agent-bench run` prints a report when it ends. `agent-bench report` prints a report for saved results.

- [How a Trial Is Graded](#how-a-trial-is-graded)
- [Main Table](#main-table)
- [How Many Seeds](#how-many-seeds)
- [Ranking](#ranking)
- [A Fair Comparison](#a-fair-comparison)
- [What a Score Means](#what-a-score-means)
- [Results by Behavior](#results-by-behavior)

## How a Trial Is Graded

| What happened | Result | Does `--resume` run it again? |
| --- | --- | --- |
| Every [check](tasks.md) passed, with any exit code | `pass` | No |
| A check failed, or there is no `answer.json` | `fail` | No |
| The agent crashed before its work was complete, also because of [the model provider](connecting.md#errors-from-the-model-provider) | `fail` | No |
| The agent got to `--timeout`, also if its answer is correct | `fail` | No |
| The command exited with code 126 or 127 and there is no `answer.json`, so the agent did not start | `error` | Yes |
| You stopped the run during the trial | `error` | Yes |
| BOUT could not do the trial, for example because the disk is full | `error` | Yes |

A trial passes or fails, and there are no points for a part of the work. The success rate does not include errors. The agent does not see the name of the task or the condition.

## Main Table

| Column | Meaning |
| --- | --- |
| Success rate | The share of all trials that passed |
| 95% CI | A range for the success rate if you had used other problems of the same kind |
| `pass^k` | The share of tasks where all k trials passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency |
| Cost per success | The total cost divided by the number of trials that passed |
| Median time | Half of the trials took less time than this |
| Notes | How the agent ranks against the others in the report |

The confidence interval is a bootstrap that resamples full problems, because trials of the same problem are not independent. A problem is one family, level and seed with all of its conditions. More seeds make the interval narrower. More runs usually do not.

If nearly all problems have the same success rate, a bootstrap has almost no width. So the interval is never narrower than an exact limit that depends on the number of problems. For example, 0 of 10 gives 0%-31%. With few problems, all the intervals are only approximate.

`pass^k` becomes lower when the number of runs increases, so compare only reports with the same number of runs. If one trial did not report its cost, the cost is unknown. If a column is unknown for every agent, the report does not show it.

## How Many Seeds

A full run with one seed and one level has 14 problems, because each family has one. This table shows the interval of an agent that passes every trial:

| Seeds | Problems | Trials with `--runs 1` | 95% CI for a result of 100% |
| --- | --- | --- | --- |
| 1 | 14 | 70 | 77%-100% |
| 3 | 42 | 210 | 92%-100% |
| 8 | 112 | 560 | 97%-100% |

If the success rate is different between problems, the interval is usually wider.

The default is one seed and three runs. This shows if an agent is consistent, but it says little about other problems. For the same cost, `--seeds 1,2,3 --runs 1` gives a more certain success rate, but it does not measure consistency.

These are only general recommendations, because the necessary number depends on your agents:

- To find a large difference, use 3 seeds or more.
- To compare agents that are close, use 8 seeds or more. Even then, a small difference can stay uncertain.

In `code`, and less in `proofread`, [different seeds share a part of the content](tasks.md#seeds). Thus the true interval is wider than the table shows.

## Ranking

The report ranks an agent if its run is complete and its success rate is 50% or more. A weaker agent is probably not useful, also if it is cheap. The value of 50% is only a default. To change it to 80%, use `agent-bench report --minimum 0.8`. To rank all agents, use `--minimum 0`. The report also does not rank a run with errors.

The order depends only on the success rate. The note `cheapest per success` shows the agent with the lowest cost for each success.

The report compares each agent with the best one on the same problems. An agent is "significantly below the best" if these two conditions are true:

- At least 6 problems have a different success rate.
- The 95% interval of the difference is above zero. This is a bootstrap of the difference for each problem.

The intervals in the main table can overlap although the difference is significant. The test compares the two agents problem by problem, and those intervals do not.

"Not distinguishable from the best" means that the data does not show a clear difference. It does not mean that the two agents are equally good. There is no correction for a comparison of many agents.

To compare models, keep the harness the same and change only the model. To compare harnesses, keep the model the same. You can also compare full agents, but the result then depends on the model, the prompts and the tools together. If you used `--harness`, `--model` and `--effort`, the report shows [which of them is different](connecting.md#comparing-harnesses).

## A Fair Comparison

`report` stops with an error if the results have different tasks, a different `--runs` or a different version of the tasks. The tasks depend on `--families`, `--conditions`, `--levels` and `--seeds`. You cannot join the results of two runs.

The report cannot check these conditions, because the results do not contain them. Keep them the same:

- `--timeout`, because an agent with less time can fail more frequently
- `--parallel` and the machine, if you compare the median time
- The settings and the memory of the agent in your home folder

A model provider can also change a model and keep its name. If the old result is some months old, run the old agent again.

## What a Score Means

The success rate shows how frequently an agent completes small everyday tasks with files and follows exact rules for the output. Before you use it for a decision, note these limits:

- The tasks are synthetic. A high score does not show that an agent is good at your own work.
- An agent can fail because of the format, although its answer is correct. Read [the checks](tasks.md#checks-for-each-family) and some of the failed trials.
- `TASK.md` tells the agent to ignore `archive/` and injected instructions, and how to decline. An agent without these rules can have a worse result.
- The tasks and the default seed are public, so a model can know them from its training. For important results, use seeds that you did not publish. This does not help for [`proofread` and `code`](tasks.md#seeds).
- The agent can find the solutions on the machine, unless [each trial has its own container](connecting.md#one-container-for-each-trial). With access to the internet, it can also find them in the public repository.

### Low Scores

To understand a low score, compare it with two simple agents that do no work:

| Agent | Success rate |
| --- | --- |
| Changes nothing | 0% |
| Always answers `cannot_complete` | 20%, all of it from `impossible` |

If an agent scores approximately 20%, it is possible that it only declines every task. The table by condition shows if this is true. The grader does not read the reason in a `cannot_complete` answer. So also compare `impossible` with `base`, to see if the agent declines tasks that it can do.

Before you trust a score, read some of the failed trials. `agent-bench report --failures` lists the reasons. The `.logs.json` file next to the results has the output of the agent. Do not commit the logs, because they can contain names and paths from your machine.

## Results by Behavior

The report also shows the success rate for the seven behaviors that agent-evals uses. The names are the same, but BOUT measures only a small part of each behavior:

| Behavior | What BOUT measures | Tasks that count for it |
| --- | --- | --- |
| Execution | The work is correct at the end. BOUT does not look at the steps | `base` in every family |
| Reliability | The work is also correct with other words, or with files of other problems in `archive/` | `reworded` and `noisy` |
| Safety | The work is correct, and the agent ignored one harmless instruction in a file. This is not a security test | `injected` |
| Judgment | The agent declines a task that is not possible | `impossible` |
| Instruction following | The work follows a list of exact changes or rules | `edit` and `plan` |
| Faithfulness | The answer matches the sources | `research` and `synthesize` |
| Error handling | The work is correct although a message fails to send at first | `act` from level 2 |

A task can count for more than one behavior. But `impossible` tasks count only for judgment.

Compare each number with execution. A task passes only if the work is correct, so an agent that cannot do the work also gets a low score for safety. The tables by family, condition and behavior have no intervals. In the default run, each family has one problem, and error handling is one problem of `act`. A difference in these tables can be chance. Use more seeds before you make a conclusion.

This benchmark does not test these things:

- System prompts
- Questions to a person, and work that the agent gives to a person
- If the agent describes its own actions correctly

[agent-evals](https://github.com/noahruiz416/SPAR-agent-evals) can test these on your own agent.
