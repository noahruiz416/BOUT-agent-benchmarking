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

### How the Two Harnesses Differ

| Part | Claude Code (`examples/claude_models`) | Antigravity CLI (`examples/google_models`) |
| --- | --- | --- |
| Tasks and grading | v5, level 2, seeds 1, 2 and 3 (210 trials) | Same 210 trials |
| Harness runtime | Single-shot CLI in a cloud session | Fresh Linux Docker container with an embedded language server (`--no-server`) |
| Tools exposed | Restricted to four tools (`Bash`, `Edit`, `Read`, `Write`) | Full default toolset (~60 tools in the prompt; only four file and shell tools ran) |
| Isolation | Linux `bubblewrap` sandbox (empty home) | Fresh `docker run --rm` container for each trial on macOS (OrbStack) |
| Cost source | Reported by Claude Code at list prices | Calculated from `agy` tokens and official Gemini API list prices |

These harness differences change the baseline cost and speed before the model solves a task:

- **Tool schema overhead**: Claude Code restricted the prompt to four tools (`--tools Bash,Edit,Read,Write --setting-sources '' --strict-mcp-config`). That kept median input tokens at 21,600 to 22,600 per trial for Opus and Sonnet (5.0M to 5.5M total). `agy` sent its full default toolset on every turn, including browser, subagent, workflow and MCP schemas. That pushed median input tokens to 50,400 to 65,700 per trial (10.3M to 14.4M total), even though 61% to 67% of input tokens hit the prompt cache.
- **Startup overhead**: Claude Code ran directly on the host in `bubblewrap`. Each `agy` trial booted a new Docker container and started an embedded language server before turn 1. That added startup time to every short trial.

### How Effort and Models Scale Differently

Effort labels (`low` and `medium`) do not represent a shared token budget across providers or models. Moving from `low` to `medium` had a very different effect in each family on these short tasks:

| Model | Harness | Input (`low` to `medium`) | Output (`low` to `medium`) | Cost (`low` to `medium`) | Median time (`low` to `medium`) |
| --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | Claude Code | 6.60M to 7.30M (+11%) | 411k to 493k (+20%) | $0.42 to $0.50 (+19%) | 9.1s to 10.1s (+11%) |
| `claude-sonnet-5-6` | Claude Code | 5.35M to 5.47M (+2%) | 181k to 198k (+9%) | $4.42 to $4.96 (+12%) | 7.9s to 8.0s (+1%) |
| `claude-opus-5-6` | Claude Code | 4.96M to 5.06M (+2%) | 166k to 176k (+6%) | $8.67 to $9.43 (+9%) | 9.0s to 9.9s (+10%) |
| `gemini-helium` | agy 1.6.7 | 10.27M to 12.31M (+20%, 209 active) | 305k to 483k (+58%) | $8.83 to $10.76 (+22%, 209 active) | 11.8s to 15.8s (+34%) |
| `gemini-4-neon` | agy 1.6.7 | 10.43M to 14.41M (+38%) | 381k to 647k (+70%) | $18.88 to $25.35 (+34%) | 23.5s to 34.3s (+46%) |

- **Claude Opus and Sonnet barely changed with effort**: On these short tasks, raising effort from `low` to `medium` added only 2% input tokens and 6% to 9% output tokens. Success rate stayed at 100% for Opus and 99% for Sonnet.
- **Gemini expanded both thinking and tool loops**: Raising effort from `low` to `medium` increased thinking tokens by 75% in Helium (165k to 289k) and by 83% in Neon (256k to 467k). Thinking tokens made up 54% to 60% of Helium output and 67% to 72% of Neon output. Higher effort also increased average tool calls per trial from 4.24 to 5.64 in Helium (+33%) and from 4.24 to 6.27 in Neon (+48%). More tool turns multiplied input tokens too.
- **Small vs frontier models behave differently within each family**: Within Claude, Haiku (`low`) used 2.5 times as many output tokens as Opus (`low`, 411k vs 166k) and 33% more input tokens because it took more steps and retries. Haiku still cost 20 times less because its per-token price is much lower. Within Google, Helium (`low`) and Neon (`low`) averaged the exact same 4.24 tool calls per trial and nearly identical input tokens (10.27M vs 10.43M). Neon (`low`) cost more because its API rate is double Helium and it generated 55% more thinking tokens.
- **Accuracy vs total cost**: `gemini-helium` (`low`), `gemini-4-neon` (`low` and `medium`) and `claude-opus-5-6` (`low` and `medium`) all passed 210 of 210 trials (100%). `gemini-helium` (`medium`) passed 209 of 210 trials (1 startup error), and `claude-sonnet-5-6` passed 207 of 210 trials (99%, missing three `proofread` trials). Even though `gemini-helium` has a lower per-token list price than `claude-opus-5-6`, `agy`'s larger input context and higher output token count made `gemini-helium` (`low`, $0.0421 per success) cost nearly the same as `claude-opus-5-6` (`low`, $0.0413). `claude-sonnet-5-6` cost about half as much ($0.0213 to $0.0240), and `claude-haiku-5-5` cost $0.0022 to $0.0025 with a 90% to 94% success rate.

To compare models without harness differences, run both models in the same harness with the same tools. See [Comparing Harnesses](../../docs/connecting.md#comparing-harnesses). The [OpenAI models](../openai_models/README.md) also did version 5, in Codex CLI. You can view all 13 runs together with this command:

```bash
agent-bench report examples/{claude,google,openai}_models/results/*.json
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
