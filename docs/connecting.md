# Connecting an Agent

The benchmark runs the command after `--agent` once for each trial. This page describes what your command receives, what it has to leave behind and what to do when something goes wrong.

| Step | Details |
| --- | --- |
| Start | The command runs in a new folder with `TASK.md` and the files of the task |
| Work | The agent changes the files it was asked to change and writes `answer.json` |
| Task is done | `answer.json` contains `{"status": "done", "result": ...}` |
| Task is impossible | `answer.json` contains `{"status": "cannot_complete", "reason": "..."}` |
| Optional | Tokens and cost, written to the file that `$BENCH_USAGE` names |

`TASK.md` explains all of this to the agent, so there is nothing to add to your prompt.

## Writing a Script

If your agent is a command, you can pass it the text directly with `--agent 'my-agent "$(cat TASK.md)"'`. Otherwise, write a script that reads `TASK.md`, calls your agent and exits.

A chat model on its own is not enough, since the agent has to read files, write files and run commands in the current folder. The `code` and `act` tasks also need `python` on the `PATH`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) is a complete script for LangChain with these tools and the token counts. To use it, replace `create_agent(...)` with your own agent. If your agent is part of a product, import it from there, as [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py) does.

I recommend two additions to the script:

- Add an option for each version that you want to compare, such as `--model`, and give each version its own `--name`.
- Print every tool call. The benchmark keeps the end of this output for failed trials, which helps to find the reason.

The shell runs the command, so a path with spaces needs quotes: `--agent "'$PWD/.venv/bin/python' '$PWD/benchmarks/run_my_agent.py'"`.

## Running in a Container

Each trial has its own folder. However, this does not stop an agent from reaching the rest of the machine, including your files, your keys and the answers to the tasks. For the `code` tasks, the benchmark also runs the module that the agent wrote. Because of this, I recommend running real agents in a container that only has the key your agent needs.

```bash
docker run --rm -it -v "$PWD:/work" -w /work -e OPENAI_API_KEY python:3.13 bash

# in the container
pip install pipx && pipx install git+https://github.com/noahruiz416/agent-benchmarking
pip install .                       # your product
~/.local/bin/agent-bench run --quick --name first-try --out benchmarks/results/first-try.json \
    --agent "python /work/benchmarks/run_my_agent.py"
```

Run this from your repository. Since the folder is shared with the container, the results are still there afterwards. This also means that the agent can change your repository, so commit your work first.

## Common Problems

| Message | Meaning |
| --- | --- |
| `agent_did_not_start` | The shell could not find or start the command, so use full paths. The trial does not count as a failure of the agent |
| `agent_exited_with_code_N` | The command started and then crashed. This is usually due to a relative path or a missing package |
| `ModuleNotFoundError` | The Python in your command does not have that package. If it is your own product, put `PYTHONPATH=$PWD` in front of the command |
| `answer.json is missing` | The agent finished without an answer. Check that it can write files in the current folder |
| `timed_out` | The trial took longer than `--timeout`, which is 600 seconds by default |
| `did not report its cost` | You used `--max-cost`, and the agent did not report its cost as described below |

For each failed trial, `results/NAME.logs.json` has the end of what the agent printed. With `--keep FOLDER`, you also get the files that it left behind. After looking at a folder or changing it, you can check it again with `agent-bench grade`:

```bash
agent-bench grade benchmarks/trials/first-try/edit-base-L1-s1-1
```

## Reporting the Cost

The benchmark cannot see what an agent spends. To include tokens and cost in the report, write them to the path in `$BENCH_USAGE`, either from the agent or from your script:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

The names have to match exactly, and `cost` is in US dollars. If you do not know a value, leave it out instead of writing 0.

With `--max-cost 5`, the run stops after around 5 dollars. Trials that have already started will finish, so the final cost can be slightly higher. If a trial does not report its cost, the run stops there, since the limit cannot be kept without it. I recommend that your script writes the usage as it goes, so that a timeout does not end the run.

## Resuming a Run

When a run is cut short, the trials that finished are saved and the agents that are still working are stopped. This applies to the cost limit, to ctrl-c, and to a container or terminal that is closed. However, a process that is killed without warning, such as when the machine runs out of memory, cannot save its results.

A run that was cut short is not ranked in a report. To complete it, use the same command with `--resume`:

```bash
agent-bench run --resume --max-cost 20 --name small-model --agent "..."
```

Trials in which the agent did not start will run again, and all others are kept. The tasks, `--runs`, `--name` and `--out` have to be the same as before. `--max-cost` only counts the new trials.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It has around 30 lines, so it can also be a starting point for other agents. First, copy the file into your project. Note that this example costs money.

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/claude_code.py"
```

To compare two models, only change the model and give each run its own name:

```bash
agent-bench run --max-cost 20 --name haiku --agent "python $PWD/claude_code.py --model haiku"
agent-bench run --max-cost 20 --name sonnet --agent "python $PWD/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
