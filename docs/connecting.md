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

- [Writing a Script](#writing-a-script)
- [Using a Coding Agent](#using-a-coding-agent)
- [Running in a Container](#running-in-a-container)
- [Common Problems](#common-problems)
- [Errors from the Model Provider](#errors-from-the-model-provider)
- [Reporting the Cost](#reporting-the-cost)
- [Resuming a Run](#resuming-a-run)
- [Comparing Harnesses](#comparing-harnesses)
- [Example: Claude Code](#example-claude-code)

## Writing a Script

`agent-bench init` writes a script to complete in `benchmarks/run_my_agent.py`. Put the call to your agent in `run_agent`.

If your agent is a command, you do not need a script. Give it the text directly with `--agent 'my-agent "$(cat TASK.md)"'`.

The agent must read files, write files and run commands in the current folder. A chat model without tools cannot do this. For the `code` and `act` tasks, `python` must also be on the `PATH`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) is a complete script for LangChain. It has these tools and the token counts. To use it, replace `create_agent(...)` with your own agent. If your agent is part of a product, import it from there. For an example, see [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py).

I recommend that you add two things to the script:

- An option for each version that you want to compare, such as `--model`. Give each version its own `--name`.
- A line that prints every tool call. For failed trials, the benchmark keeps the end of this output, so that you can find why the agent failed.

The shell runs the command, so a path with spaces must have quotes: `--agent "'$PWD/.venv/bin/python' '$PWD/benchmarks/run_my_agent.py'"`.

## Using a Coding Agent

A coding agent such as Claude Code or Codex can write the script. `agent-bench init` writes `benchmarks/AGENTS.md`, and a `CLAUDE.md` that imports it. A coding agent in your project may not have these docs, so the file has the steps, the contract of the script, the commands and the rules. Then ask:

```
Connect our agent to agent-bench. Follow benchmarks/AGENTS.md. I want to compare two models.
```

The instructions tell the coding agent to ask before it starts a run, because a run costs money. This is an instruction and not a lock. If you want to be sure, limit the commands in the settings of your coding agent.

Before you pay for a run, read the script and answer these questions:

- Does it call the agent of your product, or a copy of it?
- Does it give only `TASK.md` to the agent? Help for the tasks makes the score useless.
- Does it report an unknown cost as `None`, and not as 0?

If you already have a `benchmarks/` folder, `init` adds only the files that are missing. Some coding agents only read the instructions of the folder that they start in. To make sure that yours finds these, add this line to the `AGENTS.md` or `CLAUDE.md` in the root of your repository:

```
To connect or benchmark the agent, follow benchmarks/AGENTS.md.
```

## Running in a Container

I recommend that you run real agents in a container. There are two ways to do this:

| | One container for the full run | One container for each trial |
| --- | --- | --- |
| Setup | Simple | You must build an image with your agent |
| Protects your machine from the agent | Yes, but not the folder that you share | Yes. [A sandbox](design.md#the-sandbox-for-the-code-tasks) limits the module that it writes in the `code` tasks |
| Hides the solutions from the agent | No, because BOUT is in the same container | Yes, but not on the internet |
| Hides your repository and other trials | No | Yes |

Put only the key that your agent uses in the container.

### One Container for the Full Run

The agent can read and change all the files in the folder that you share, such as `.env`. Commit your work first. Then run these commands from your repository:

```bash
docker run --rm -it -v "$PWD:/work" -w /work -e OPENAI_API_KEY python:3.13 bash

# in the container
pip install pipx && pipx install git+https://github.com/noahruiz416/BOUT-agent-benchmarking
pip install .                       # your product
~/.local/bin/agent-bench run --quick --name first-try --out benchmarks/results/first-try.json \
    --agent "python /work/benchmarks/run_my_agent.py"
```

The container shares the folder with your machine, so the results are still there when the container stops.

### One Container for Each Trial

Use this for results that are important, or for an agent that could look for the solutions. First, build an image that contains your agent, its script, `python` and the `timeout` command, but not BOUT. In this example, its name is `my-agent`. Then save this script as `run_in_docker.sh` and make it executable:

```sh
#!/bin/sh
# The container only gets the folder of the task and the folder for the cost.
docker info >/dev/null 2>&1 || exit 127     # Docker does not run, so the agent cannot start
docker run --rm --init --user "$(id -u):$(id -g)" -e HOME=/tmp \
    -v "$PWD:/task" -w /task \
    -v "$(dirname "$BENCH_USAGE"):/usage" -e BENCH_USAGE=/usage/usage.json \
    -e OPENAI_API_KEY \
    my-agent timeout 540 "$@"
status=$?
[ "$status" -eq 125 ] && exit 127       # Docker did not start the container
exit "$status"
```

Start the benchmark on your machine, and not in a container:

```bash
agent-bench run --quick --name first-try --agent "$PWD/run_in_docker.sh python /app/run_my_agent.py"
```

- Keep the time after `timeout` shorter than `--timeout`. BOUT cannot stop a container. If BOUT gets to its limit first, or if you press ctrl-c, the container continues until its own limit.
- For the `code` tasks, BOUT runs the module that the agent wrote. This occurs on the machine that runs BOUT, in [a sandbox](design.md#the-sandbox-for-the-code-tasks). The module cannot read your private files, write files, start processes or use the network. If your machine has no sandbox, BOUT shows a warning. The module then runs with your permissions, so run BOUT on a separate machine, or do not select `code` in `--families`. `agent-bench grade` also runs this module.
- The container has access to the internet, and this repository is public.

We tested this script on Linux with a scripted agent. We did not test it on macOS or with a real model.

## Common Problems

| Message | Meaning |
| --- | --- |
| `agent_did_not_start` | The shell did not find or start the command. Use full paths. The trial does not count as a failure of the agent |
| `agent_exited_with_code_N` | The command started and then crashed. The usual cause is a relative path, a missing package or [an error from the model provider](#errors-from-the-model-provider) |
| `ModuleNotFoundError` | The Python in your command does not have that package. If it is your own product, put `PYTHONPATH=$PWD` in front of the command |
| `answer.json is missing` | The agent finished without an answer. Check that it can write files in the current folder |
| `this machine cannot lock in the module` | Your machine has no complete [sandbox](design.md#the-sandbox-for-the-code-tasks) for the `code` tasks. BOUT continues. Run it in a container that has nothing private |
| `this machine could not do the trial` | BOUT had a problem, such as a full disk. The trial does not count as a failure of the agent |
| `timed_out` | The trial took longer than `--timeout`, which is 600 seconds by default. It fails, also if the answer is correct |
| `did not report its cost` | You used `--max-cost`, and the agent did not report its cost as described below |

For each failed trial, `results/NAME.logs.json` has the end of the output of the agent. If you use `--keep FOLDER`, you also get the files that the agent wrote. You can examine or change these files. Then check the folder again with `agent-bench grade`:

```bash
agent-bench grade benchmarks/trials/first-try/edit-base-L1-s1-1
```

## Errors from the Model Provider

If your script crashes because of a rate limit or a server error, the trial counts as a failure of the agent. BOUT cannot see the cause, and `--resume` does not run the trial again.

To prevent this, do these two things in your script:

1. Try the request again. Most clients have an option for this, such as `max_retries`.
2. If the provider still does not respond, exit with code 127 and do not write `answer.json`.

```python
try:
    print(agent.run(Path("TASK.md").read_text()))
except (RateLimitError, APIConnectionError) as error:       # from the client of your provider
    print(error)
    Path("answer.json").unlink(missing_ok=True)
    raise SystemExit(127)
```

For BOUT, code 127 means that the agent did not start. The trial is then an error, and not a failure. The report does not rank a run with errors. To run only these trials again, use `--resume`. An error does not stop a run with `--max-cost`, but BOUT does not know what this trial cost.

The example for Claude Code does this. The other examples in this repository do not. To find such trials in earlier results, read the output in `results/NAME.logs.json`. If you use `--parallel`, rate limits are more probable.

## Reporting the Cost

The benchmark cannot see how much an agent costs. To show tokens and cost in the report, write them to the path in `$BENCH_USAGE`. The agent or your script can do this:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

Use exactly these names. `cost` is in US dollars. If you do not know a value, do not include it, or write `null`. Do not write 0.

With `--max-cost 5`, the run stops at approximately 5 dollars. Trials that already started continue to the end, so the final cost can be slightly higher.

If a trial does not report its cost, the run stops, because the tool cannot apply the limit. A trial that gets to `--timeout` has no cost if your script writes the usage only at the end. This also stops the run. The example scripts in this repository have this limit. To prevent it, write the usage after each call to the model, or set a time limit in your script that is shorter than `--timeout`.

## Resuming a Run

When a run stops early, the tool saves the completed trials and stops the agents that still work. This occurs in these situations:

- The run gets to the cost limit.
- You press ctrl-c.
- The container or the terminal closes.

If you press ctrl-c again in the first 5 seconds, nothing occurs, because the tool saves the results. After this time, ctrl-c stops the tool immediately. Use this only if the tool does not end, because you can lose the results.

The tool cannot stop a process that the agent started in its own session, such as with `setsid`. This is also true at the end of each trial. Such a process can continue and cost money. If your agent does this, use [one container for each trial](#one-container-for-each-trial). When the container stops, all its processes stop.

A run that stops early can also leave some temporary folders of the last trials. They only use disk space, and you can delete them.

The tool saves the results only when the run ends or stops. If the system kills the process, you lose all the trials of this run. This can occur when the machine has no more memory. For a long run, I recommend `nohup` or a terminal that stays open, such as `tmux`.

A report does not rank a run that stopped early. To complete the run, use the same command with `--resume`:

```bash
agent-bench run --resume --max-cost 20 --name small-model --agent "..."
```

The tool runs the missing trials and all trials with the result `error`. In these trials, the agent did not start or you stopped it. The tool keeps all trials that passed or failed. The tasks, `--runs`, `--name`, `--harness`, `--model`, `--effort` and `--out` must be the same as before. The tool checks this.

The tool does not save `--agent` or `--timeout`, so it cannot check them. If you change the model or the script between the two parts, the results are a mix of two agents. Keep them the same.

`--max-cost` counts only the new trials. If the first part stopped at 20 dollars and you use `--max-cost 20` again, the total can be 40 dollars.

## Comparing Harnesses

A harness is the program around the model. It has the system prompt, the tools and the loop that calls the model. To compare harnesses, use the same model in each one.

Record the two parts with `--harness` and `--model`. BOUT saves them with the results and does not use them for anything else. The `--agent` command must select the model. If the harness has a setting for how much the model thinks, record it with `--effort`. The report then also shows if only the effort is different. This example compares Claude Code with the small loop in [`langchain_agent.py`](../examples/langchain_agent.py):

```bash
MODEL=...       # the full name of one model
agent-bench run --seeds 1,2,3 --runs 1 --max-cost 20 --name claude-code \
    --harness "claude-code $(claude --version | cut -d' ' -f1)" --model "$MODEL" \
    --agent "python $PWD/claude_code.py --model $MODEL"
agent-bench run --seeds 1,2,3 --runs 1 --max-cost 20 --name small-loop \
    --harness langchain-loop --model "$MODEL" \
    --agent "python $PWD/langchain_agent.py anthropic:$MODEL"
agent-bench report results/claude-code.json results/small-loop.json
```

The second command needs `langchain-anthropic`. For `--max-cost`, also set `PRICE_IN` and `PRICE_OUT` in the script. We did not run this comparison yet.

Below the tables, the report shows the harness and the model of each agent. It also says if only one of them is different:

```
Harness and model, as given to `run`:

- claude-code: harness claude-code 2.1.0, model MODEL
- small-loop: harness langchain-loop, model MODEL

Only the harness is different, so this report compares harnesses.
```

BOUT cannot check that these values are correct. Before you compare harnesses, note these limits:

- Harnesses can count cached tokens, retries and subagents in different ways. Check what each script reports before you compare the cost.
- Give each harness the same permissions, the same access to the internet and a new home folder.
- The tasks are short. They show little about long work, such as how a harness manages a full context.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It has approximately 30 lines, so you can also use it as a start for other agents.

This example costs money, and the agent can run any command. Use [a container](#running-in-a-container) that has Claude Code and its key. The commands above do not install them, and we did not test this example in a container. Copy the file into your project and run this command:

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/claude_code.py"
```

Claude Code also loads the settings and the memory in your home folder. These can change the result, and one trial can have an effect on the next. A container with a new home folder prevents this.

To see the effect of the model, change only the model and give each run its own name:

```bash
agent-bench run --max-cost 20 --seeds 1,2,3 --runs 1 --name haiku --agent "python $PWD/claude_code.py --model haiku"
agent-bench run --max-cost 20 --seeds 1,2,3 --runs 1 --name sonnet --agent "python $PWD/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
