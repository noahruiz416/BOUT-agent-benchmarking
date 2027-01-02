"""The links in the docs work, and their tables and examples match what the command does."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from agent_bench import VERSION, __version__
from agent_bench.__main__ import build_parser
from agent_bench.core import CONDITIONS
from agent_bench.families import FAMILIES

ROOT = Path(__file__).parents[1]
README, EXAMPLES = ROOT / "README.md", ROOT / "docs/examples.md"
DESK = ROOT / "examples/desk_helper"
CLAUDE = ROOT / "examples/claude_models"
GOOGLE = ROOT / "examples/google_models"
OPENAI = ROOT / "examples/openai_models"
DOCS = [README, ROOT / "AGENTS.md", ROOT / "CHANGELOG.md", *sorted((ROOT / "docs").glob("*.md")),
        *sorted((ROOT / ".github").glob("*.md")), DESK / "README.md", DESK / "walkthrough.ipynb",
        CLAUDE / "README.md", GOOGLE / "README.md", OPENAI / "README.md"]


def text_of(file):
    text = file.read_text(encoding="utf-8")
    if file.suffix == ".ipynb":
        return "\n\n".join("".join(c["source"]) for c in json.loads(text)["cells"] if c["cell_type"] == "markdown")
    return text


def without_code(text):
    return re.sub(r"^```.*?^```", "", text, flags=re.MULTILINE | re.DOTALL)


def anchors(file):
    headings = re.findall(r"^#+ (.+)$", without_code(text_of(file)), flags=re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


def section(file, heading):
    return text_of(file).split(f"\n## {heading}\n")[1].split("\n## ")[0]


@pytest.mark.parametrize("file", DOCS, ids=lambda f: f.relative_to(ROOT).as_posix())
def test_links_lead_somewhere(file):
    for link in re.findall(r"\]\(([^)\s]+)\)", without_code(text_of(file))):
        if link.startswith(("http://", "https://")):
            continue
        path, _, anchor = link.partition("#")
        goal = (file.parent / path).resolve() if path else file
        assert goal.exists(), f"{link} does not exist"
        assert not anchor or anchor in anchors(goal), f"{link} has no such heading"


def test_the_badges_show_the_current_versions():
    text = text_of(README)
    assert f"badge/version-{__version__}-" in text and f"badge/tasks-{VERSION}-" in text


def test_the_docs_name_the_current_version_of_the_tasks():
    named = [v for file in DOCS for v in re.findall(r"current version is (\d+)", text_of(file))]
    assert len(named) >= 3 and {f"v{v}" for v in named} == {VERSION}


@pytest.mark.parametrize("folder, version, count", [("results", "v5", 6), ("results/v4", "v4", 6), ("results/v4/event", "v4", 6),
                                                    ("results/v3", "v3", 6), ("results/v3/level-3", "v3", 3)])
def test_the_results_of_the_claude_models_match_the_saved_files(folder, version, count):
    files = sorted((CLAUDE / folder).glob("*.json"))
    done = subprocess.run([sys.executable, "-m", "agent_bench", "report", *map(str, files)], capture_output=True, text=True, timeout=120)
    rows = [[cell.strip() for cell in line.split("|")[1:-1]] for line in done.stdout.split("\n\n")[0].splitlines()]
    column = {name: [row[i] for row in rows[2:]] for i, name in enumerate(rows[0])}
    headings = {"results": "Results", "results/v4": "Results of Version 4", "results/v4/event": "Results of the Pilot Event"}
    page = section(CLAUDE / "README.md", headings.get(folder, "Results of Version 3"))
    front = section(README, "Results")
    assert len(files) == len(column["Name"]) == count
    for i, file in enumerate(files):
        name, saved = file.stem, json.loads(file.read_text(encoding="utf-8"))
        assert saved["suite_version"] == version and not saved["stopped"]
        runs = [run for case in saved["cases"] for run in case["runs"]]
        passed = sum(all(c["status"] == "pass" for c in run["checks"].values()) for run in runs)
        model, level_3 = re.sub("-(low|level-3)$", "", name), name.endswith("-level-3")
        used = runs[0]["run"]["versions"]
        harness, _, effort_used = used["harness"].partition(", effort ")     # v3 had no field for the effort
        harness, effort_used = harness.replace("claude-code", "Claude Code"), used.get("effort", effort_used)
        assert effort_used == ("low" if name.endswith("-low") else "medium")
        effort = "" if level_3 else f"| {effort_used} "
        rate = f"{column['Success rate'][i]} | {column['95% CI'][i]}"
        rest = f"{column['Cost per success'][i]} | {column['Median time'][i]} |"
        cost = column["Cost"][i]                                            # a trial that hit the time limit has no cost
        total = cost if cost == "unknown" else f"${float(cost.strip('$')):.2f}"
        assert f"| `{model}` | {harness} {effort}| {passed} of {len(runs)} | {rate} | {total} | {rest}" in page, name
        title = "Claude {} {}.{}".format(*model.removeprefix("claude-").title().split("-"))
        assert folder != "results" or f"| {title} | {harness} {effort}| {passed} of {len(runs)} | {rate} | {rest}" in front, name


@pytest.mark.parametrize("folder, heading", [("results", "Results"), ("results/v4", "Results of Version 4")])
def test_the_success_rate_for_each_task_matches_the_saved_files(folder, heading):
    page, front = section(CLAUDE / "README.md", heading), section(README, "Results")
    passed = {family: [] for family in list(FAMILIES)[:10 if folder == "results/v4" else None]}        # version 4 had only these
    for name in (f"claude-{model}{effort}" for model in ("haiku-5-5", "sonnet-5-6", "opus-5-6") for effort in ("", "-low")):
        cases = json.loads((CLAUDE / folder / f"{name}.json").read_text(encoding="utf-8"))["cases"]
        for family, counts in passed.items():
            runs = [run for case in cases if case["case"]["setup"]["task"]["family"] == family for run in case["runs"]]
            counts.append((sum(all(c["status"] == "pass" for c in run["checks"].values()) for run in runs), len(runs)))
    head = "| Task | Haiku, medium | Haiku, low | Sonnet, medium | Sonnet, low | Opus, medium | Opus, low |"
    assert head in page and head in front
    for family, counts in passed.items():
        assert f"| `{family}` | " + " | ".join(f"{a / b:.0%}" for a, b in counts) + " |" in front or folder != "results"
        assert f"| `{family}` | " + " | ".join(f"{a} of {b} ({a / b:.0%})" for a, b in counts) + " |" in page


@pytest.mark.parametrize("folder, names, head, harness", [
    (GOOGLE, {"gemini-helium-low": "Gemini Helium", "gemini-helium-medium": "Gemini Helium",
              "gemini-4-neon-low": "Gemini Neon", "gemini-4-neon-medium": "Gemini Neon"},
     "| Task | Helium, low | Helium, medium | Neon, low | Neon, medium |", ("agy", "Antigravity CLI")),
    (OPENAI, {"gpt-6.1-terra-low": "GPT-6.1 Terra", "gpt-6.2-sol-low": "GPT-6.2 Sol", "gpt-6.3-astra-low": "GPT-6.3 Astra"},
     "| Task | Terra, low | Sol, low | Astra, low |", ("codex-cli", "Codex CLI")),
], ids=["google", "openai"])
def test_the_results_of_the_other_models_match_the_saved_files(folder, names, head, harness):
    files = sorted((folder / "results").glob("*.json"))
    done = subprocess.run([sys.executable, "-m", "agent_bench", "report", *map(str, files)], capture_output=True, text=True, timeout=120)
    rows = [[cell.strip() for cell in line.split("|")[1:-1]] for line in done.stdout.split("\n\n")[0].splitlines()]
    column = {name: [row[i] for row in rows[2:]] for i, name in enumerate(rows[0])}
    page, front = section(folder / "README.md", "Results"), section(README, "Results")
    assert {file.stem for file in files} == set(names) and len(column["Name"]) == len(names)
    for i, file in enumerate(files):
        saved = json.loads(file.read_text(encoding="utf-8"))
        assert saved["suite_version"] == "v5" and not saved["stopped"]
        runs = [run for case in saved["cases"] for run in case["runs"]]
        passed = sum(all(c["status"] == "pass" for c in run["checks"].values()) for run in runs)
        used = runs[0]["run"]["versions"]
        cost = column["Cost"][i]
        total = cost if cost == "unknown" else f"${float(cost.strip('$')):.2f}"
        score = f"{used['effort']} | {passed} of {len(runs)} | {column['Success rate'][i]} | {column['95% CI'][i]}"
        rest = f"{column['Cost per success'][i]} | {column['Median time'][i]} |"
        long_name = used["harness"].replace(*harness)
        model, shown = ((f"`{used['model']}`", used["harness"]) if folder == GOOGLE else
                        (f"[`{used['model']}`](results/{file.name})", long_name))
        assert f"| {model} | {shown} | {score} | {total} | {rest}" in page, file.stem
        assert f"| {names[file.stem]} | {long_name} | {score} | {rest}" in front, file.stem
    passed = {family: [] for family in FAMILIES}
    for name in names:
        cases = json.loads((folder / "results" / f"{name}.json").read_text(encoding="utf-8"))["cases"]
        for family, counts in passed.items():
            runs = [run for case in cases if case["case"]["setup"]["task"]["family"] == family for run in case["runs"]]
            counts.append((sum(all(c["status"] == "pass" for c in run["checks"].values()) for run in runs), len(runs)))
    assert head in page
    for family, counts in passed.items():
        assert f"| `{family}` | " + " | ".join(f"{a} of {b} ({a / b:.0%})" for a, b in counts) + " |" in page


def test_the_docs_list_every_family_condition_command_and_option():
    first_cells = lambda text, pattern: re.findall(rf"^\| `{pattern}", text, flags=re.MULTILINE)
    assert first_cells(section(README, "Tasks"), r"(\w+)`") == list(FAMILIES)
    assert first_cells(section(README, "Conditions"), r"(\w+)`") == list(CONDITIONS)
    commands = next(a.choices for a in build_parser()._actions if isinstance(a.choices, dict))
    page = text_of(ROOT / "docs/commands.md")
    assert set(first_cells(page, r"agent-bench (\w+)")) == set(commands)
    assert first_cells(text_of(ROOT / "docs/conditions.md"), r"(\w+)`") == list(CONDITIONS)
    options = {o for a in commands["run"]._actions for o in a.option_strings} - {"-h", "--help", "--agent", "--name"}
    assert set(first_cells(section(ROOT / "docs/commands.md", "`run`"), r"(--[a-z-]+)")) == options      # the other two are in every example


def test_the_instructions_for_a_coding_agent_only_use_what_exists():
    text = (ROOT / "src/agent_bench/instructions.md").read_text(encoding="utf-8")
    commands = next(a.choices for a in build_parser()._actions if isinstance(a.choices, dict))
    assert set(re.findall(r"agent-bench ([a-z]+)", text)) <= set(commands)
    known = {o for command in commands.values() for a in command._actions for o in a.option_strings}
    assert set(re.findall(r"(?<![\w-])--[a-z-]+", text)) <= known


def run(folder, *args):
    done = subprocess.run([sys.executable, "-m", "agent_bench", *args], cwd=folder, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def try_agent(folder, name, *options, trusting=False):
    shutil.copy(ROOT / "examples/log_agent.py", folder)
    agent = f"'{sys.executable}' '{folder / 'log_agent.py'}'{' --trusting' * trusting}"
    return run(folder, "run", "--families", "calculate", "--runs", "1", "--name", name, *options, "--agent", agent)


def rows(text):
    """The cells of each table, by the first one."""
    lines = [[cell.strip() for cell in line.strip("| \n").split("|")] for line in text.splitlines() if line.startswith("|")]
    return {tuple(cells) for cells in lines if not set(cells[0]) <= {"-"}}


def test_the_free_example_in_the_readme_shows_what_happens(tmp_path):
    [shown] = re.findall(r"^```\n(5 tasks.*?)^```", text_of(README), flags=re.MULTILINE | re.DOTALL)
    assert try_agent(tmp_path, "scripted").startswith(shown)


def test_the_worked_example_shows_what_happens(tmp_path):
    text = text_of(EXAMPLES)
    [shown] = re.findall(r"^```\n(\[1/5\].*?)^```", text, flags=re.MULTILINE | re.DOTALL)
    assert shown in try_agent(tmp_path, "one-problem", trusting=True)
    try_agent(tmp_path, "one-problem-careful")
    seeds = ("--seeds", "1,2,3,4,5,6,7,8")
    try_agent(tmp_path, "careful", *seeds)
    try_agent(tmp_path, "trusting", *seeds, trusting=True)
    printed = "\n".join(run(tmp_path, "report", *(f"results/{n}.json" for n in names))
                        for names in (("one-problem-careful", "one-problem"), ("careful", "trusting")))
    # the docs leave out some columns, so each cell only has to be in the same agent's row
    found = [" ".join(line.split()) for line in printed.splitlines()]
    for row in rows(text):
        assert any(all(f"| {cell} |" in line for cell in row) for line in found if line.startswith(f"| {row[0]} |")), row
