# Commands

This page lists every command of `agent-bench`, with its options and exit codes. `agent-bench COMMAND --help` prints the same information, and `agent-bench --version` prints the version.

| Command | Purpose |
| --- | --- |
| `agent-bench init [FOLDER]` | Write a folder with a script for your agent and instructions for a coding agent. The default is `benchmarks` |
| `agent-bench run` | Run an agent and save the results |
| `agent-bench report FILE...` | Compare saved results. `--failures` also lists why trials failed |
| `agent-bench list` | List the tasks |
| `agent-bench write FOLDER` | Write the tasks to a folder |
| `agent-bench grade FOLDER...` | Grade a task folder that you or an agent worked in |

## `run`

`agent-bench run` needs `--agent`, the command that starts your agent, and `--name`, the name in the report. These are the other options. The first four options and `--quick` also work with `list` and `write`.

| Option | Default | Purpose |
| --- | --- | --- |
| `--families code,plan` | all 14 | Kinds of work |
| `--conditions base,injected` | all five | Conditions |
| `--levels 1,3` | 2 | Difficulty, from 1 to 3 |
| `--seeds 1,2,3` | 1 | Each seed adds a new set of problems, which makes the result more certain |
| `--quick` | | The 14 `base` tasks at level 1, once each. It does not work with `--conditions` or `--levels` |
| `--harness "claude-code 2.1.0"` | | The harness and its version, for the report. See [comparing harnesses](connecting.md#comparing-harnesses) |
| `--model NAME` | | The model, for the report. This option does not select the model. Your `--agent` command must do that |
| `--effort low` | | How much the model thinks, for the report. This option does not change it. Your `--agent` command must do that |
| `--runs 5` | 3 | Trials per task |
| `--parallel 4` | 1 | Trials at the same time. More trials can cause rate limits, and they can change the median time |
| `--timeout 300` | 600 | Seconds per trial |
| `--max-cost 5` | | Stop at approximately 5 dollars |
| `--out FILE` | `results/NAME.json` | Where to save the results. If you set `--out`, an existing file is replaced. If you do not, the run stops before the first trial if the file exists |
| `--keep FOLDER` | | Copy the files of failed trials to `FOLDER/NAME`, in place of those of an earlier run. With `--resume`, the earlier files stay |
| `--resume` | | Only run the trials that are missing in the saved results |

## `report`

`agent-bench report` takes one or more files with saved results. [Reading Results](results.md) explains its output.

| Option | Purpose |
| --- | --- |
| `--failures` | Also list why trials failed |
| `--minimum 0.8` | The success rate that an agent needs for a rank. The default is 0.5 |

## Exit Codes

`run` exits with 0 when every trial is complete. The score does not change this. It exits with 2 if the run stopped early or if it could not test the agent.
