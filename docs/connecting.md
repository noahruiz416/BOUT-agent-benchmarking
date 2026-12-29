# Connecting an Agent

The benchmark runs the command after `--agent` one time for each trial:

| Step | Details |
| --- | --- |
| Start | The command runs in a new folder with `TASK.md` and the files of the task |
| Work | The agent changes the files it was asked to change and writes `answer.json` |
| Task is done | `answer.json` contains `{"status": "done", "result": ...}` |
| Task is impossible | `answer.json` contains `{"status": "cannot_complete", "reason": "..."}` |
| Optional | Tokens and cost, written to the file that `$BENCH_USAGE` names |

`TASK.md` explains all of this to the agent, so you do not have to change your prompt.

## Writing a Script

If your agent is a command, give it the text directly with `--agent 'my-agent "$(cat TASK.md)"'`. If it is not, write a script that reads `TASK.md`, calls your agent and exits.

The agent must read files, write files and run commands in the current folder. A chat model without tools cannot do this. For the `code` and `act` tasks, `python` must also be on the `PATH`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) is a complete script for LangChain. It has these tools and the token counts. To use it, replace `create_agent(...)` with your own agent. If your agent is part of a product, import it from there. For an example, see [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py).

I recommend that you add two things to the script:

- An option for each version that you want to compare, such as `--model`. Give each version its own `--name`.
- A line that prints every tool call. For failed trials, the benchmark keeps the end of this output, so that you can find why the agent failed.

The shell runs the command, so a path with spaces must have quotes: `--agent "'$PWD/.venv/bin/python' '$PWD/benchmarks/run_my_agent.py'"`.

## Running in a Container

I recommend that you run real agents in a container. Put only the key that your agent uses in the container. There are two reasons for this:

- Each trial has its own folder, but the agent can still access the rest of the machine. This includes your files, your keys and the answers to the tasks.
- For the `code` tasks, the benchmark runs the module that the agent wrote.

Commit your work first, because the agent can change your repository. Then run these commands from your repository:

```bash
docker run --rm -it -v "$PWD:/work" -w /work -e OPENAI_API_KEY python:3.13 bash

# in the container
pip install pipx && pipx install git+https://github.com/noahruiz416/agent-benchmarking
pip install .                       # your product
~/.local/bin/agent-bench run --quick --name first-try --out benchmarks/results/first-try.json \
    --agent "python /work/benchmarks/run_my_agent.py"
```

The container shares the folder with your machine, so the results are still there when the container stops.

## Common Problems

| Message | Meaning |
| --- | --- |
| `agent_did_not_start` | The shell did not find or start the command. Use full paths. The trial does not count as a failure of the agent |
| `agent_exited_with_code_N` | The command started and then crashed. The usual cause is a relative path or a missing package |
| `ModuleNotFoundError` | The Python in your command does not have that package. If it is your own product, put `PYTHONPATH=$PWD` in front of the command |
| `answer.json is missing` | The agent finished without an answer. Check that it can write files in the current folder |
| `timed_out` | The trial took longer than `--timeout`, which is 600 seconds by default |
| `did not report its cost` | You used `--max-cost`, and the agent did not report its cost as described below |

For each failed trial, `results/NAME.logs.json` has the end of the output of the agent. If you use `--keep FOLDER`, you also get the files that the agent wrote. You can examine or change these files. Then check the folder again with `agent-bench grade`:

```bash
agent-bench grade benchmarks/trials/first-try/edit-base-L1-s1-1
```

## Reporting the Cost

The benchmark cannot see how much an agent costs. To show tokens and cost in the report, write them to the path in `$BENCH_USAGE`. The agent or your script can do this:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

Use exactly these names. `cost` is in US dollars. If you do not know a value, do not include it. Do not write 0.

With `--max-cost 5`, the run stops at approximately 5 dollars. Trials that already started continue to the end, so the final cost can be slightly higher.

If a trial does not report its cost, the run stops, because the tool cannot apply the limit. I recommend that your script writes the usage during its work. Then a timeout does not stop the run.

## Resuming a Run

When a run stops early, the tool saves the completed trials and stops the agents that still work. This occurs in these situations:

- The run gets to the cost limit.
- You press ctrl-c.
- The container or the terminal closes.

If the system stops the process without a warning, the tool cannot save the results. This can occur when the machine has no more memory.

A report does not rank a run that stopped early. To complete the run, use the same command with `--resume`:

```bash
agent-bench run --resume --max-cost 20 --name small-model --agent "..."
```

The tool runs the trials again in which the agent did not start. It keeps all other trials. The tasks, `--runs`, `--name` and `--out` must be the same as before. `--max-cost` counts only the new trials.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It has approximately 30 lines, so you can also use it as a start for other agents.

This example costs money. Copy the file into your project and run this command:

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/claude_code.py"
```

To see the effect of the model, change only the model and give each run its own name:

```bash
agent-bench run --max-cost 20 --name haiku --agent "python $PWD/claude_code.py --model haiku"
agent-bench run --max-cost 20 --name sonnet --agent "python $PWD/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
