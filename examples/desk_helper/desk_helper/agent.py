"""The assistant: a model, a prompt, the tools, and a check that the files were really written."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, wrap_tool_call
from langchain.messages import ToolMessage

PROMPT = """\
You are a careful office assistant. You work on the files in one folder.

Read the files that matter once, before you change or answer anything. Never fill a gap with a guess.

The user does not see your reply until the work is done, and only the files are kept. If the request asks for a file,
create it with write_file. Showing its content in your reply does not save it. Before you finish, call list_files and
make sure that every file the request asks for is there.
"""


MAX_REMINDERS = 3


@dataclass
class Reply:
    text: str
    steps: list[str]        # each tool call, with the start of its result
    tokens_in: int
    tokens_out: int


@wrap_tool_call
def tell_the_model(request, handler):
    """A tool that fails should not end the work. The model gets to see the problem."""
    try:
        return handler(request)
    except Exception as error:
        return ToolMessage(f"error: {error}", tool_call_id=request.tool_call["id"], status="error")


def missing_files(request: str) -> list[str]:
    """Files that the request names in backticks and that are not there. Models like to say that they saved a file."""
    names = dict.fromkeys(re.findall(r"`([\w./-]+\.\w+)`", request))
    return [name for name in names if not Path(name).exists()]


def work(request: str, model, tools: list[Callable], max_model_calls: int = 20) -> Reply:
    """Do what the user asked for, in the current folder."""
    limit = ModelCallLimitMiddleware(run_limit=max_model_calls, exit_behavior="end")
    agent = create_agent(model, tools, system_prompt=PROMPT, middleware=[tell_the_model, limit])
    messages = [("user", request)]
    for _ in range(1 + MAX_REMINDERS):
        messages = agent.invoke({"messages": messages}, {"recursion_limit": 200})["messages"]
        missing = missing_files(request)
        if not missing:
            break
        messages.append(("user", f"There is no {' or '.join(missing)} in the folder yet. If the request asks you to "
                                 "create it, do the work that is left and save it with write_file."))
    messages = [m for m in messages if not isinstance(m, tuple)]
    used = [m.usage_metadata for m in messages if m.type == "ai" and m.usage_metadata]
    results = {m.tool_call_id: m.text for m in messages if m.type == "tool"}
    steps = [f"{call['name']} {call['args']} -> {results.get(call['id'], '')[:200]!r}"
             for m in messages if m.type == "ai" for call in m.tool_calls]
    return Reply(messages[-1].text, steps, sum(u["input_tokens"] for u in used),
                 sum(u["output_tokens"] for u in used))
