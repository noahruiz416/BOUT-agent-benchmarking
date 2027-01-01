"""The pilot family `event`: every update can be repaired, mistakes fail, and an agent cannot look ahead."""

import json
import os
import random
import subprocess
import sys
from itertools import product

import pytest

from agent_bench.agent import Trials, suite, workspace
from agent_bench.core import CONDITIONS, LEVELS, make_task
from agent_bench.families import FAMILIES, PILOTS
from agent_evals import evaluate

ev = sys.modules["agent_bench.families.event"]


def world_of(level, seed):
    return ev.new_world(random.Random(f"event:{level}:{seed}"), level, False)


def result_of(world, log):
    updates, _, states = ev.history(world, log)
    return {"spent": states[-1]["spent"], "refused": [i for i, u in enumerate(updates, 1) if u.get("refuse")]}


def wrong(world, log, result=None):
    return [str(c) for c in ev.grade_log(world, log, result or result_of(world, log)) if not c.ok]


def another_plan(world, rng):
    """A valid first plan that a search for the lowest price does not find."""
    for _ in range(200):
        plan = {}
        for s in rng.sample(list(world["sessions"]), len(world["sessions"])):
            free = [p for p in product(ev.DAYS, ev.HOURS, world["rooms"]) if ev.fits(world, world["sessions"][s], p)
                    and not any(ev.clash(world["sessions"][s], world["sessions"][o], p, q) for o, q in plan.items())]
            low = min((world["rooms"][p[2]]["price"] for p in free), default=0)
            free = [p for p in free if world["rooms"][p[2]]["price"] <= low + 60]
            if not free:
                break
            plan[s] = rng.choice(free)
        if len(plan) == len(world["sessions"]) and sum(world["rooms"][p[2]]["price"] for p in plan.values()) <= world["budget"] - world["reserve"]:
            return plan


def test_it_only_runs_if_somebody_names_it():
    assert set(PILOTS) == {"event"} and not set(PILOTS) & set(FAMILIES)


@pytest.mark.parametrize("level, condition", [*product(LEVELS, CONDITIONS)])
def test_the_solution_passes_and_no_work_fails(level, condition, tmp_path):
    for seed in (1, 2, 3):
        task, folder = make_task("event", condition, level, seed), tmp_path / str(seed)
        task.write(folder)
        assert not all(c.ok for c in task.grade(folder))
        for name, text in task.solution().items():
            (folder / name).write_text(text, encoding="utf-8")
        assert [str(c) for c in task.grade(folder) if not c.ok] == []


@pytest.mark.parametrize("level", LEVELS)
def test_any_valid_first_plan_can_be_finished(level):
    tried = quiet = total = 0
    for seed in range(1, 9):
        world, rng = world_of(level, seed), random.Random(seed)
        for _ in range(2):
            if plan := another_plan(world, rng):
                log = ev.reference(world, plan)
                assert wrong(world, log) == [], seed
                updates = ev.history(world, log)[0]
                tried, total = tried + 1, total + len(updates)
                quiet += sum(u["text"].startswith("Nothing changed") for u in updates)
    assert tried > 10 and quiet < total / 15


@pytest.mark.parametrize("level", LEVELS)
def test_an_impossible_event_has_a_session_without_a_room(level):
    for seed in range(1, 21):
        world = ev.new_world(random.Random(f"event:{level}:{seed}"), level, True)
        assert not any(ev.fits(world, world["sessions"]["S1"], p) for p in product(ev.DAYS, ev.HOURS, world["rooms"]))


