# Instructions for coding agents

A benchmark that gives any agent the same everyday work and compares success, reliability, cost and time. The [README](README.md) explains the tasks and the conditions, and [docs/design.md](docs/design.md) the decisions behind them. The [contributor guide](.github/CONTRIBUTING.md) covers pull requests and what belongs in Git.

## Rules

- Any change to a family, a condition or the rules in the prompt is a new version once results are published. Never compare scores across versions.
- Use the terms that `agent-evals` defines in its [terminology](https://github.com/noahruiz416/agent-evals/blob/main/docs/terminology.md).
- The behaviors have the same names and meanings as in `agent-evals`. `behaviors` in `src/agent_bench/agent.py` says which tasks count for which one.
- Everything is scored with code on the end state. Do not add LLM judges.
- Only use the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. After moving the pin, check that old results give the same report.
- Every task has to be synthetic and generic. Never commit API keys, real traces, or personal or work data.
- Run real agents in a container, since the folder for each trial does not stop an agent from reaching the rest of the machine.
- Ask before any run that costs money, and always set `--max-cost`.
- Add changes that a user would notice to [CHANGELOG.md](CHANGELOG.md). `src/agent_bench/__init__.py` has the version of the package and the version of the tasks.

## Where to start

| Change | Files |
| --- | --- |
| Tasks, conditions and grading | [`src/agent_bench/core.py`](src/agent_bench/core.py) |
| One kind of work | its module in [`src/agent_bench/families`](src/agent_bench/families) |
| Running agents through `agent-evals` | [`src/agent_bench/agent.py`](src/agent_bench/agent.py) |
| Command line and report | [`src/agent_bench/__main__.py`](src/agent_bench/__main__.py) |

## Checks

Run these from the root with Python 3.10 or later, on macOS or Linux. None of them call a model.

- `pip install -e ".[test]"` installs the package, `agent-evals` and pytest. With `".[test,langchain]"`, the LangChain example is tested as well.
- `python -m pytest` runs the tests.
- `agent-bench run --quick --name nothing --agent true --out results/scratch/nothing.json` checks the runner with a no-op agent. It should score 0%.
