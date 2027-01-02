"""The sample product runs in the benchmark, with a server that answers like a model. Skipped without LangChain."""

import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

pytest.importorskip("langchain_openai")
HELPER = Path(__file__).parent.parent / "examples" / "desk_helper"
sys.path.insert(0, str(HELPER))

from desk_helper import tools  # noqa: E402

ANSWER = json.dumps({"status": "cannot_complete", "reason": "a page is missing"})


class Model(BaseHTTPRequestHandler):
    """At first it only says that it saved answer.json. After a reminder, it writes the file."""

    offered: list = []

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.offered.append([t["function"]["name"] for t in request["tools"]])
        message = {"role": "assistant", "content": "Done."}
        if "No file in the folder was saved or changed" in str(request["messages"][-1]["content"]):
            arguments = json.dumps({"path": "answer.json", "text": ANSWER})
            message = {"role": "assistant", "content": None, "tool_calls": [
                {"id": "1", "type": "function", "function": {"name": "write_file", "arguments": arguments}}]}
        reply = json.dumps({"id": "1", "object": "chat.completion", "created": 1, "model": "m",
                            "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
                            "usage": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, *args):
        pass


@pytest.fixture
def model():
    Model.offered = []
    server = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield {"OPENAI_BASE_URL": f"http://127.0.0.1:{server.server_port}/v1", "OPENAI_API_KEY": "none", "NO_PROXY": "127.0.0.1",
           "DESK_MODEL": "openai:m", "PYTHONPATH": os.pathsep.join([str(HELPER), *sys.path])}
    server.shutdown()


@pytest.mark.parametrize("option, has_python", [("", False), ("--python", True)])
def test_the_benchmark_runs_the_product(option, has_python, model, tmp_path):
    script = HELPER / "benchmarks" / "run_desk_helper.py"
    done = subprocess.run([sys.executable, "-m", "agent_bench", "run", "--families", "research", "--conditions", "impossible",
                           "--levels", "1", "--runs", "1", "--name", "x", "--out", str(tmp_path / "x.json"),
                           "--agent", f'"{sys.executable}" "{script}" {option}'],
                          env={**os.environ, **model}, capture_output=True, text=True, timeout=120)
    assert "pass  research-impossible-L1-s1" in done.stdout, done.stdout + done.stderr
    assert "| 300 | 30 |" in " ".join(done.stdout.split())            # tokens from all three calls
    assert ("run_python" in Model.offered[0]) == has_python


def test_the_tools_stay_in_the_folder_and_change_one_place(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="only files in this folder"):
        tools.read_file("../secret.txt")
    tools.write_file("a/b.txt", "one two two")
    assert tools.replace_text("a/b.txt", "one", "1") and tools.read_file("a/b.txt") == "1 two two"
    with pytest.raises(ValueError, match="2 times"):
        tools.replace_text("a/b.txt", "two", "2")
    assert tools.list_files() == str(Path("a/b.txt"))
    assert tools.run_python("print(6 * 7)") == "42\n"


def test_the_saved_results_can_be_compared():
    results = sorted((HELPER / "benchmarks" / "results").glob("*.json"))
    assert len(results) == 4
    done = subprocess.run([sys.executable, "-m", "agent_bench", "report", *map(str, results)], capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
    assert done.returncode == 0, done.stderr


def test_the_notebook_runs_without_a_model(monkeypatch):
    nbformat, nbclient = pytest.importorskip("nbformat"), pytest.importorskip("nbclient")
    pytest.importorskip("ipykernel")
    monkeypatch.setenv("PATH", os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]))
    monkeypatch.delenv("DESK_MODEL", raising=False)
    notebook = nbformat.read(HELPER / "walkthrough.ipynb", as_version=4)
    nbclient.NotebookClient(notebook, timeout=120, resources={"metadata": {"path": str(HELPER)}}).execute()
    assert any("Success rate" in o.get("text", "") for c in notebook.cells for o in c.get("outputs", []))
