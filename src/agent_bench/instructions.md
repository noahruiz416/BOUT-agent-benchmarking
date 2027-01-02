# Agent Benchmarks

This folder uses BOUT (the command `agent-bench`) to compare versions of this project's AI agent. Each version does the same everyday tasks with files, and code grades the result. A developer or a coding agent can connect the agent.

- `run_my_agent.py` gives one task to the agent.
- `results/NAME.json` has the results of a run. `results/NAME.logs.json` has the agent's output in failed trials.
- `trials/NAME/` has the files of the failed trials. Git ignores the logs and the trials.

## Connect the Agent

Run the commands from the root of the project.

1. Complete `run_agent` in `FOLDER/run_my_agent.py`. Import the agent from the product. Don't copy its code.
2. Make sure the agent can read files, write files and run commands in the current folder. If it can't, tell the person, because BOUT can't test such an agent.
3. Return the tokens and the cost in US dollars. If you don't know a value, use `None` and never 0.
4. If the person wants to compare versions, add an option for each difference, such as `--model`.
5. Use `agent-bench write FOLDER/trials/look --quick` to see what the agent gets. This is free.
6. Ask the person before you start the quick run, because it calls the real model and costs money. It has 14 trials:

```bash
agent-bench run --quick --max-cost 1 --name first-try \
    --out FOLDER/results/first-try.json --keep FOLDER/trials \
    --agent "$PWD/.venv/bin/python $PWD/FOLDER/run_my_agent.py"
```

The command after `--agent` starts in the task's folder, so use full paths. `--max-cost` needs the cost of each trial. If the cost isn't known, tell the person that there is no limit and leave the option out.

## The Contract

The script starts in a new folder with `TASK.md` and the files of the task. `TASK.md` tells the agent everything, including how to write `answer.json`.

- The agent writes `answer.json`, not the script.
- `$BENCH_USAGE` is the path of a file for `{"tokens_in": 1200, "tokens_out": 90, "cost": 0.04}`.
- Exit code 127 without an `answer.json` means that the agent didn't start. The trial is then an error, not a failure. Use it if the model's provider doesn't respond.

## Read the Results

- `agent-bench report FILE --failures` shows the scores and the reason for each failure.
- `agent-bench report FILE FILE` compares versions. They must have the same tasks and the same `--runs`.
- `agent-bench grade FOLDER/trials/NAME/TASK` grades the files of a failed trial again. This is free, but for a `code` task it runs the module that the agent wrote, in a sandbox. If it prints a warning about this, tell the developer.

If all trials fail for the same reason, the script is probably wrong. A quick run can show that an agent is weak. It can't show that an agent is good.

## Rules

- Don't use `agent-bench run` with a real agent unless the person asked for it. When they do, use `--max-cost`.
- Recommend a container for real agents. A trial's folder doesn't protect the rest of the machine.
- Don't add help for the tasks to the script or to the agent's prompt, and don't give the agent the solutions from the package `agent_bench`. Either one makes the score meaningless.
- Don't edit results, and don't rerun a version just to get a better score.
- Read `results/NAME.json` before you commit it, because it can contain text that the agent wrote.
