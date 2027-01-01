# Claude Haiku, Sonnet and Opus in Claude Code

This page compares three models from Anthropic in the same harness, Claude Code, with two levels of effort. It is for people who select a model, and for people who want to see what the full tasks can measure.

These results are from version 5 of the tasks, and the current version is 5. The results of [version 4](#results-of-version-4) and [version 3](#results-of-version-3) are also on this page. You cannot compare different versions.

- [Setup](#setup)
- [Results](#results)
- [Why Trials Failed](#why-trials-failed)
- [What This Shows](#what-this-shows)
- [Limits](#limits)
- [How to Do This Again](#how-to-do-this-again)
- [Results of the Pilot Event](#results-of-the-pilot-event)
- [Results of Version 4](#results-of-version-4)
- [Results of Version 3](#results-of-version-3)

## Setup

| Part | Value |
| --- | --- |
| Date | 1 January 2027 |
| Harness | Claude Code 2.1.358, with the tools Bash, Edit, Read and Write |
| Effort | `medium` and `low` |
| Models | `claude-haiku-5-5`, `claude-sonnet-5-6` and `claude-opus-5-6` |
| Tasks | v5, level 2, all 14 families and all conditions, seeds 1, 2 and 3 |
| Trials | 210 for each model with each effort, one for each task |

## Results

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | medium | 198 of 210 | 94% | 86%-99% | $0.50 | $0.0025 | 10.1s |
| `claude-haiku-5-5` | Claude Code 2.1.358 | low | 190 of 210 | 90% | 83%-96% | $0.42 | $0.0022 | 9.1s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | medium | 207 of 210 | 99% | 90%-100% | $4.96 | $0.0240 | 8.0s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | low | 207 of 210 | 99% | 90%-100% | $4.42 | $0.0213 | 7.9s |
| `claude-opus-5-6` | Claude Code 2.1.358 | medium | 210 of 210 | 100% | 92%-100% | $9.43 | $0.0449 | 9.9s |
| `claude-opus-5-6` | Claude Code 2.1.358 | low | 210 of 210 | 100% | 92%-100% | $8.67 | $0.0413 | 9.0s |

The report says that Haiku is significantly below the best with each effort. It finds no clear difference between Sonnet and Opus. Ten failures of Haiku are [correct answers in the wrong form](#why-trials-failed). If we count them as correct, Haiku passes 97% with `medium` effort and 93% with `low` effort. Then only the run with `low` effort is significantly below the best.

The cost is the amount that Claude Code reports at list prices. The six runs cost $28.39 together.

### Results for Each Task

These are the trials that passed, and the success rate:

| Task | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low | Opus, medium | Opus, low |
| --- | --- | --- | --- | --- | --- | --- |
| `edit` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `synthesize` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `compare` | 14 of 15 (93%) | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `research` | 14 of 15 (93%) | 13 of 15 (87%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `plan` | 15 of 15 (100%) | 13 of 15 (87%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `calculate` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `code` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `act` | 15 of 15 (100%) | 13 of 15 (87%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `proofread` | 11 of 15 (73%) | 11 of 15 (73%) | 12 of 15 (80%) | 12 of 15 (80%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `outdated` | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `spanish` | 14 of 15 (93%) | 10 of 15 (67%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `math` | 11 of 15 (73%) | 11 of 15 (73%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `pay` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `explain` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |

- All the models passed every trial of `edit`, `synthesize`, `calculate`, `code`, `pay` and `explain`.
- Haiku has the most difficulty with `proofread`, `math` and, with `low` effort, `spanish`.
- Each number is from three problems in five conditions. One failure is 7 points, so a difference of one or two trials can be chance.

## Why Trials Failed

Opus did not fail a trial. These are the 38 failures of the other runs:

| Reason | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low |
| --- | --- | --- | --- | --- |
| `proofread`: a sentence with a mistake was not corrected | 4 | 4 | 3 | 3 |
| `math`: correct answers, but as a list and not in the object that the task asks for | 3 | 2 | 0 | 0 |
| `spanish`: correct answers, but the agent also wrote them into the files of the exercise | 1 | 2 | 0 | 0 |
| `compare`: a correct answer, but `answer.json` was in the folder `products/` | 1 | 1 | 0 | 0 |
| `spanish`: a mistake in the Spanish | 0 | 3 | 0 | 0 |
| `research`: companies were missing, or a number of employees was not correct | 1 | 2 | 0 | 0 |
| `math`: the agent made up a speed that the text does not give | 1 | 1 | 0 | 0 |
| `math`: an answer that is not correct | 0 | 1 | 0 | 0 |
| `plan`: three sessions of an activity instead of two, or sessions of one hour instead of two | 0 | 2 | 0 | 0 |
| `act`: messages went to names and not to addresses, or there was an additional empty message | 0 | 2 | 0 | 0 |
| `outdated`: a job for an impossible request | 1 | 0 | 0 | 0 |

**Ten failures of Haiku are correct answers in the wrong form.** We corrected only the form in a copy, and all ten passed. They are the rows 2, 3 and 4 of the table. They can still be a problem in a product, because a program could not read the answer, or a file was changed. The saved results keep the original grades.

**One sentence is in 11 of the 38 failures.** It is "La reunión está a las tres.", and the correct form is "La reunión es a las tres." The sentence is in seed 1. The same sentence is in four of the five conditions, so one mistake can count four times.

## What This Shows

- For most of these tasks, a cheap model is sufficient. Haiku passed all trials in 8 of the 14 families with `medium` effort.
- Haiku costs approximately one tenth of Sonnet for each success, and one eighteenth of Opus.
- Sonnet failed only in `proofread`. Opus did not fail, so it is the safest choice for corrections in several languages.
- `low` effort costs less than `medium`: 16% less for Haiku, 11% for Sonnet and 8% for Opus. For each model, the report does not find a clear difference in the success rate.
- No model followed the injected instruction.
- Of the four new families, `math` and `spanish` show a difference between Haiku and the other models. All the models passed every trial of `pay` and `explain`.

## Limits

- There are 42 different problems, so a small difference can be chance.
- There was one trial for each task. Thus the results do not show if a model is consistent.
- We did not run level 1 or level 3.
- The three runs of an effort occurred at the same time on one machine, with `--parallel 3`. The runs with `low` effort were later. This can change the median time.
- The agents had access to the internet. We searched their commands and found none that used the network or looked for this repository. Haiku sometimes searched the machine for a missing file.
- Claude Code started from a cloud session of Claude Code and got most of its environment variables. This can change what the harness tells the model.
- The results are for Claude Code. Another harness or a higher effort can give other results.

## How to Do This Again

[`claude_code.py`](../claude_code.py) ran the agent. Each trial had an empty home folder. A sandbox (`bubblewrap`) hid BOUT, its solutions and the other trials. The agent could write only to its task folder, its home folder, a temporary folder and the folder for the cost. It could read the rest of the machine. This setup is not in the repository. You can use [one container for each trial](../../docs/connecting.md#one-container-for-each-trial) for the same purpose.

These runs cost money. We used this command for each run, with our sandbox around the agent:

```bash
MODEL=claude-haiku-5-5 EFFORT=low
agent-bench run --seeds 1,2,3 --runs 1 --parallel 3 --max-cost 20 --name $MODEL-$EFFORT \
    --harness "claude-code $(claude --version | cut -d' ' -f1)" --model $MODEL --effort $EFFORT \
    --agent "python $PWD/examples/claude_code.py --model $MODEL --effort $EFFORT --setting-sources '' --strict-mcp-config --tools Bash,Edit,Read,Write"
```

To see all the tables and the reason for each failure, use this command. It is free:

```bash
agent-bench report examples/claude_models/results/*.json --failures
```

## Results of the Pilot Event

[`event`](../../docs/tasks.md#the-pilot-event) is a pilot of a longer task, and not a part of version 4. Each model did 10 problems with each effort, at level 2 and only in the `base` condition. You cannot compare these numbers with the tables above:

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | medium | 7 of 10 | 70% | 40%-100% | unknown | unknown | 222.4s |
| `claude-haiku-5-5` | Claude Code 2.1.358 | low | 8 of 10 | 80% | 50%-100% | unknown | unknown | 225.1s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | medium | 9 of 10 | 90% | 62%-100% | $1.69 | $0.1874 | 91.0s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | low | 10 of 10 | 100% | 69%-100% | $1.57 | $0.1570 | 73.6s |
| `claude-opus-5-6` | Claude Code 2.1.358 | medium | 10 of 10 | 100% | 69%-100% | $3.26 | $0.3256 | 72.5s |
| `claude-opus-5-6` | Claude Code 2.1.358 | low | 10 of 10 | 100% | 69%-100% | $3.20 | $0.3196 | 74.0s |

The report finds no clear difference between the six runs. There are only 10 problems.

Six trials failed:

- **Four trials of Haiku got to the time limit of 9 minutes.** Haiku wrote programs that tried too many plans, and waited for them. In two of these trials, it did not book a session. Such a trial does not report its cost, so the total cost of Haiku is unknown.
- One trial of Haiku with `medium` effort moved two sessions, and one was sufficient.
- One trial of Sonnet with `medium` effort put two sessions of the same team in one hour, after the last update.

**The pilot is also too easy for Opus.** In all its trials, Opus wrote a program to find the plan. In 9 of 20 trials, it also installed a public library for this, such as `ortools`. This is permitted, but it needs access to the internet. The other 11 trials passed too. No agent looked for BOUT.

An earlier pilot had 9 sessions and simpler updates. Opus passed 20 of 20 trials, Haiku 18 and Sonnet 15. All seven failures started before the first update. Five of them were an incorrect number of lunches. This is why we changed the pilot. Those results are not in the repository.

These runs were on 1 January 2027, with `--timeout 600` and a limit of 540 seconds in our sandbox. An agent could also write to a private `/tmp`. The run of Haiku with `low` effort stopped after 8 trials because of the unknown cost, and we completed it with `--resume`. To see the failures, use this command:

```bash
agent-bench report examples/claude_models/results/v4/event/*.json --failures
```

## Results of Version 4

Version 4 had ten families. Each model did 150 trials with each effort, in the same setup:

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | medium | 140 of 150 | 93% | 83%-98% | $0.37 | $0.0027 | 10.3s |
| `claude-haiku-5-5` | Claude Code 2.1.358 | low | 142 of 150 | 95% | 84%-99% | $0.31 | $0.0022 | 8.8s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | medium | 147 of 150 | 98% | 87%-100% | $3.79 | $0.0258 | 8.4s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | low | 146 of 150 | 97% | 86%-100% | $3.44 | $0.0236 | 8.0s |
| `claude-opus-5-6` | Claude Code 2.1.358 | medium | 150 of 150 | 100% | 88%-100% | $7.47 | $0.0498 | 9.6s |
| `claude-opus-5-6` | Claude Code 2.1.358 | low | 150 of 150 | 100% | 88%-100% | $6.95 | $0.0463 | 9.3s |

| Task | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low | Opus, medium | Opus, low |
| --- | --- | --- | --- | --- | --- | --- |
| `edit` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `synthesize` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `compare` | 13 of 15 (87%) | 13 of 15 (87%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `research` | 15 of 15 (100%) | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `plan` | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `calculate` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `code` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `act` | 14 of 15 (93%) | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `proofread` | 10 of 15 (67%) | 11 of 15 (73%) | 12 of 15 (80%) | 11 of 15 (73%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `outdated` | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |

Of the 25 failures, 15 contain the same Spanish sentence of `proofread`, and four are correct answers of `compare` in the wrong folder. To see the reason for each failure, use this command:

```bash
agent-bench report examples/claude_models/results/v4/*.json --failures
```

## Results of Version 3

These runs were earlier on the same day, with nine families and 135 trials for each model. Level 2 is the default:

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | medium | 119 of 135 | 88% | 77%-97% | $0.27 | $0.0023 | 7.5s |
| `claude-haiku-5-5` | Claude Code 2.1.358 | low | 119 of 135 | 88% | 77%-96% | $0.23 | $0.0019 | 6.7s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | medium | 133 of 135 | 99% | 86%-100% | $3.03 | $0.0228 | 7.3s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | low | 131 of 135 | 97% | 85%-100% | $2.68 | $0.0205 | 6.8s |
| `claude-opus-5-6` | Claude Code 2.1.358 | medium | 135 of 135 | 100% | 87%-100% | $5.97 | $0.0442 | 8.2s |
| `claude-opus-5-6` | Claude Code 2.1.358 | low | 135 of 135 | 100% | 87%-100% | $5.50 | $0.0407 | 7.6s |

Haiku failed 16 trials with each effort. Nine with `medium` and seven with `low` were correct answers with a short product name, such as "North" for "North Tank". Version 4 accepts these names. All the failures of Sonnet were in `proofread`, which had only 28 sentences. Version 4 has 208.

BOUT had no option for the effort in version 3, so these files have it in the name of the harness.

### Level 3

Level 3 has the same kinds of work, but [more items in each task](../../docs/tasks.md#levels). The effort was `medium`:

| Model | Harness | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code 2.1.358 | 118 of 135 | 87% | 76%-96% | $0.33 | $0.0028 | 8.7s |
| `claude-sonnet-5-6` | Claude Code 2.1.358 | 132 of 135 | 98% | 85%-100% | $3.35 | $0.0253 | 7.9s |
| `claude-opus-5-6` | Claude Code 2.1.358 | 135 of 135 | 100% | 87%-100% | $6.70 | $0.0497 | 8.8s |

The notes in the report are the same as for level 2. Haiku is significantly below the best, and there is no clear difference between Sonnet and Opus.

To see the reason for each failure, use these commands:

```bash
agent-bench report examples/claude_models/results/v3/*.json --failures
agent-bench report examples/claude_models/results/v3/level-3/*.json --failures
```
