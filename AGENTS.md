# Instructions for coding agents

A benchmark that gives any agent the same everyday work and compares success, reliability, cost and time. The [README](README.md) explains the tasks, the conditions and how to read the report. The [contributor guide](.github/CONTRIBUTING.md) covers pull requests and what belongs in Git.

## Rules

- Any change to a family, a condition or the rules in the prompt is a new version once results are published. Never compare scores across versions.
- Use the terms that `agent-evals` defines in its [README](https://github.com/noahruiz416/agent-evals#terminology).
- The behaviors have the same names and meanings as in `agent-evals`. `behaviors` in `agent_bench/agent.py` says which tasks count for which one.
- Everything is scored with code on the end state. Do not add LLM judges.
- Only use the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. After moving the pin, check that old results give the same report.
- Every task has to be synthetic and generic. Never commit API keys, real traces, or personal or work data.
- Run real agents in a container, since the folder for each trial does not stop an agent from reaching the rest of the machine.
- Ask before any run that costs money, and always set `--max-cost`.

## Where to start

| Change | Files |
| --- | --- |
| Tasks, conditions and grading | [`agent_bench/core.py`](agent_bench/core.py) |
| One kind of work | its module in [`agent_bench/families`](agent_bench/families) |
| Running agents through `agent-evals` | [`agent_bench/agent.py`](agent_bench/agent.py) |
| Command line and report | [`agent_bench/__main__.py`](agent_bench/__main__.py) |

## Checks

Run these from the root with Python 3.10 or later, on macOS or Linux. None of them call a model.

- `pip install -e ".[test]"` installs the package, `agent-evals` and pytest.
- `python -m pytest` runs the tests.
- `python -m agent_bench run --quick --runs 1 --name nothing --agent true --out results/scratch/nothing.json` checks the runner with a no-op agent. It should score 0%.
