"""Runs a LangChain agent on a task. Use it as a pattern for any agent that is a Python function and not a command.

    pip install langchain langchain-openai        # or the package of another provider, and set its API key
    agent-bench run --quick --name my-agent --agent "python $PWD/examples/langchain_agent.py openai:MODEL"

It costs money. The agent can run any command, so use a container.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import ToolMessage

MODEL = sys.argv[1]
PRICE_IN, PRICE_OUT = None, None        # dollars per million tokens. --max-cost needs them


# The benchmark starts this script in the folder of the task. An agent needs these three tools for all of the tasks.
def read_file(path: str) -> str:
    """Read a text file."""
    return Path(path).read_text(encoding="utf-8", errors="replace")


def write_file(path: str, text: str) -> str:
    """Create or replace a text file."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8")
    return "saved"


def run_command(command: str) -> str:
    """Run a shell command, such as `ls -R` or `python app.py help`."""
    try:
        done = subprocess.run(command, shell=True, capture_output=True, text=True, errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        return "error: took longer than 60 seconds"
    return f"{done.stdout}{done.stderr}\nexit code {done.returncode}"


@wrap_tool_call
def tell_the_model(request, handler):
    """A tool that fails must not end the work. The model gets the problem as text."""
    try:
        return handler(request)
    except Exception as error:
        return ToolMessage(f"error: {error}", tool_call_id=request.tool_call["id"], status="error")


# Your agent goes here. It gets the text of TASK.md, works on the files and writes answer.json, as the task explains.
agent = create_agent(MODEL, [read_file, write_file, run_command], middleware=[tell_the_model])
result = agent.invoke({"messages": [("user", Path("TASK.md").read_text(encoding="utf-8"))]}, {"recursion_limit": 100})
print(result["messages"][-1].text)

# Optional: tokens and cost for the report.
used = [m.usage_metadata for m in result["messages"] if getattr(m, "usage_metadata", None)]
usage = {"tokens_in": sum(u["input_tokens"] for u in used), "tokens_out": sum(u["output_tokens"] for u in used)}
if PRICE_IN is not None:
    usage["cost"] = (usage["tokens_in"] * PRICE_IN + usage["tokens_out"] * PRICE_OUT) / 1e6
Path(os.environ["BENCH_USAGE"]).write_text(json.dumps(usage))
