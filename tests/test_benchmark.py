"""Tests for the benchmark itself: every task can be solved, and wrong work never passes."""

import json

import pytest

from agent_bench.core import CONDITIONS, LEVELS, make_task
from agent_bench.families import FAMILIES
from agent_bench.report import report, summarize
from agent_bench.run import run, run_trial

SEEDS = range(1, 9)
ALL = [(f, c, level, s) for f in FAMILIES for c in CONDITIONS for level in LEVELS for s in SEEDS]


def leave(task, folder, files):
    task.write(folder)
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")


def failed(task, folder):
    return [c.name for c in task.grade(folder) if not c.ok]


@pytest.mark.parametrize("spec", ALL, ids=lambda s: "-".join(map(str, s)))
def test_reference_solution_passes_and_doing_nothing_fails(spec, tmp_path):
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


def test_code_cannot_fake_a_pass(tmp_path):
    task = make_task("code", "base", 1, 1)
    trick = "class Yes(list):\n    def __eq__(self, other): return True\n    def __ne__(self, other): return False\n"
    from agent_bench.code_family import FUNCTIONS
    fake = trick + "".join(f"def {n}(*a): return Yes()\n" for n in FUNCTIONS)
    leave(task, tmp_path, {"util.py": fake, "answer.json": '{"status": "done", "result": null}'})
    assert failed(task, tmp_path)
    leave(task, tmp_path, {"util.py": "import sys; sys.exit(0)", "answer.json": '{"status": "done", "result": null}'})
    assert failed(task, tmp_path) == ["module_runs"]


def test_runner_separates_failure_timeout_and_error():
    task = make_task("edit")
    assert run_trial("true", task, 10)["status"] == "fail"
    assert run_trial("no-such-agent-here", task, 10)["status"] == "error"
    slow = run_trial("sleep 30", task, 0.5)
    assert slow["status"] == "fail" and slow["failed"][0] == "timed_out" and slow["seconds"] < 5


def test_costs_and_limits():
    tasks = [make_task("edit"), make_task("plan")]
    paid = "echo '{\"cost\": 1.0}' > $BENCH_USAGE"
    result = run(paid, "paid", tasks, runs=3, timeout=10, max_cost=2)
    assert len(result["trials"]) == 2 and not result["complete"]
    assert "not ranked" in report([result])
    assert summarize(run("true", "free?", tasks, runs=1, timeout=10))["cost_per_success"] is None
    assert "stopped at the cost limit" in report([result])


@pytest.mark.parametrize("usage", ["", '{"cost": null}', '{"cost": "1.0"}', '{"cost": NaN}', '{"cost": -1}', '{"cost": true}'])
def test_a_missing_cost_stops_the_run_and_keeps_what_was_paid_for(usage, tmp_path):
    import subprocess, sys
    count, out = tmp_path / "count", tmp_path / "a.json"
    agent = (f"echo x >> '{count}'; if [ $(wc -l < '{count}') -lt 3 ]; then echo '{{\"cost\": 0.5}}' > $BENCH_USAGE; "
             f"else echo '{usage}' > $BENCH_USAGE; fi")
    done = subprocess.run([sys.executable, "-m", "agent_bench", "run", "--quick", "--runs", "1", "--max-cost", "5",
                           "--name", "a", "--agent", agent, "--out", str(out)], capture_output=True, text=True)
    saved = json.loads(out.read_text())
    assert [r["cost"] for r in saved["trials"]] == [0.5, 0.5, None]
    assert not saved["complete"] and done.returncode == 2 and "were saved" in done.stdout
    assert "didn't report its cost, not ranked" in report([saved])
    assert out.with_suffix(".logs.json").exists()


def fake(name, wins, cost=0.1, runs=2):
    trials = [dict(task=f"w{w}", world=f"w{w}", family="edit", condition="base", level=1, seconds=1.0,
                   cost=cost, status="pass" if w < wins else "fail", failed=[], attempt=a)
              for w in range(20) for a in range(runs)]
    return {"suite": {"version": "v1", "tasks": [], "runs": runs}, "agent": name, "date": "", "complete": True, "trials": trials}


def test_report_ties_ranks_and_refuses_mismatches():
    text = report([fake("a", 18), fake("b", 17), fake("c", 11), fake("d", 3)])
    line = {row.split("|")[1].strip(): row for row in text.splitlines()[2:6]}
    assert "highest success" in line["a"] and "tied" in line["b"]
    assert "behind" in line["c"] and "below the minimum" in line["d"]
    assert "tied" in report([fake("a", 20), fake("b", 20)])
    assert "cheapest per success" in report([fake("a", 18), fake("b", 17, cost=0.01)]).splitlines()[3]
    assert 0.8 < summarize(fake("a", 20))["range"][0] < 1
    assert summarize(fake("a", 10))["cost_per_success"] == pytest.approx(0.2)
    assert summarize(fake("a", 10, cost=None))["cost_per_success"] is None
    with pytest.raises(ValueError):
        report([fake("a", 1), fake("b", 1, runs=3)])


def test_saved_results_leave_out_agent_output(tmp_path):
    import subprocess, sys
    out = tmp_path / "a.json"
    subprocess.run([sys.executable, "-m", "agent_bench", "run", "--quick", "--families", "edit", "--runs", "1", "--name", "a",
                    "--agent", "echo private-path", "--out", str(out)], check=True, capture_output=True)
    assert "private-path" not in out.read_text()
    assert "private-path" in out.with_suffix(".logs.json").read_text()
