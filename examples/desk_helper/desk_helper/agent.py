"""The assistant: a model, a prompt, the tools, and a check that something was really saved."""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, wrap_tool_call
from langchain.chat_models import init_chat_model
from langchain.messages import ToolMessage

PROMPT = """\
You are a careful office assistant. You work on the files in one folder.

Read the files that matter once, before you change or answer anything. Never fill a gap with a guess.

The user does not see your reply until the work is done, and only the files are kept. If the request asks for a file,
create it with write_file. Showing its content in your reply does not save it. Before you finish, call list_files and
make sure that every file the request asks for is there.
"""


REMINDER = """\
No file in the folder was saved or changed. If the request asks for that, do it now with the tools. If it does not, give
your answer again.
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


def load_model(name: str):
    """A model by the name that LangChain knows, such as `openai:...`."""
    return init_chat_model(name, temperature=0.7, max_tokens=2000)


def work(request: str, model, tools: list[Callable], max_model_calls: int = 20) -> Reply:
    """Do what the user asked for, in the current folder.

    If no file was saved, the model is asked once more. A plain question then costs a second call. The limit counts again."""
    limit = ModelCallLimitMiddleware(run_limit=max_model_calls, exit_behavior="end")
    agent = create_agent(model, tools, system_prompt=PROMPT, middleware=[tell_the_model, limit])
    config, before = {"recursion_limit": 200}, saved_files()
    messages = agent.invoke({"messages": [("user", request)]}, config)["messages"]
    if saved_files() == before:
        messages = agent.invoke({"messages": [*messages, ("user", REMINDER)]}, config)["messages"]
    return as_reply(messages)


def saved_files() -> dict[Path, int]:
    """Every file with the time it was last saved. Models like to say that they saved something."""
    return {p: p.stat().st_mtime_ns for p in Path(".").rglob("*") if p.is_file()}


def as_reply(messages: list) -> Reply:
    used = [m.usage_metadata for m in messages if m.type == "ai" and m.usage_metadata]
    results = {m.tool_call_id: m.text for m in messages if m.type == "tool"}
    steps = [f"{call['name']} {call['args']} -> {results.get(call['id'], '')[:200]!r}"
             for m in messages if m.type == "ai" for call in m.tool_calls]
    return Reply(messages[-1].text, steps, sum(u["input_tokens"] for u in used), sum(u["output_tokens"] for u in used))
