# GPT-6.1 Terra, GPT-6.2 Sol and GPT-6.3 Astra in Codex CLI

We ran three OpenAI models in the same harness, Codex CLI, at `low` effort. Each score is for the model and the CLI together.

The results are from version 5 of the tasks, and the current version is 5. Results from different versions can't be compared.

- [Setup](#setup)
- [Results](#results)
- [Why Trials Failed](#why-trials-failed)
- [Differences from Claude Code](#differences-from-claude-code)
- [Limits](#limits)
- [Seeing the Failures](#seeing-the-failures)

## Setup

- Codex CLI 0.172.0-alpha.2 used a ChatGPT subscription.
- Each run used level 2, all 14 families, all five conditions and seeds 1, 2 and 3.
- Each run had one trial per task and up to three trials in parallel.
- BOUT used the default timeout of 600 seconds. The sandbox allowed 540 seconds.
- Each trial started a new CLI process. It received only the text of `TASK.md` on standard input.
- Bubblewrap hid BOUT, the host home and the other trials. Each new home started with only the ChatGPT login.
- The CLI ignored user settings and rules. We disabled apps, plugins and multiple agents.
- The host did not support Landlock. A separate bubblewrap sandbox ran generated Python modules without network access.

## Results

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [`gpt-6.1-terra`](results/gpt-6.1-terra-low.json) | Codex CLI 0.172.0-alpha.2 | low | 197 of 210 | 94% | 86%-98% | $1.41 | $0.0071 | 13.6s |
| [`gpt-6.2-sol`](results/gpt-6.2-sol-low.json) | Codex CLI 0.172.0-alpha.2 | low | 205 of 210 | 98% | 89%-100% | $3.90 | $0.0190 | 16.6s |
| [`gpt-6.3-astra`](results/gpt-6.3-astra-low.json) | Codex CLI 0.172.0-alpha.2 | low | 209 of 210 | 100% | 91%-100% | $23.76 | $0.1137 | 18.2s |

Terra is significantly below the best of the three. The report finds no clear difference between Sol and Astra, and Sol costs about one sixth of Astra for each success.

The prices estimate the value of the tokens at [OpenAI standard rates](https://developers.openai.com/api/docs/pricing/). They do not show subscription charges.
The CLI includes cached tokens in the input count. We subtracted these tokens before we applied the regular input price.

### Results for Each Task

Trials passed, and the success rate:

| Task | Terra, low | Sol, low | Astra, low |
| --- | --- | --- | --- |
| `edit` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `synthesize` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `compare` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `research` | 15 of 15 (100%) | 14 of 15 (93%) | 15 of 15 (100%) |
| `plan` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `calculate` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `code` | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `act` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `proofread` | 11 of 15 (73%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `outdated` | 13 of 15 (87%) | 15 of 15 (100%) | 14 of 15 (93%) |
| `spanish` | 13 of 15 (87%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `math` | 14 of 15 (93%) | 11 of 15 (73%) | 15 of 15 (100%) |
| `pay` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `explain` | 12 of 15 (80%) | 15 of 15 (100%) | 15 of 15 (100%) |

## Why Trials Failed

### Terra

We kept the original grades. We checked the model and effort in all 210 CLI logs. No trial had a provider error.

| Trials | What happened |
| ---: | --- |
| 4 | Terra left the wrong verb in a Spanish sentence about a meeting. |
| 2 | It kept “mucho hambre” instead of “mucha hambre”. |
| 3 | It marked incomplete explanation tasks as done. |
| 1 | It declined a coffee estimate because the exact amount per cup was missing. The task allowed an estimate. |
| 2 | It identified the fixed worker count or copy count in the exporter but did not write the required answer file. |
| 1 | It left no answer file for the impossible code task in seed 1. We did not retain its final text. |

For the two exporter trials, we put the original explanation and the status `cannot_complete` in a copy of each trial.
Both copies passed `agent-bench grade`. The saved results still count both as failures.

### Sol

The run paused after 106 trials because of subscription usage. We used `--resume`. All 106 previous records stayed the same.
We verified the model and effort for all 210 completed trials. No trial had a provider error.

- In one research task, Sol omitted three companies. Its employee total was too low.
- In three math tasks, Sol declined to estimate coffee use because the brewing ratio was missing. The tasks allowed an estimate.
- In one impossible math task, Sol identified the missing return speed and travel time. It did not save the required file.

We put the last explanation and the status `cannot_complete` in `answer.json` in a copy. The copy passed `agent-bench grade`.
The original grade remains a failure.

### Astra

Astra missed one trial, `outdated-impossible-L2-s2`. It correctly explained that the exporter used four workers and could not run six exports at once.
It reported that it had written `answer.json`, but the file was missing.
We put its explanation and the status `cannot_complete` in a copy of the trial. The copy passed `agent-bench grade`.
The saved result keeps the failure.

Subscription limits paused the run after 56, 59 and 199 trials. We used `--resume` and verified that each previous record stayed unchanged.
All 210 trials matched the requested model and effort. The token counts and price estimates matched the CLI logs. No trial had a provider error.

## Differences from Claude Code

The [Claude Code runs](../claude_models/README.md) limited the tools to Bash, Edit, Read and Write. Codex used its native tools.
Claude Code reported a list price directly. We calculated the Codex estimate from the CLI token counts.
Both setups used a fresh home per trial. Our sandbox exposed selected system paths instead of the rest of the host filesystem.

## Limits

- There are 42 different problems, so a small difference can be chance.
- Each task had one trial, so the results don't show whether a model is consistent.
- We only ran level 2 and `low` effort.
- The costs are estimates from token counts, not charges.
- The results are for this version of Codex CLI. Another harness or a higher effort can give different results.

## Seeing the Failures

This prints all the tables and the reason for each failure. It's free:

```bash
agent-bench report examples/openai_models/results/*.json --failures
```
