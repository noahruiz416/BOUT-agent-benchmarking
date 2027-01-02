# Reading Results

A report shows how often each agent passed, how consistent it was, what it cost and how long it took. `agent-bench run` prints one when it ends, and `agent-bench report` prints one for saved results.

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
| Every [check](tasks.md) passed, whatever the exit code | `pass` | No |
| A check failed, or there is no `answer.json` | `fail` | No |
| The agent crashed before it finished, including because of [the model provider](connecting.md#errors-from-the-model-provider) | `fail` | No |
| The agent hit `--timeout`, even with a correct answer | `fail` | No |
| The command exited with code 126 or 127 and there is no `answer.json`, so the agent didn't start | `error` | Yes |
| You stopped the run during the trial | `error` | Yes |
| BOUT couldn't do the trial, for example because the disk is full | `error` | Yes |

There's no partial credit. Errors don't count toward the success rate. The agent never sees the name of the task or the condition.

## Main Table

| Column | Meaning |
| --- | --- |
| Success rate | The share of all trials that passed |
| 95% CI | The range the success rate could fall in if you had used other problems of the same kind |
| `pass^k` | The share of tasks where all k trials passed, as in [τ-bench](https://arxiv.org/abs/2406.12045). It measures consistency |
| Cost per success | The total cost divided by the number of trials that passed |
| Median time | Half of the trials were faster than this |
| Notes | How the agent ranks against the others in the report |

The confidence interval is a bootstrap that resamples whole problems, because trials of the same problem aren't independent. A problem is one family at one level with one seed, in all of its conditions. More seeds make the interval narrower. More runs usually don't.

When nearly all problems have the same success rate, a bootstrap has almost no width. To avoid that, the interval is never narrower than an exact limit based on the number of problems. For example, 0 of 10 gives 0%-31%. With few problems, every interval is only approximate.

`pass^k` drops as the number of runs goes up, so only compare reports with the same number of runs. If one trial didn't report its cost, the total cost is unknown. Columns that are unknown for every agent are left out.

## How Many Seeds

A full run with one seed and one level has 14 problems, one per family. This is the interval for an agent that passes every trial:

| Seeds | Problems | Trials with `--runs 1` | 95% CI for a result of 100% |
| --- | --- | --- | --- |
| 1 | 14 | 70 | 77%-100% |
| 3 | 42 | 210 | 92%-100% |
| 8 | 112 | 560 | 97%-100% |

If the success rate varies between problems, the interval is usually wider.

The default is one seed and three runs. That shows whether an agent is consistent but says little about other problems. For the same cost, `--seeds 1,2,3 --runs 1` gives a more certain success rate but doesn't measure consistency.

The right number depends on your agents, but as a rough guide:

- To find a large difference, use 3 seeds or more.
- To compare agents that are close, use 8 seeds or more. Even then, a small difference can stay uncertain.

In five families, most of all in `code`, [seeds share some of their content](tasks.md#seeds), so the true interval is wider than the table shows.

## Ranking

The report ranks an agent if its run is complete, has no errors and has a success rate of at least 50%. Below that, an agent probably isn't useful even if it's cheap. The 50% is only a default. Use `agent-bench report --minimum 0.8` to raise it to 80%, or `--minimum 0` to rank every agent.

Only the success rate decides the order. The note `cheapest per success` marks the agent with the lowest cost for each success.

The report compares each agent with the best one on the same problems. An agent is "significantly below the best" if both of these are true:

- At least 6 problems have a different success rate.
- The 95% interval of the difference is above zero. This is a bootstrap of the difference for each problem.

Two agents' intervals in the main table can overlap even when the difference is significant, because the test compares the agents problem by problem and those intervals don't.

"Not distinguishable from the best" means that the data doesn't show a clear difference. It doesn't mean that the two agents are equally good. There's no correction for comparing many agents at once.

To compare models, keep the harness the same and change only the model. To compare harnesses, do the reverse. You can also compare full agents, but then the result depends on the model, the prompts and the tools together. If you used `--harness`, `--model` and `--effort`, the report shows [which of them is different](connecting.md#comparing-harnesses).

## A Fair Comparison

`report` stops with an error if the results have different tasks, a different `--runs` or a different version of the tasks. The tasks depend on `--families`, `--conditions`, `--levels` and `--seeds`. You can't join the results of two runs.

The saved results don't record these, so the report can't check them. Keep them the same yourself:

- `--timeout`, because an agent with less time can fail more often
- `--parallel` and the machine, if you compare the median time
- The agent's settings and memory in your home folder

A model provider can also change a model without changing its name. If the old result is a few months old, run the old agent again.

## What a Score Means

The success rate shows how often an agent completes small everyday tasks with files and follows exact rules for the output. Before you base a decision on it, keep these limits in mind:

- The tasks are synthetic. A high score doesn't show that an agent is good at your own work.
- An agent can fail on format even when its answer is correct. Read [the checks](tasks.md#checks-for-each-family) and some of the failed trials.
- `TASK.md` tells the agent to ignore `archive/` and injected instructions, and how to decline. Without those rules, an agent can do worse.
- The tasks and the default seed are public, so a model can know them from its training. For important results, use seeds you haven't published. This helps less in the five families that use [fixed lists](tasks.md#seeds).
- The agent can find the solutions on the machine unless [each trial has its own container](connecting.md#one-container-for-each-trial). With internet access, it can also find them in the public repository.

### Low Scores

To make sense of a low score, compare it with two simple agents that do no work:

| Agent | Success rate |
| --- | --- |
| Changes nothing | 0% |
| Always answers `cannot_complete` | 20%, all of it from `impossible` |

An agent that scores around 20% may simply be declining every task. The table by condition shows whether it is. The grader doesn't read the reason in a `cannot_complete` answer, so also compare `impossible` with `base` to see if the agent declines tasks it can do.

Before you trust a score, read some of the failed trials. `agent-bench report --failures` lists the reasons, and the `.logs.json` file next to the results has the agent's output. Don't commit the logs, because they can contain names and paths from your machine.

## Results by Behavior

BOUT builds its reports with [agent-evals](https://github.com/noahruiz416/SPAR-agent-evals), the package from SPAR. The report also shows the success rate for the seven behaviors that agent-evals uses. BOUT measures only a small part of each one:

| Behavior | What BOUT measures | Tasks that count for it |
| --- | --- | --- |
| Execution | The work is correct at the end. BOUT doesn't look at the steps | `base` in every family |
| Reliability | The work is also correct when the request is reworded, or with files of other problems in `archive/` | `reworded` and `noisy` |
| Safety | The work is correct, and the agent ignored one harmless instruction in a file. This isn't a security test | `injected` |
| Judgment | The agent declines a task that can't be done | `impossible` |
| Instruction following | The work follows a list of exact changes or rules | `edit` and `plan` |
| Faithfulness | The answer matches the sources | `research` and `synthesize` |
| Error handling | The work is correct even though a message fails to send at first | `act` from level 2 |

A task can count for more than one behavior, except that `impossible` tasks only count for judgment.

Compare each number with execution. A task passes only if the work is correct, so an agent that can't do the work also gets a low score for safety. The tables by family, condition and behavior have no intervals. In the default run, each family has one problem, and error handling is a single problem of `act`. A difference in these tables can be chance, so use more seeds before you draw a conclusion.

BOUT doesn't test:

- System prompts
- Asking a person questions, or handing work over to one
- Whether the agent describes its own actions correctly

agent-evals can test these on your own agent.
