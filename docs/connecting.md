# Connecting an Agent

The benchmark runs the command after `--agent` once per trial. `TASK.md` tells the agent what to do, so there is nothing to add to its prompt.

| | |
| --- | --- |
| It gets | A new folder with `TASK.md` and the files of the task |
| It leaves | The files it was asked to change, and `answer.json` |
| When it is done | `{"status": "done", "result": ...}` |
| When the task is impossible | `{"status": "cannot_complete", "reason": "..."}` |
| Optional | Its tokens and cost, in the file that `$BENCH_USAGE` names |

If your agent is a command, hand it the text with `--agent 'my-agent "$(cat TASK.md)"'`. For everything else, write a script.

## A Script

The script reads `TASK.md`, calls your agent and exits. The agent needs more than a chat model: it has to read files, write files and run commands in the current folder. The `code` and `act` tasks use `python`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) is a complete one for LangChain, with these tools and the token counts. Replace `create_agent(...)` in it with your own agent. If yours is part of a product, import it from there, as [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py) does.

Two things make such a script more useful:

- An option for each version that you want to compare, such as `--model`. Give each version its own `--name`.
- Printing every tool call. The end of what the script prints is kept for the trials that fail.

The command is run by the shell, so put quotes around a path that has spaces in it: `--agent "'$PWD/.venv/bin/python' '$PWD/benchmarks/run_my_agent.py'"`.

## A Container

Each trial has its own folder, but this does not stop an agent from reaching the rest of the machine, including your files, your keys, this code and the answers. For the `code` tasks, the benchmark also runs the module that the agent wrote. So run real agents in a container, and give it only the key that your agent needs. From your repository:

```bash
docker run --rm -it -v "$PWD:/work" -w /work -e OPENAI_API_KEY python:3.13 bash

# in the container
pip install pipx && pipx install git+https://github.com/noahruiz416/agent-benchmarking
pip install .                       # your product
~/.local/bin/agent-bench run --quick --name first-try --out benchmarks/results/first-try.json \
    --agent "python /work/benchmarks/run_my_agent.py"
```

The results are still there afterwards, because the folder is shared. That also means that the agent can change your repository, so commit your work first.

## If Something Goes Wrong

| What you see | What it means |
| --- | --- |
| `agent_did_not_start` | The shell could not find or start the command. Use full paths. The trial does not count as a failure |
| `agent_exited_with_code_N` | It started, and then crashed. A relative path or a missing package are the usual reasons |
| `ModuleNotFoundError` | The Python in your command does not have that package. If it is your own product, put `PYTHONPATH=$PWD` in front of the command |
| `answer.json is missing` | The agent finished without an answer. Check that it can write files in the current folder |
| `timed_out` | It took longer than `--timeout`, which is 600 seconds unless you change it |
| `did not report its cost` | You used `--max-cost`, and the agent did not write its cost as shown below |

`results/NAME.logs.json` has the end of what the agent printed in each failed trial.

## Reporting the Cost

The benchmark cannot see what an agent spends. If the agent, or a small script around it, writes this to the path in `$BENCH_USAGE`, the report includes tokens and cost:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

The names have to be exactly these. `cost` is in US dollars. Leave out what you do not know, and do not write 0 for it.

`--max-cost 5` then stops the run after around 5 dollars. A trial that has already started will finish. If a trial does not report its cost, the run stops there, because the limit cannot be kept without it. Write the usage as you go, so that a timeout does not end the run.

The trials so far are saved in either case, and also if you stop the run by hand. A run that was cut short is not ranked and exits with 2.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It is around 30 lines, so it also works as a pattern for other agents. Copy the file into your project. This costs money:

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/claude_code.py"
```

To compare models, change only the model, and give each run its own name:

```bash
agent-bench run --max-cost 20 --name haiku --agent "python $PWD/claude_code.py --model haiku"
agent-bench run --max-cost 20 --name sonnet --agent "python $PWD/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
