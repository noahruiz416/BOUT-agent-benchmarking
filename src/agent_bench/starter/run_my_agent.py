"""Lets agent-bench run your agent: this script does one task, in the folder that the benchmark starts it in."""

import json
import os
from pathlib import Path


def run_agent(task: str) -> dict:
    """Give the task to your agent, and return what it used.

    The agent must be able to read files, write files and run commands in the current folder. Print its tool calls and
    its reply, because the benchmark keeps the end of the output of each failed trial.
    """
    raise NotImplementedError("connect your agent in run_agent")
    # from your_product import build_agent
    # reply = build_agent().run(task)
    # print(reply.text)
    # return {"tokens_in": reply.tokens_in, "tokens_out": reply.tokens_out, "cost": reply.cost}     # None if unknown, never 0


# If the provider of the model does not respond, also after more attempts, delete answer.json and exit with code 127.
# The trial is then an error, and not a failure of the agent.
usage = run_agent(Path("TASK.md").read_text(encoding="utf-8"))
Path(os.environ["BENCH_USAGE"]).write_text(json.dumps(usage), encoding="utf-8")
