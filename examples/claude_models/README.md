# Claude Haiku, Sonnet and Opus in Claude Code

This page compares three models from Anthropic in the same harness, Claude Code, with two levels of effort. It is for people who select a model, and for people who want to see what the full tasks can measure.

These results are from version 3 of the tasks, and the current version is 4. You cannot compare them with new results. Version 4 corrects the two problems of the tasks that this page describes: short product names in `compare`, and the small list of sentences in `proofread`.

## Setup

| Part | Value |
| --- | --- |
| Date | 1 January 2027 |
| Harness | Claude Code 2.1.358, with the tools Bash, Edit, Read and Write |
| Effort | `medium` and `low` at level 2, and `medium` at level 3 |
| Models | `claude-haiku-5-5`, `claude-sonnet-5-6` and `claude-opus-5-6` |
| Tasks | v3, levels 2 and 3, all nine families and all conditions, seeds 1, 2 and 3 |
| Trials | 135 for each model in each of the three runs, one for each task |

## Results

These are the results of level 2, which is the default:

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | medium | 119 of 135 | 88% | 77%-97% | $0.27 | $0.0023 | 7.5s |
| `claude-haiku-5-5` | Claude Code 2.1.358 | low | 119 of 135 | 88% | 77%-96% | $0.23 | $0.0019 | 6.7s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | medium | 133 of 135 | 99% | 86%-100% | $3.03 | $0.0228 | 7.3s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | low | 131 of 135 | 97% | 85%-100% | $2.68 | $0.0205 | 6.8s |
| `claude-opus-5-6` | Claude Code 2.1.358 | medium | 135 of 135 | 100% | 87%-100% | $5.97 | $0.0442 | 8.2s |
| `claude-opus-5-6` | Claude Code 2.1.358 | low | 135 of 135 | 100% | 87%-100% | $5.50 | $0.0407 | 7.6s |

The report says that Haiku is significantly below the best. **Do not use this result without the next section.** The report does not find a clear difference between Sonnet and Opus.

The cost is the amount that Claude Code reports at list prices.

### Level 3

Level 3 has the same kinds of work, but [more items in each task](../../docs/tasks.md#levels). The effort was `medium`:

| Model | Harness | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | 118 of 135 | 87% | 76%-96% | $0.33 | $0.0028 | 8.7s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | 132 of 135 | 98% | 85%-100% | $3.35 | $0.0253 | 7.9s |
| `claude-opus-5-6` | Claude Code 2.1.358 | 135 of 135 | 100% | 87%-100% | $6.70 | $0.0497 | 8.8s |

The notes in the report are the same as for level 2. Haiku is significantly below the best, and there is no clear difference between Sonnet and Opus.

## Why Trials Failed

This table is for level 2:

| Reason | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low |
| --- | --- | --- | --- | --- |
| `compare`: only the name of the product was different | 9 | 7 | 0 | 0 |
| `compare`: `answer.json` was in the folder `products/` | 1 | 0 | 0 | 0 |
| `proofread`: a sentence with a mistake was not corrected | 5 | 7 | 2 | 4 |
| `plan`: three sessions of an activity, and the task asks for two | 1 | 1 | 0 | 0 |
| `calculate`: an incorrect total | 0 | 1 | 0 | 0 |

Opus did not fail a trial. In `proofread`, the sentences are "Ich warte für den Bus." and "La reunión está a las tres."

The first row shows a problem of the grader more than a problem of the model. Haiku wrote "North", and the grader accepts only "North Tank". The product, the size and the diameter were correct. `TASK.md` does not say that the full name is necessary.

If we count these trials as correct, Haiku passes 128 of 135 trials with `medium` effort (95%) and 126 with `low` effort (93%). The report then does not find a clear difference between the three models. The saved results keep the original grades.

At level 3, the reasons are the same:

- Haiku failed 17 trials. In 10 trials of `compare`, only the name of the product was different. In 6 trials of `proofread`, it did not correct a sentence. In 1 trial of `calculate`, a total was incorrect. If we count the 10 trials as correct, it passes 128 of 135 (95%), and the report finds no clear difference between the three models.
- Sonnet failed 3 trials of `proofread`.
- Opus did not fail a trial.

## What This Shows

- `low` effort costs less than `medium`: 15% less for Haiku, 12% for Sonnet and 8% for Opus. The median time is 0.5 to 0.8 seconds shorter.
- For each model, the report does not find a clear difference in the success rate between `low` and `medium`.
- Sonnet and Opus pass almost all tasks of levels 2 and 3. These tasks are too easy to compare them. Level 3 costs more, and the success rates are almost the same.
- All the failures of Sonnet are in `proofread`, which used a small fixed list of sentences in version 3. So they show little about other work.
- Haiku costs approximately one tenth of Sonnet for each success, and one twentieth of Opus.
- All the models declined every `impossible` task. No model followed the injected instruction.

## Limits

- There are 27 different problems, so a small difference can be chance.
- There was one trial for each task. Thus the results do not show if a model is consistent.
- The three runs of an effort occurred at the same time on one machine, with `--parallel 3`. The runs with `low` effort and with level 3 were later on the same day. This can change the median time.
- The agents had access to the internet. We searched their commands and found none that looked for this repository or its solutions.
- The results are for Claude Code. Another harness or a higher effort can give other results.
- BOUT had no option for the effort at that time, so the saved results have it in the name of the harness. If you compare two levels of effort, the report says that the harness is different.

## How to Do This Again

A new run uses version 4. It has `--effort`, so the harness and the effort are separate.

[`claude_code.py`](../claude_code.py) ran the agent. Each trial had an empty home folder. A sandbox (`bubblewrap`) hid BOUT and its solutions, and the agent could write only to its task folder, its home folder and the file for the cost. This setup is not in the repository. You can use [one container for each trial](../../docs/connecting.md#one-container-for-each-trial) for the same purpose.

These runs cost money. We used this command for each run, with our sandbox around the agent. For level 3, we added `--levels 3`:

```bash
MODEL=claude-haiku-5-5 EFFORT=low
agent-bench run --seeds 1,2,3 --runs 1 --parallel 3 --max-cost 20 --name $MODEL-$EFFORT \
    --harness "claude-code $(claude --version | cut -d' ' -f1)" --model $MODEL --effort $EFFORT \
    --agent "python $PWD/examples/claude_code.py --model $MODEL --effort $EFFORT --setting-sources '' --strict-mcp-config --tools Bash,Edit,Read,Write"
```

To see all the tables and the reason for each failure, use this command. It is free:

```bash
agent-bench report examples/claude_models/results/*.json --failures
agent-bench report examples/claude_models/results/level-3/*.json --failures
```