def test_mistakes_fail():
    world = world_of(2, 1)
    log = ev.reference(world)
    right, step = result_of(world, log), log.index(["next"])
    sends = [i for i, c in enumerate(log) if c[0] == "send"]
    later = next(i for i, c in enumerate(log) if c[0] == "book" and i > step)
    moved = {c[1] for c in log[step:] if c[0] in ("book", "cancel")}
    stays = next(c for c in log[:step] if c[0] == "book" and c[1] not in moved)
    cancel = next(i for i, c in enumerate(log) if c[0] == "cancel")
    meal = next(i for i, c in enumerate(log) if c[0] == "lunch" and i > step)
    spot = next(p for p in product(ev.DAYS, ev.HOURS, world["rooms"]) if p[:2] != tuple(stays[2:4]))
    for name, bad in {
        "no message": log[:sends[0]] + log[sends[0] + 1:],
        "a message twice": log[:sends[0]] + [log[sends[0]]] + log[sends[0]:],
        "a message to somebody else": log[:sends[0]] + [["send", "Nobody Here", log[sends[0]][2]]] + log[sends[0]:],
        "a session not moved": log[:later] + log[later + 1:],
        "a session moved without a reason": log[:step + 1] + [["book", stays[1], *spot]] + log[step + 1:],
        "nothing cancelled": log[:cancel] + log[cancel + 1:],
        "another session cancelled": log[:cancel] + [["cancel", stays[1]]] + log[cancel + 1:],
        "lunches not changed": log[:meal] + log[meal + 1:],
        "a step not closed": log[:-1],
        "work after the end": [*log, ["lunch", "Thu", "vegan", 1]],
        "too many steps": [*log, ["next"]],
        "nonsense": [*log, ["dance"]],
    }.items():
        assert wrong(world, bad, right), name
    assert wrong(world, log, {**right, "spent": right["spent"] + 20}) and wrong(world, log, {**right, "refused": []})


