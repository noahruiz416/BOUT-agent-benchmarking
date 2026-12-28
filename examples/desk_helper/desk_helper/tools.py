"""What the assistant can do. Names, arguments and docstrings are what the model reads."""

import subprocess
import sys
from pathlib import Path


def list_files() -> str:
    """List every file in the folder."""
    return "\n".join(sorted(str(p) for p in Path(".").rglob("*") if p.is_file())) or "the folder is empty"


def read_file(path: str) -> str:
    """Read a text file."""
    return inside(path).read_text(encoding="utf-8")


def write_file(path: str, text: str) -> str:
    """Create a text file, or replace all of its content."""
    file = inside(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8")
    return f"saved {path}"


def replace_text(path: str, old: str, new: str) -> str:
    """Change one place in a text file and keep the rest. `old` has to be in the file exactly once."""
    file = inside(path)
    text = file.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError(f"`old` is in the file {text.count(old)} times. Include more of the text around it")
    file.write_text(text.replace(old, new), encoding="utf-8")
    return f"changed {path}"


def run_python(code: str) -> str:
    """Run Python code in the folder and return what it prints. Use it for sums, dates, sorting and other commands."""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
    return (done.stdout + done.stderr)[-4000:] or "it printed nothing"


def inside(path: str) -> Path:
    file = Path(path)
    if not file.resolve().is_relative_to(Path.cwd()):
        raise ValueError("only files in this folder can be used")
    return file


BASIC = [list_files, read_file, write_file, replace_text]
WITH_PYTHON = [*BASIC, run_python]
