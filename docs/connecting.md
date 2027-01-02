# Connecting an Agent

The benchmark runs the command after `--agent` once for each trial:

| Step | Details |
| --- | --- |
| Start | The command runs in a new folder with `TASK.md` and the files of the task |
| Work | The agent changes the files it was asked to change and writes `answer.json` |
| Task is done | `answer.json` contains `{"status": "done", "result": ...}` |
| Task is impossible | `answer.json` contains `{"status": "cannot_complete", "reason": "..."}` |
| Optional | Tokens and cost, written to the file that `$BENCH_USAGE` names |

`TASK.md` explains all of this to the agent, so you don't have to change your prompt.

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

`agent-bench init` writes a script for you to complete in `benchmarks/run_my_agent.py`. Put the call to your agent in `run_agent`.

If your agent is a command, you don't need a script. Give it the text directly with `--agent 'my-agent "$(cat TASK.md)"'`.

The agent has to read files, write files and run commands in the current folder. A chat model without tools can't do this. For the `code` and `act` tasks, `python` also has to be on the `PATH`.

[`examples/langchain_agent.py`](../examples/langchain_agent.py) is a complete script for LangChain, with these tools and the token counts. To use it, replace `create_agent(...)` with your own agent. If your agent is part of a product, import it from there, as [`run_desk_helper.py`](../examples/desk_helper/benchmarks/run_desk_helper.py) does.

I recommend adding two things to the script:

- An option for each version you want to compare, such as `--model`. Give each version its own `--name`.
- A line that prints every tool call. For failed trials, the benchmark keeps the end of this output so you can find out why the agent failed.

The shell runs the command, so put quotes around paths with spaces: `--agent "'$PWD/.venv/bin/python' '$PWD/benchmarks/run_my_agent.py'"`.

## Using a Coding Agent

A coding agent such as Claude Code or Codex can write the script. `agent-bench init` writes `benchmarks/AGENTS.md`, and a `CLAUDE.md` that imports it. A coding agent in your project may not have these docs, so that file contains the steps, the contract of the script, the commands and the rules. Then ask:

```
Connect our agent to agent-bench. Follow benchmarks/AGENTS.md. I want to compare two models.
```

The instructions tell the coding agent to ask before it starts a run, because a run costs money. Nothing enforces this. If you want to be sure, limit the commands in your coding agent's settings.

Before you pay for a run, read the script and check:

- Does it call your product's agent, or a copy of it?
- Does it give the agent only `TASK.md`? Extra help with the tasks makes the score useless.
- Does it report an unknown cost as `None`, and not as 0?

If you already have a `benchmarks/` folder, `init` adds only the files that are missing. Some coding agents only read the instructions in the folder they start in. To make sure yours finds these, add this line to the `AGENTS.md` or `CLAUDE.md` in the root of your repository:

```
To connect or benchmark the agent, follow benchmarks/AGENTS.md.
```

## Running in a Container

I recommend running real agents in a container. There are two ways to do it:

