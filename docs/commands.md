# Commands

Every `agent-bench` command, with its options and exit codes. `agent-bench COMMAND --help` prints the same information, and `agent-bench --version` prints the version.

| Command | Purpose |
| --- | --- |
| `agent-bench init [FOLDER]` | Write a folder with a script for your agent and instructions for a coding agent. Defaults to `benchmarks` |
| `agent-bench run` | Run an agent and save the results |
| `agent-bench report FILE...` | Compare saved results. `--failures` also lists why trials failed |
| `agent-bench list` | List the tasks |
| `agent-bench write FOLDER` | Write the tasks to a folder |
| `agent-bench grade FOLDER...` | Grade a task folder that you or an agent worked in |

## `run`

`agent-bench run` needs `--agent`, the command that starts your agent, and `--name`, its name in the report. Everything else is optional. The first four options and `--quick` also work with `list` and `write`.

| Option | Default | Purpose |
| --- | --- | --- |
| `--families code,plan` | all 14 | Which kinds of work to run |
| `--conditions base,injected` | all five | Which conditions to run |
| `--levels 1,3` | 2 | Difficulty, from 1 to 3 |
| `--seeds 1,2,3` | 1 | Each seed adds a new set of problems, which makes the result more certain |
| `--quick` | | The 14 `base` tasks at level 1, once each. Doesn't work with `--conditions` or `--levels` |
| `--harness "claude-code 2.1.0"` | | The harness and its version, for the report. See [comparing harnesses](connecting.md#comparing-harnesses) |
| `--model NAME` | | The model, for the report. This only labels the run. Your `--agent` command has to select the model |
| `--effort low` | | How much the model thinks, for the report. This is also just a label. Your `--agent` command has to set it |
| `--runs 5` | 3 | Trials per task |
| `--parallel 4` | 1 | Trials at the same time. More can cause rate limits and change the median time |
| `--timeout 300` | 600 | Seconds per trial |
| `--max-cost 5` | | Stop at about 5 dollars |
| `--out FILE` | `results/NAME.json` | Where to save the results. If you set `--out`, an existing file is replaced. If you don't and the file exists, the run stops before the first trial |
| `--keep FOLDER` | | Copy the files of failed trials to `FOLDER/NAME`, replacing those of an earlier run. With `--resume`, the earlier files stay |
| `--resume` | | Only run the trials missing from the saved results |

## `report`

`agent-bench report` takes one or more files of saved results. [Reading Results](results.md) explains its output.

| Option | Purpose |
| --- | --- |
| `--failures` | Also list why trials failed |
| `--minimum 0.8` | The success rate an agent needs to be ranked. Defaults to 0.5 |

## Exit Codes

`run` exits with 0 when every trial is complete, whatever the score. It exits with 2 if the run stopped early or couldn't test the agent.
