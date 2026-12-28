"""The assistant: a model, a prompt and the tools."""

from dataclasses import dataclass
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


def work(request: str, model, tools: list[Callable], max_model_calls: int = 25) -> Reply:
    """Do what the user asked for, in the current folder."""
    limit = ModelCallLimitMiddleware(run_limit=max_model_calls, exit_behavior="end")
    agent = create_agent(model, tools, system_prompt=PROMPT, middleware=[tell_the_model, limit])
    messages = agent.invoke({"messages": [("user", request)]}, {"recursion_limit": 200})["messages"]
    used = [m.usage_metadata for m in messages if m.type == "ai" and m.usage_metadata]
    results = {m.tool_call_id: m.text for m in messages if m.type == "tool"}
    steps = [f"{call['name']} {call['args']} -> {results.get(call['id'], '')[:200]!r}"
             for m in messages if m.type == "ai" for call in m.tool_calls]
    return Reply(messages[-1].text, steps, sum(u["input_tokens"] for u in used),
                 sum(u["output_tokens"] for u in used))
