# Connecting an Agent

For each trial, the command after `--agent` runs in a new folder that has `TASK.md` and the files of the task. When it is done, the agent leaves `answer.json` and the files that it changed. `TASK.md` explains this to the agent, so there is nothing else to set up.

## A Command

```bash
agent-bench run --quick --name my-agent --agent 'my-agent "$(cat TASK.md)"'
```

The command runs in the folder of the task, so use full paths for your own files.

## A Python Function

Write a script that reads `TASK.md`, calls your agent and exits. The agent needs more than a chat model: it has to read files, write files and run commands in the current folder. The `code` and `act` tasks use `python`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) does all of this for LangChain, including the token counts. To use it for your own agent, replace `create_agent(...)` with yours. Other frameworks work in the same way.

If your agent is part of a product, import it from there, as [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py) does. Two things make such a script more useful: an option for each version that you want to compare, and printing every tool call, since the end of what it prints is kept for the trials that fail.

```bash
pip install langchain langchain-openai      # or the package of another provider
agent-bench run --quick --name my-agent --agent "python $PWD/examples/langchain_agent.py openai:MODEL"
```

These are only needed for the example. The benchmark does not use LangChain.

## A Container

Each trial has its own folder, but this does not stop an agent from reaching the rest of the machine, including your files, your keys, this code and the answers. For the `code` tasks, the benchmark also runs the module that the agent wrote. Because of this, run real agents in a container, and give it only the key that your agent needs:

```bash
docker run --rm -it -v "$PWD:/bench" -w /bench -e OPENAI_API_KEY python:3.13 bash
pip install -e . langchain langchain-openai
agent-bench run --quick --name my-agent --agent "python /bench/examples/langchain_agent.py openai:MODEL"
```

The results are still in `results/` afterwards, because the folder is shared.

## If Something Goes Wrong

| What you see | What it means |
| --- | --- |
| `agent_did_not_start` | The shell could not find or start the command. The trial does not count as a failure |
| `agent_exited_with_code_N` | It started, and then crashed. A relative path or a missing package are the usual reasons |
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

`--max-cost 5` then stops the run after around 5 dollars. A trial that has already started will finish. If a trial does not report its cost, the run stops there, since the limit cannot be kept without it. Because of this, the agent should write its usage as it goes, so that a timeout does not end the run.

The trials so far are saved in either case, and also if you stop the run by hand. A run that was cut short is not ranked and exits with 2.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It is around 30 lines, so it also works as a pattern for other agents. This costs money:

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/examples/claude_code.py"
```

To compare models, change only the model, and give each run its own name:

```bash
agent-bench run --max-cost 20 --name haiku --agent "python $PWD/examples/claude_code.py --model haiku"
agent-bench run --max-cost 20 --name sonnet --agent "python $PWD/examples/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
