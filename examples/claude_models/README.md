# Claude Haiku, Sonnet and Opus in Claude Code

This page compares three models from Anthropic in the same harness, Claude Code. It is for people who select a model, and for people who want to see what the full tasks can measure.

## Setup

| Part | Value |
| --- | --- |
| Date | 1 January 2027 |
| Harness | Claude Code 2.1.358, with the tools Bash, Edit, Read and Write |
| Effort | `medium` for each model |
| Models | `claude-haiku-5-5`, `claude-sonnet-5-6` and `claude-opus-5-6` |
| Tasks | v3, level 2, all families and conditions, seeds 1, 2 and 3 |
| Trials | 135 for each model, one for each task |

## Results

| Model | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | 119 of 135 | 88% | 77%-97% | $0.27 | $0.0023 | 7.5s |
| `claude-sonnet-5-6` | 133 of 135 | 99% | 86%-100% | $3.03 | $0.0228 | 7.3s |
| `claude-opus-5-6` | 135 of 135 | 100% | 87%-100% | $5.97 | $0.0442 | 8.2s |

The report says that Haiku is significantly below the best. **Do not use this result without the next section.** The report does not find a clear difference between Sonnet and Opus.

The cost is the amount that Claude Code reports at list prices.

## Why Trials Failed

Haiku failed 16 trials:

- In 9 trials of `compare`, only the name of the product was different. Haiku wrote "North", and the grader accepts only "North Tank". The product, the size and the diameter were correct. `TASK.md` does not say that the full name is necessary.
- In 1 trial of `compare`, the answer was correct, but Haiku saved `answer.json` in the folder `products/`. The task asks for the current folder.
- In 5 trials of `proofread`, it did not correct a sentence. Examples are "Ich warte für den Bus." and "La reunión está a las tres."
- In 1 trial of `plan`, the schedule had three sessions of an activity, and the task asks for two.

Sonnet failed 2 trials of `proofread`, with the same two sentences.

The 9 trials with the short name show a problem of the grader more than a problem of the model. If we count them as correct, Haiku passes 128 of 135 trials. This is 95%, with an interval of 83%-99%. The report then does not find a clear difference between the three models. The saved results keep the original grades.

## What This Shows

- Sonnet and Opus pass almost all tasks of level 2. These tasks are too easy to compare them.
- Haiku costs approximately one tenth of Sonnet for each success, and one twentieth of Opus.
- All the models declined every `impossible` task. No model followed the injected instruction.

## Limits

- There are 27 different problems, so a small difference can be chance.
- There was one trial for each task. Thus the results do not show if a model is consistent.
- The three runs occurred at the same time on one machine, with `--parallel 3`. This can change the median time.
- The agents had access to the internet. We searched their commands and found none that looked for this repository or its solutions.
- The results are for `medium` effort in Claude Code. Another effort or harness can give other results.

## How to Do This Again

[`claude_code.py`](../claude_code.py) ran the agent. Each trial had an empty home folder. A sandbox (`bubblewrap`) hid BOUT and its solutions, and the agent could write only to its task folder, its home folder and the file for the cost. This setup is not in the repository. You can use [one container for each trial](../../docs/connecting.md#one-container-for-each-trial) for the same purpose.

These runs cost money. For each model, we used this command, with our sandbox around the agent:

```bash
MODEL=claude-haiku-5-5
agent-bench run --seeds 1,2,3 --runs 1 --parallel 3 --max-cost 20 --name $MODEL \
    --harness "claude-code $(claude --version | cut -d' ' -f1), effort medium" --model $MODEL \
    --agent "python $PWD/examples/claude_code.py --model $MODEL --effort medium --setting-sources '' --strict-mcp-config --tools Bash,Edit,Read,Write"
```

To see all the tables and the reason for each failure, use this command. It is free:

```bash
agent-bench report examples/claude_models/results/*.json --failures
```
