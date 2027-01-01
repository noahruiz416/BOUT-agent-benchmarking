# Agent Benchmarks

This folder compares versions of the AI agent of this project with BOUT (the command `agent-bench`). Each version does the same office tasks with files, and code grades the result. A developer or a coding agent can connect the agent.

- `run_my_agent.py` gives one task to the agent.
- `results/NAME.json` has the results of a run. `results/NAME.logs.json` has the output of the agent in failed trials.
- `trials/NAME/` has the files of the failed trials. Git ignores the logs and the trials.

## Connect the Agent

Run the commands from the root of the project.

1. Complete `run_agent` in `FOLDER/run_my_agent.py`. Import the agent from the product, and do not copy its code.
2. Make sure that the agent can read files, write files and run commands in the current folder. If it cannot, tell the person. BOUT cannot test such an agent.
3. Return the tokens and the cost in US dollars. If a value is not known, use `None` and never 0.
4. If the person wants to compare versions, add an option for each difference, such as `--model`.
5. Use `agent-bench write FOLDER/trials/look --quick` to see what the agent gets. This is free.
6. Ask the person before you start the quick run, because it calls the real model and costs money. It has nine trials:

```bash
agent-bench run --quick --max-cost 1 --name first-try \
    --out FOLDER/results/first-try.json --keep FOLDER/trials \
    --agent "$PWD/.venv/bin/python $PWD/FOLDER/run_my_agent.py"
```

The command after `--agent` starts in the folder of the task, so use full paths. `--max-cost` needs the cost of each trial. If the cost is not known, tell the person that there is no limit and leave the option out.

## The Contract

The script starts in a new folder with `TASK.md` and the files of the task. `TASK.md` tells the agent everything, also how to write `answer.json`.

- The agent writes `answer.json`, and not the script.
- `$BENCH_USAGE` is the path of a file for `{"tokens_in": 1200, "tokens_out": 90, "cost": 0.04}`.
- Exit code 127 without an `answer.json` means that the agent did not start. The trial is then an error, and not a failure. Use it if the provider of the model does not respond.

## Read the Results

- `agent-bench report FILE --failures` shows the scores and the reason for each failure.
- `agent-bench report FILE FILE` compares versions. They must have the same tasks and the same `--runs`.
- `agent-bench grade FOLDER/trials/NAME/TASK` grades the files of a failed trial again. This is free, but for a `code` task it runs the module that the agent wrote, in a sandbox. Tell the developer if it prints a warning about this.

If all trials fail for the same reason, the script is probably wrong. A quick run can show that an agent is weak. It cannot show that an agent is good.

## Rules

- Do not use `agent-bench run` with a real agent unless the person asked for it. Then use `--max-cost`.
- Recommend a container for real agents. The folder of a trial does not protect the rest of the machine.
- Do not add help for the tasks to the script or to the prompt of the agent. Do not give the agent the solutions from the package `agent_bench`. The score then means nothing.
- Do not edit results, and do not run a version again only to get a better score.
- Read `results/NAME.json` before you commit it, because it can contain text that the agent wrote.
