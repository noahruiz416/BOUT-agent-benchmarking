"""Runs your agent on one BOUT task. BOUT starts this script in the task's folder."""

import json
import os
from pathlib import Path


def run_agent(task: str) -> dict:
    """Give the task to your agent, and return the tokens and the cost.

    The agent has to read files, write files and run commands in the current folder. Print its tool calls and its reply,
    because BOUT keeps the end of this output for each failed trial.
    """
    raise NotImplementedError("connect your agent in run_agent")
    # from your_product import build_agent
    # reply = build_agent().run(task)
    # print(reply.text)
    # return {"tokens_in": reply.tokens_in, "tokens_out": reply.tokens_out, "cost": reply.cost}     # None if unknown, never 0


# If the model's provider doesn't respond, even after retries, delete answer.json and exit with code 127.
# The trial is then an error, not a failure of the agent.
usage = run_agent(Path("TASK.md").read_text(encoding="utf-8"))
Path(os.environ["BENCH_USAGE"]).write_text(json.dumps(usage), encoding="utf-8")
