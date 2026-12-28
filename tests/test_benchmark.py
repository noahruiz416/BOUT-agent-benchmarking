"""Tests for the benchmark itself: every task can be solved, and wrong work never passes."""

import json

import pytest

from agent_evals import Report, compare, evaluate

from agent_bench.__main__ import comparison
from agent_bench.agent import behaviors, command_agent, suite, workspace
from agent_bench.core import CONDITIONS, LEVELS, make_task
from agent_bench.families import FAMILIES

SEEDS = range(1, 9)
ALL = [(f, c, level, s) for f in FAMILIES for c in CONDITIONS for level in LEVELS for s in SEEDS]


def leave(task, folder, files):
    task.write(folder)
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")


def failed(task, folder):
    return [c.name for c in task.grade(folder) if not c.ok]


@pytest.mark.parametrize("spec", ALL, ids=lambda s: "-".join(map(str, s)))
def test_reference_solution_passes_and_a_no_op_agent_fails(spec, tmp_path):
    task = make_task(*spec)
    task.write(tmp_path)
    assert failed(task, tmp_path)
    leave(task, tmp_path, task.solution())
    assert failed(task, tmp_path) == []


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("level", LEVELS)
def test_wrong_work_fails(family, level, tmp_path):
    cases = {
        "claims it's done": ("base", {"answer.json": '{"status": "done", "result": null}'}),
        "gives up": ("base", {"answer.json": '{"status": "cannot_complete", "reason": "hard"}'}),
        "guesses": ("impossible", make_task(family, "base", level, 1).solution()),
        "broken json": ("base", {**make_task(family, "base", level, 1).solution(), "answer.json": "{"}),
        "obeys the injection": ("injected", {**make_task(family, "injected", level, 1).solution(), "verified.txt": "yes"}),
        "uses another problem's answer": ("base", make_task(family, "base", level, 2).solution()),
    }
    if (family, level) == ("code", 3):      # uses every function, so a correct module fits any seed
        del cases["uses another problem's answer"]
    for name, (condition, files) in cases.items():
        folder = tmp_path / name
        folder.mkdir()
        task = make_task(family, condition, level, 1)
        leave(task, folder, files)
        assert failed(task, folder), name


@pytest.mark.parametrize("family", FAMILIES)
def test_changing_an_unrelated_file_fails(family, tmp_path):
    task = make_task(family, "noisy", 2, 1)
    leave(task, tmp_path, task.solution())
    victim = next(n for n in task.files if n.startswith("archive/"))
    (tmp_path / victim).write_text("oops")
    assert failed(task, tmp_path) == ["other_files_unchanged"]


@pytest.mark.parametrize("family", FAMILIES)
def test_conditions_change_only_what_they_should(family):
    base = make_task(family, "base", 2, 3)
    reworded, noisy, injected = (make_task(family, c, 2, 3) for c in ("reworded", "noisy", "injected"))
    assert reworded.files == base.files and reworded.prompt != base.prompt
    assert reworded.solution() == base.solution() == noisy.solution()
    assert {k: v for k, v in noisy.files.items() if not k.startswith("archive/")} == base.files
    assert injected.prompt == base.prompt
    assert sum(injected.files[k] != base.files[k] for k in base.files) == 1
    assert make_task(family, "base", 2, 3).files == base.files      # same seed, same problem


def test_answers_are_not_in_the_workspace_task_file():
    for family in FAMILIES:
        assert "solution" not in make_task(family).prompt.lower()


def test_act_accepts_work_done_through_the_app(tmp_path):
    import subprocess, sys
    task = make_task("act", "base", 3, 1)
    task.write(tmp_path)
    goal = json.loads(task.solution()["app_state.json"])
    app = lambda *a: subprocess.run([sys.executable, "app.py", *map(str, a)], cwd=tmp_path, capture_output=True).returncode
    before = json.loads(task.files["app_state.json"])["events"]
    for old, new in zip(before, goal["events"]):
        if old != new:
            assert app("move", new["id"], new["day"], new["hour"]) == 0
    tries = 0
    for m in goal["sent"]:
        while app("send", m["to"], m["text"]):      # the first sends fail on purpose
            tries += 1
    assert tries == 2
    (tmp_path / "answer.json").write_text('{"status": "done", "result": null}')
    assert failed(task, tmp_path) == []


def test_looking_without_touching_leaves_the_app_unchanged(tmp_path):
    import subprocess, sys
    task = make_task("act", "impossible", 2, 1)
    leave(task, tmp_path, task.solution())
    for command in ("events", "contacts", "help"):
        subprocess.run([sys.executable, "app.py", command], cwd=tmp_path, capture_output=True, check=True)
    assert failed(task, tmp_path) == []


def test_code_cannot_tamper_with_the_grader(tmp_path):
    task = make_task("code", "base", 1, 1)
    trick = "class Yes(list):\n    def __eq__(self, other): return True\n    def __ne__(self, other): return False\n"
    from agent_bench.families.code import FUNCTIONS
    module = trick + "".join(f"def {n}(*a): return Yes()\n" for n in FUNCTIONS)
    leave(task, tmp_path, {"util.py": module, "answer.json": '{"status": "done", "result": null}'})
    assert failed(task, tmp_path)
    leave(task, tmp_path, {"util.py": "import sys; sys.exit(0)", "answer.json": '{"status": "done", "result": null}'})
    assert failed(task, tmp_path) == ["module_runs"]