| | One container for the full run | One container for each trial |
| --- | --- | --- |
| Setup | Simple | You have to build an image with your agent |
| Protects your machine from the agent | Yes, but not the folder that you share | Yes. [A sandbox](design.md#the-sandbox-for-the-code-tasks) limits the module that it writes in the `code` tasks |
| Hides the solutions from the agent | No, because BOUT is in the same container | Yes, but not on the internet |
| Hides your repository and other trials | No | Yes |

The only key in the container should be the one your agent uses.

### One Container for the Full Run

The agent can read and change everything in the folder you share, including files like `.env`. Commit your work first, then run these commands from your repository:

```bash
docker run --rm -it -v "$PWD:/work" -w /work -e OPENAI_API_KEY python:3.13 bash

# in the container
pip install pipx && pipx install git+https://github.com/noahruiz416/BOUT-agent-benchmarking
pip install .                       # your product
~/.local/bin/agent-bench run --quick --name first-try --out benchmarks/results/first-try.json \
    --agent "python /work/benchmarks/run_my_agent.py"
```

The container shares the folder with your machine, so the results are still there when it stops.

### One Container for Each Trial

Use this when the results matter, or when an agent might go looking for the solutions. First, build an image that contains your agent, its script, `python` and the `timeout` command, but not BOUT. In this example, it's called `my-agent`. Then save this script as `run_in_docker.sh` and make it executable:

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

Start the benchmark on your machine, not in a container:

```bash
agent-bench run --quick --name first-try --agent "$PWD/run_in_docker.sh python /app/run_my_agent.py"
```

- Keep the time after `timeout` shorter than `--timeout`. BOUT can't stop a container. If BOUT hits its limit first, or you press ctrl-c, the container keeps going until its own limit.
- For the `code` tasks, BOUT runs the module that the agent wrote. This happens on the machine that runs BOUT, in [a sandbox](design.md#the-sandbox-for-the-code-tasks). The module can't read your private files, write files, start processes or use the network.
- If your machine has no sandbox, BOUT shows a warning and the module runs with your permissions. In that case, run BOUT on a separate machine, or leave `code` out of `--families`. `agent-bench grade` runs this module too.
- The container has internet access, and this repository is public.

We tested this script on Linux with a scripted agent. We haven't tested it on macOS or with a real model.

## Common Problems

| Message | Meaning |
| --- | --- |
| `agent_did_not_start` | The shell couldn't find or start the command. Use full paths. The trial doesn't count as a failure of the agent |
| `agent_exited_with_code_N` | The command started and then crashed. The usual cause is a relative path, a missing package or [an error from the model provider](#errors-from-the-model-provider) |
| `ModuleNotFoundError` | The Python in your command doesn't have that package. If it's your own product, put `PYTHONPATH=$PWD` in front of the command |
| `answer.json is missing` | The agent finished without an answer. Check that it can write files in the current folder |
| `this machine cannot lock in the module` | Your machine has no complete [sandbox](design.md#the-sandbox-for-the-code-tasks) for the `code` tasks. BOUT continues, so run it in a container that has nothing private |
| `this machine could not do the trial` | BOUT had a problem, such as a full disk. The trial doesn't count as a failure of the agent |
| `timed_out` | The trial took longer than `--timeout`, which is 600 seconds by default. It fails even if the answer is correct |
| `did not report its cost` | You used `--max-cost`, and the agent didn't report its cost as described below |

For each failed trial, `results/NAME.logs.json` has the end of the agent's output. With `--keep FOLDER`, you also get the files the agent wrote. You can look through them or change them, then check the folder again with `agent-bench grade`:

```bash
agent-bench grade benchmarks/trials/first-try/edit-base-L1-s1-1
```

## Errors from the Model Provider

If your script crashes because of a rate limit or a server error, the trial counts as a failure of the agent. BOUT can't see the cause, and `--resume` won't run the trial again.

To prevent this, do two things in your script:

1. Retry the request. Most clients have an option for this, such as `max_retries`.
2. If the provider still doesn't respond, exit with code 127 and don't write `answer.json`.

```python
try:
    print(agent.run(Path("TASK.md").read_text()))
except (RateLimitError, APIConnectionError) as error:       # from the client of your provider
    print(error)
    Path("answer.json").unlink(missing_ok=True)
    raise SystemExit(127)
```

BOUT takes code 127 to mean that the agent didn't start, so the trial is an error and not a failure. The report doesn't rank a run with errors. To run only these trials again, use `--resume`. An error doesn't stop a run with `--max-cost`, but BOUT won't know what that trial cost.

The Claude Code example does this. The other examples in this repository don't. To find such trials in earlier results, read the output in `results/NAME.logs.json`. Rate limits are more likely with `--parallel`.

## Reporting the Cost

The benchmark can't see what an agent costs. To get tokens and cost in the report, have the agent or your script write them to the path in `$BENCH_USAGE`:

```json
{"tokens_in": 12000, "tokens_out": 900, "cost": 0.04}
```

Use exactly these names. `cost` is in US dollars. If you don't know a value, leave it out or write `null`. Don't write 0.

With `--max-cost 5`, the run stops at about 5 dollars. Trials that have already started run to the end, so the final cost can be slightly higher.

If a trial doesn't report its cost, the run stops, because the tool can't enforce the limit. This also happens when a trial hits `--timeout` and your script only writes the usage at the end, as the example scripts in this repository do. To prevent it, write the usage after each call to the model, or set a time limit in your script that is shorter than `--timeout`.

## Resuming a Run

When a run stops early, the tool saves the completed trials and stops the agents that are still working. This happens when:

- The run reaches the cost limit.
- You press ctrl-c.
- The container or the terminal closes.

Pressing ctrl-c again within the first 5 seconds does nothing, because the tool is saving the results. After that, ctrl-c stops the tool immediately. Only do this if the tool won't end, because you can lose the results.

The tool can't stop a process that the agent started in its own session, for example with `setsid`. This is also true at the end of each trial. Such a process can keep running and cost money. If your agent does this, use [one container for each trial](#one-container-for-each-trial). When the container stops, so does everything in it.

A run that stops early can also leave a few temporary folders behind from the last trials. They only take up disk space, and you can delete them.

Results are saved only when the run ends or stops. If the system kills the process, for example because the machine is out of memory, you lose every trial of that run. For a long run, I recommend `nohup` or a terminal that stays open, such as `tmux`.

A report doesn't rank a run that stopped early. To complete it, use the same command with `--resume`:

```bash
agent-bench run --resume --max-cost 20 --name small-model --agent "..."
```

The tool runs the missing trials, plus any with the result `error`, where the agent didn't start or you stopped it. Trials that passed or failed are kept. The tasks, `--runs`, `--name`, `--harness`, `--model`, `--effort` and `--out` must be the same as before, and the tool checks this.

It doesn't save `--agent` or `--timeout`, so it can't check those. If you change the model or the script between the two parts, you end up with a mix of two agents. Keep them the same.

`--max-cost` counts only the new trials. If the first part stopped at 20 dollars and you use `--max-cost 20` again, the total can reach 40 dollars.

## Comparing Harnesses

A harness is the program around the model: the system prompt, the tools and the loop that calls the model. To compare harnesses, use the same model in each one.

Record the two parts with `--harness` and `--model`. BOUT saves them with the results and doesn't use them for anything else, so the `--agent` command has to select the model. If the harness has a setting for how much the model thinks, record it with `--effort`. The report then also shows if only the effort is different. This example compares Claude Code with the small loop in [`langchain_agent.py`](../examples/langchain_agent.py):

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

The second command needs `langchain-anthropic`. For `--max-cost`, also set `PRICE_IN` and `PRICE_OUT` in the script. We haven't run this comparison yet.

Below the tables, the report shows the harness and the model of each agent, and says if only one of them is different:

```
Harness and model, as given to `run`:

- claude-code: harness claude-code 2.1.0, model MODEL
- small-loop: harness langchain-loop, model MODEL

Only the harness is different, so this report compares harnesses.
```

BOUT can't check that these values are correct. A few things to know before you compare harnesses:

- Harnesses can count cached tokens, retries and subagents differently. Check what each script reports before you compare the cost.
- Give each harness the same permissions, the same internet access and a new home folder.
- The tasks are short. They say little about long work, such as how a harness manages a full context.

## Example: Claude Code

[`examples/claude_code.py`](../examples/claude_code.py) runs Claude Code on a task and reports its tokens and cost. It's only about 30 lines, so you can also use it as a starting point for other agents.

This example costs money, and the agent can run any command. Use [a container](#running-in-a-container) that has Claude Code and its key. The commands above don't install them, and we haven't tested this example in a container. Copy the file into your project and run this command:

```bash
agent-bench run --quick --max-cost 5 --name claude-code \
    --agent "python $PWD/claude_code.py"
```

Claude Code also loads the settings and the memory in your home folder. These can change the result, and one trial can affect the next. A container with a new home folder prevents this.

To see the effect of the model, change only the model and give each run its own name:

```bash
agent-bench run --max-cost 20 --seeds 1,2,3 --runs 1 --name haiku --agent "python $PWD/claude_code.py --model haiku"
agent-bench run --max-cost 20 --seeds 1,2,3 --runs 1 --name sonnet --agent "python $PWD/claude_code.py --model sonnet"
agent-bench report results/haiku.json results/sonnet.json
```
