# Coding map

Read the [repository rules](../AGENTS.md), then choose the row for your change. Consult the [handoff](HANDOFF.md) for current work and the [writing guide](WRITING_STYLE.md) for prose.

| Task | Start here |
| --- | --- |
| Task families | [`agent_bench/families.py`](../agent_bench/families.py), [`agent_bench/code_family.py`](../agent_bench/code_family.py) |
| Calendar tasks and shared data | [`agent_bench/calendar_family.py`](../agent_bench/calendar_family.py), [`agent_bench/fixtures.py`](../agent_bench/fixtures.py) |
| Scoring and trial setup | [`agent_bench/core.py`](../agent_bench/core.py) |
| Runner integration | [`agent_bench/agent.py`](../agent_bench/agent.py), [`pyproject.toml`](../pyproject.toml) |
| Regression tests | [`tests`](../tests) |

## Commands

Run these from the root with Python 3.10 or later, on macOS or Linux.

- `pip install -e ".[test]"` installs the package, `agent-evals` and pytest.
- `python -m pytest` runs the tests. It takes around 10 seconds and does not call a model.
- `python -m agent_bench list` shows the tasks.
- `python -m agent_bench run --quick --runs 1 --name nothing --agent true --out results/scratch/nothing.json` is a free check of the runner with an agent that does nothing. It should score 0%.
