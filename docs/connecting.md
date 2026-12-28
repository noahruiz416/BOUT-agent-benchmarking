# Connecting an Agent

Any agent that starts from a command line can run the benchmark. For each trial, the command after `--agent` runs in a new folder that has `TASK.md` and the files of the task. When it is done, the agent leaves `answer.json` and the files that it changed. `TASK.md` explains this to the agent, so there is nothing else to set up.

```bash
agent-bench run --quick --runs 1 --name my-agent --agent 'my-agent "$(cat TASK.md)"'
```

- The agent needs a shell with `python` for the `code` and `act` tasks.
- The command runs in the folder of the task, so use full paths for your own files.
- If the command cannot be started, the trial is an error and does not count as a failure. The `.logs.json` file next to the results says why.

**Run agents in a container.** Each trial has its own folder, but this does not stop an agent from reaching the rest of the machine, including this code and the answers.

## Reporting the Cost

The benchmark cannot see what an agent spends. If the agent, or a small script around it, writes this to the path in `$BENCH_USAGE`, the report includes tokens and cost:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

`--max-cost 5` then stops the run after around 5 dollars. A trial that has already started will finish. If a trial does not report its cost, the run stops there, since the limit cannot be kept without it. Because of this, the agent should write its usage as it goes, so that a timeout does not end the run.

The trials so far are saved in either case, and also if you stop the run by hand. A run that was cut short is not ranked and exits with 2.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It is around 30 lines, so it also works as a pattern for other agents. This costs money:

```bash
agent-bench run --quick --runs 1 --max-cost 5 --name claude-code \
    --agent "python $PWD/examples/claude_code.py"
```

To compare models, change only the model, and give each run its own name:

```bash
agent-bench run --max-cost 20 --name haiku --agent "python $PWD/examples/claude_code.py --model haiku"
agent-bench run --max-cost 20 --name sonnet --agent "python $PWD/examples/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