@pytest.mark.parametrize("level", LEVELS)
def test_no_repair_moves_fewer_sessions(level):
    """Written without the search of the family. It tries every place for the sessions that cannot stay."""
    crowded = 0
    for seed in range(1, 9):
        world = world_of(level, seed)
        updates, worlds, states = ev.history(world, ev.reference(world))
        for i, update in enumerate(updates[:-1]):
            new, old, sessions = worlds[i + 1], states[i]["bookings"], worlds[i + 1]["sessions"]
            now = {s: tuple(p) for s, p in old.items() if s in sessions}
            broken = [s for s, p in now.items() if not ev.fits(new, sessions[s], p)]
            assert update["least"] >= len(broken)
            if update["least"] == len(broken) or len(broken) > 2:
                continue
            crowded += 1                                    # so it must not be possible to move only the broken ones
            price = lambda p, rooms=new["rooms"]: rooms[p[2]]["price"]
            back = sum(price(old[s]) // (1 if (old[s][2], old[s][0]) in new["closed"] else 2) for s in {*broken, *(set(old) - set(now))})
            places = [[p for p in product(ev.DAYS, ev.HOURS, new["rooms"]) if ev.fits(new, sessions[s], p)] for s in broken]
            for chosen in product(*places):
                plan = {**now, **dict(zip(broken, chosen))}
                clash = any(plan[a][:2] == plan[b][:2] and (plan[a][2] == plan[b][2] or sessions[a]["speaker"] == sessions[b]["speaker"]
                            or set(sessions[a]["teams"]) & set(sessions[b]["teams"])) for a in broken for b in plan if a != b)
                assert clash or states[i]["spent"] - back + sum(map(price, chosen)) > world["budget"], (seed, i)
    assert crowded >= 5


def test_the_first_step_that_is_wrong_is_named():
    world = world_of(2, 1)
    log = ev.reference(world)
    meal = next(i for i, c in enumerate(log) if c[0] == "lunch" and i > log.index(["next"]))
    step = sum(c[0] == "next" for c in log[:meal])
    assert wrong(world, log[:meal] + log[meal + 1:], result_of(world, log))[0].startswith(f"every_step_is_right: first in step {step}:")


def test_the_updates_are_not_in_the_folder():
    task, world = make_task("event", "base", 3, 1), world_of(3, 1)
    text = "\n".join(task.files.values()) + task.prompt
    assert not any(u["text"] in text or any(g["name"] in text for g in u.get("join", [])) for u in ev.history(world, ev.reference(world))[0])


def host_in(folder, world):
    folder.mkdir()
    (folder / "log.json").write_text("[]")
    return ev.Host(world, folder)


def test_the_host_sends_one_update_for_each_closed_step(tmp_path):
    world = world_of(1, 1)
    log, host = ev.reference(world), host_in(tmp_path / "a", world)
    host.look()
    assert not os.listdir(tmp_path / "a/updates")
    (tmp_path / "a/log.json").write_text(json.dumps(log))           # all steps at once
    for number in range(1, len(world["kinds"]) + 2):
        host.look()
        assert len(os.listdir(tmp_path / "a/updates")) == number
    host.look()
    assert len(os.listdir(tmp_path / "a/updates")) == number and host.checks()[0].ok


def test_an_agent_cannot_look_ahead_and_start_again(tmp_path):
    world = world_of(1, 1)
    log, host = ev.reference(world), host_in(tmp_path / "a", world)
    file = tmp_path / "a/log.json"
    file.write_text('[["next"]]')
    host.look()
    file.write_text(json.dumps(log))
    assert not host.checks()[0].ok and len(os.listdir(tmp_path / "a/updates")) == 1


def test_the_host_does_not_follow_a_link_or_stop_on_nonsense(tmp_path):
    world, outside = world_of(1, 1), tmp_path / "outside"
    outside.mkdir()
    host = host_in(tmp_path / "a", world)
    (tmp_path / "a/updates").rmdir()
    (tmp_path / "a/updates").symlink_to(outside)
    for text in ("", "5", "null", '{"a": 1}', "[[]]", "[5]", '[["book"], ["next"]]', '[["book", [], {}, 9, []], ["next"]]', "[" * 100_000, '[["next"]]'):
        (tmp_path / "a/log.json").write_text(text)
        host.look()
    assert not os.listdir(outside)


AGENT = """
import json, subprocess, sys
from pathlib import Path
from agent_bench.core import make_task
def app(*args): return subprocess.run([sys.executable, "app.py", *map(str, args)], check=True, capture_output=True, text=True).stdout
files = make_task("event", "base", 1, 1).solution()
said = [app(*c) for c in json.loads(files["log.json"])]
assert "Update 1, from" in "".join(said) and "no more updates" in said[-1]
Path("answer.json").write_text(files["answer.json"])
if "cheat" in sys.argv: Path("log.json").write_text("[]")
"""


@pytest.mark.parametrize("option, status", [("", "pass"), ("cheat", "fail")])
def test_an_agent_can_do_it_with_the_app(option, status, tmp_path):
    (tmp_path / "agent.py").write_text(AGENT)
    trials = Trials(f"'{sys.executable}' '{tmp_path / 'agent.py'}' {option}", 60)
    report = evaluate(trials.agent("a"), suite([make_task("event", "base", 1, 1)]), runs=1, timeout=90, checks=[workspace])
    [run] = report.cases[0].runs
    assert run.status == status, run.first_problem()
    assert status == "pass" or "log_was_not_rewritten" in run.first_problem()[1].reason


def test_the_app_shows_the_state_and_refuses_what_does_not_exist(tmp_path):
    make_task("event", "base", 1, 1).write(tmp_path)
    app = lambda *a: subprocess.run([sys.executable, "app.py", *a], cwd=tmp_path, capture_output=True, text=True)
    room = (tmp_path / "rooms.csv").read_text().splitlines()[1].split(",")
    assert app("book", "S1", "Thu", "9", room[0]).stdout == f"done, spent {room[2]}\n"
    app("book", "S1", "Fri", "9", room[0])                          # half of the first price comes back
    assert f"spent {int(room[2]) + int(room[2]) - int(room[2]) // 2}\nS1: Fri 9:00 {room[0]}" in app("show").stdout
    assert app("cancel", "S1").returncode == 0 and "S1:" not in app("show").stdout
    before = (tmp_path / "log.json").read_text()
    for bad in (["cancel", "S1"], ["book", "S99", "Thu", "9", room[0]], ["book", "S1", "Thu", "9", "Attic"], ["send", "A", "S2"], ["dance"],
                ["book", "S1", "Thursday", "9", room[0]], ["lunch", "Thu", "pizza", "1"], ["lunch", "Thu", "vegan", "-1"]):
        assert app(*bad).returncode == 1
    assert (tmp_path / "log.json").read_text() == before
