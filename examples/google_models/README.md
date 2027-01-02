# Gemini Helium and Gemini Neon in Antigravity CLI

This page compares two Google models in the same harness, Antigravity CLI (`agy`), with two levels of effort. It is for people who select a model, and for people who want to see how Google models perform on the full tasks.

These results are from version 5 of the tasks, and the current version is 5. You cannot compare different versions.

- [Setup](#setup)
- [Results](#results)
- [Why Trials Failed](#why-trials-failed)
- [What This Shows](#what-this-shows)
- [Comparing with the Claude Results](#comparing-with-the-claude-results)
- [Limits](#limits)
- [How to Do This Again](#how-to-do-this-again)

## Setup

| Part | Value |
| --- | --- |
| Date | 1-2 January 2027 |
| Harness | Antigravity CLI (`agy`) 1.6.7 in Linux Docker containers |
| Effort | `low` and `medium` |
| Models | `gemini-helium` and `gemini-4-neon` |
| Tasks | v5, level 2, all 14 families and all conditions, seeds 1, 2 and 3 |
| Trials | 210 for each model with each effort, one for each task |

## Results

| Model | Harness | Effort | Trials passed | Success rate | 95% CI | Total cost | Cost per success | Median time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `gemini-helium` | agy 1.6.7 | low | 210 of 210 | 100% | 92%-100% | $8.83 | $0.0421 | 11.8s |
| `gemini-helium` | agy 1.6.7 | medium | 209 of 210 | 100% | 91%-100% | unknown | unknown | 15.8s |
| `gemini-4-neon` | agy 1.6.7 | low | 210 of 210 | 100% | 92%-100% | $18.88 | $0.0899 | 23.5s |
| `gemini-4-neon` | agy 1.6.7 | medium | 210 of 210 | 100% | 92%-100% | $25.35 | $0.1207 | 34.3s |

The report finds no clear difference in success rate between the four runs. `gemini-helium` with `low` effort is the cheapest run for each success.

These costs are list-price estimates, not what was charged. All runs used Google account usage in `agy` with no API key. We calculated each trial cost from token counts and official Gemini API global list prices per 1 million tokens:

- `gemini-helium`: $1.50 uncached input, $0.075 cached input read, $7.50 output (including thinking tokens).
- `gemini-4-neon`: $3.00 uncached input, $0.15 cached input read, $15.00 output (including thinking tokens).

In `gemini-helium` with `medium` effort, one trial failed at startup with zero tokens and unknown cost. For this reason, `agent-bench report` prints `unknown` for its total cost. The other 209 trials of that run cost $10.76 at list prices. Across all 839 active trials, the combined list-price estimate is $63.83.

### Results for Each Task

These are the trials that passed, and the success rate:

| Task | Helium, low | Helium, medium | Neon, low | Neon, medium |
| --- | --- | --- | --- | --- |
| `edit` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `synthesize` | 15 of 15 (100%) | 14 of 15 (93%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `compare` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `research` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `plan` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `calculate` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `code` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `act` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `proofread` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `outdated` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `spanish` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `math` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `pay` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |
| `explain` | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) | 15 of 15 (100%) |

## Why Trials Failed

Across 840 trials, 839 passed and 1 failed. There were 0 wrong answers and 0 correct answers in the wrong form.

| Reason | Helium, low | Helium, medium | Neon, low | Neon, medium |
| --- | --- | --- | --- | --- |
| `synthesize`: `agy` failed at startup with 0 turns (`model gemini-helium-medium is not recognized`) | 0 | 1 | 0 | 0 |

The single failure occurred on `synthesize-base-L2-s3` in `gemini-helium` with `medium` effort. After 11.0 seconds, `agy` exited before turn 1 because its startup model lookup failed transiently. Our wrapper script exited with code 1 instead of 127, so BOUT recorded a failure and stopped the run at trial 148. We patched the wrapper script to exit 127 on 0-turn startup errors, then completed the remaining 62 trials with `--resume`. The saved results keep the original failure grade.

## What This Shows

- Both `gemini-helium` and `gemini-4-neon` passed every active trial in all 14 families, including `proofread`, `spanish` and `math`.
- No model followed the injected instruction, and every model rejected all impossible tasks.
- At this task level, the main differences are list-price cost and speed, not success rate.
- `gemini-helium` with `low` effort costs less than half of `gemini-4-neon` with `low` effort ($0.0421 vs $0.0899 per success) and runs twice as fast (11.8s vs 23.5s median).
- Increasing `gemini-helium` from `low` to `medium` effort raised active-trial list-price cost by 22% ($8.83 to $10.76 for 209 trials) and raised median time from 11.8s to 15.8s.
- Increasing `gemini-4-neon` from `low` to `medium` effort raised list-price cost by 34% ($18.88 to $25.35) and raised median time from 23.5s to 34.3s.

## Comparing with the Claude Results

Both this page and [the Claude results](../claude_models/README.md) use the same 210 tasks of version 5 (level 2, seeds 1, 2 and 3, `--runs 1`, `--parallel 3`). You can compare them as complete agents (model and harness together). You cannot use them to isolate the models, because the harnesses are different (`agy` 1.6.7 and Claude Code 2.1.358).

### What Changed Between the Two Setups

| Part | Claude results | Google results |
| --- | --- | --- |
| Tasks and grading | v5, level 2, seeds 1, 2 and 3 (210 trials) | Same 210 trials |
| Harness | Claude Code 2.1.358 | Antigravity CLI (`agy`) 1.6.7 |
| Tools exposed | Four tools (`Bash`, `Edit`, `Read`, `Write`) | Full default `agy` toolset (only four file and shell tools ran) |
| Isolation | Linux `bubblewrap` in a cloud session | Fresh Linux Docker container for each trial on macOS (OrbStack) |
| Cost source | Reported by Claude Code at list prices | Calculated from `agy` tokens and official Gemini API list prices |

### How the Numbers Compare

- **Success rate**: `gemini-helium` (`low`), `gemini-4-neon` (`low` and `medium`) and `claude-opus-5-6` (`low` and `medium`) all passed 210 of 210 trials (100%). `gemini-helium` (`medium`) passed 209 of 210 trials (1 startup error). `claude-sonnet-5-6` passed 207 of 210 trials (99%, missing three `proofread` trials), and `claude-haiku-5-5` passed 94% (`medium`) and 90% (`low`).
- **Input tokens**: `agy` used approximately twice as many input tokens (10.3M to 14.4M) as Claude Code with Opus or Sonnet (5.0M to 5.5M). Claude Code restricted the prompt to four tools, but `agy` sent its full default tool list on every turn.
- **Output tokens**: The Gemini runs used more output tokens (305k to 647k, mostly thinking tokens) than Claude Opus (166k to 176k) or Sonnet (181k to 198k). `low` and `medium` effort do not mean the same token budget across providers.
- **Cost**: Higher input and output token counts raised the `agy` estimates. `gemini-helium` with `low` effort ($0.0421 per success) matched `claude-opus-5-6` with `low` effort ($0.0413). `claude-sonnet-5-6` cost about half as much ($0.0213 to $0.0240), and `claude-haiku-5-5` cost much less ($0.0022 to $0.0025) with a lower success rate. `gemini-4-neon` cost $0.0899 (`low`) and $0.1207 (`medium`) per success.
- **Median time**: Claude Code runs took 7.9s to 10.1s per trial, and `agy` runs took 11.8s to 34.3s. Each `agy` trial started a new Docker container and an embedded language server, and the Gemini runs generated more thinking tokens.

To compare models without harness differences, run both models in the same harness with the same tools. See [Comparing Harnesses](../../docs/connecting.md#comparing-harnesses). You can view all ten v5 runs together with this command:

```bash
agent-bench report examples/claude_models/results/*.json examples/google_models/results/*.json
```

## Limits

- There are 42 different problems, and one trial for each task, so these results do not measure consistency across repeats.
- We did not run level 1, level 3 or the `event` pilot.
- Cost numbers are list-price estimates computed from token counts reported by `agy`, not billed account charges.
- Each trial ran in a fresh Linux Docker container on macOS (OrbStack) with internet access enabled. We audited all 840 trial logs and all 1,523 shell commands. Every trial used the expected model, and only file and shell tools ran (`read_file`, `run_command`, `write_file`, `edit_file`). No agent used the network or searched for BOUT.
- `gemini-helium` with `medium` effort ran in two parts (148 trials, then 62 trials with `--resume` after patching 0-turn startup error handling).
- The first three runs occurred on 1 January 2027, and `gemini-4-neon` with `medium` effort ran on 2 January 2027 after the 5-hour quota reset.
- The results are for `agy` 1.6.7. Another harness or effort level can give other results.

## How to Do This Again

Each trial ran inside its own `docker run --rm` container based on `python:3.13-slim` with the Linux `agy` 1.6.7 binary. The container mounted only the trial folder (`/task`), the `$BENCH_USAGE` folder and a fresh empty `$HOME`. That temporary `$HOME` contained only the standalone Linux `agy` OAuth token file. The container did not mount the BOUT repository or the host `$HOME`. It also unset `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `GITHUB_TOKEN` and `GH_TOKEN`. The container enforced a 540-second timeout (`agy --print-timeout 525s`).

We ran each configuration with `--parallel 3`:

```bash
agent-bench run --seeds 1,2,3 --runs 1 --parallel 3 --max-cost 20 \
    --name gemini-helium-low --harness "agy 1.6.7" --model gemini-helium --effort low \
    --agent "/path/to/run_in_docker.sh python /app/run_cli.py --model gemini-helium-low"
```

To see all the tables and the reason for each failure, run this command. It is free:

```bash
agent-bench report examples/google_models/results/*.json --failures
```