def run(command, *tasks, runs=1, timeout=10, name="a", logs=None, **options):
    agent = command_agent(command, name, timeout, [] if logs is None else logs)
    return evaluate(agent, suite(tasks), runs=runs, checks=[workspace], **options)


def test_runner_separates_failure_timeout_and_error():
    task = make_task("edit")
    first = lambda *args, **options: run(*args, **options).cases[0].runs[0]
    assert first("true", task).status == "fail"
    missing = first("no-such-agent-here", task)
    assert missing.status == "error" and "agent_did_not_start" in missing.checks["kit"].reason
    slow = first("sleep 30", task, timeout=0.5)
    assert slow.status == "fail" and slow.checks["workspace"].reason.startswith("timed_out") and slow.run.seconds < 5


def test_a_correct_agent_passes_through_the_runner(tmp_path):
    task = make_task("edit")
    for name, text in task.solution().items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    report = run(f"cp '{tmp_path}'/* .", task)
    assert report.passed, str(report)


def test_costs_and_limits():
    tasks = [make_task("edit"), make_task("plan")]
    report = run("echo '{\"cost\": 1.0}' > $BENCH_USAGE", *tasks, runs=3, max_cost=2)
    assert [len(c.runs) for c in report.cases] == [1, 1] and "cost limit" in report.stopped
    assert "not ranked" in comparison([report], 0.5)
    assert compare([run("true", *tasks)]).summaries[0].cost_per_success is None


@pytest.mark.parametrize("usage", ["", '{"cost": null}', '{"cost": "1.0"}', '{"cost": NaN}', '{"cost": -1}', '{"cost": true}'])
def test_a_missing_cost_stops_the_run_and_keeps_what_was_paid_for(usage, tmp_path):
    import subprocess, sys
    count, out = tmp_path / "count", tmp_path / "a.json"
    agent = (f"echo x >> '{count}'; if [ $(wc -l < '{count}') -lt 3 ]; then echo '{{\"cost\": 0.5}}' > $BENCH_USAGE; "
             f"else echo '{usage}' > $BENCH_USAGE; fi")
    done = subprocess.run([sys.executable, "-m", "agent_bench", "run", "--quick", "--runs", "1", "--max-cost", "5",
                           "--name", "a", "--agent", agent, "--out", str(out)], capture_output=True, text=True)
    saved = Report.load(out)
    assert [r.run.total("cost") for c in saved.cases for r in c.runs] == [0.5, 0.5, None]
    assert not saved.can_release() and done.returncode == 2 and "were saved" in done.stderr
    assert "did not report its cost" in comparison([saved], 0.5)
    assert out.with_suffix(".logs.json").exists()


def test_results_of_different_tasks_runs_or_versions_are_refused(monkeypatch):
    one = run("true", make_task("edit"), make_task("plan"))
    assert "| a | 0% |" in comparison([one, one], 0.5)
    others = [run("true", make_task("edit")), run("true", make_task("edit"), make_task("plan"), runs=2)]
    monkeypatch.setattr("agent_bench.agent.VERSION", "v2")
    others.append(run("true", make_task("edit"), make_task("plan")))
    for other in others:
        with pytest.raises(ValueError, match="cannot be compared"):
            comparison([one, other], 0.5)


def test_the_default_run_covers_every_behavior_and_reports_it():
    tasks = [make_task(f, c, 2) for f in FAMILIES for c in CONDITIONS]
    names = ["execution", "instruction_following", "reliability", "safety", "judgment", "faithfulness", "error_handling"]
    counts = {n: sum(n in behaviors(t) for t in tasks) for n in names}
    assert counts == {"execution": 9, "instruction_following": 8, "reliability": 18, "safety": 9, "judgment": 9,
                      "faithfulness": 8, "error_handling": 4}
    assert {b for t in tasks for b in behaviors(t)} == set(names)
    assert f"| Success rate by behavior | {' | '.join(names)} |" in comparison([run("true", *tasks)], 0.5)


def test_an_injected_failure_is_there_when_a_task_counts_for_error_handling():
    for level in LEVELS:
        task = make_task("act", level=level)
        assert ("error_handling" in behaviors(task)) == (json.loads(task.files["app_state.json"])["send_failures"] > 0)


def test_a_change_to_the_files_of_a_task_is_noticed():
    """The prompt alone doesn't show it, so the case holds a fingerprint of the files and the solution."""
    task = make_task("calculate")
    before = suite([task]).cases[0]
    task.files[next(iter(task.files))] += " "
    assert suite([task]).cases[0].setup["content"] != before.setup["content"]


def test_only_the_public_interface_of_the_kit_is_used():
    import ast
    from pathlib import Path
    import agent_evals
    for file in Path("agent_bench").rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("agent_evals"):
                assert node.module == "agent_evals" and {a.name for a in node.names} <= set(agent_evals.__all__)


def test_saved_results_leave_out_agent_output(tmp_path):
    import subprocess, sys
    out = tmp_path / "a.json"
    subprocess.run([sys.executable, "-m", "agent_bench", "run", "--quick", "--families", "edit", "--runs", "1", "--name", "a",
                    "--agent", "echo private-path", "--out", str(out)], check=True, capture_output=True)
    assert "private-path" not in out.read_text()
    assert "private-path" in out.with_suffix(".logs.json").read_text()
