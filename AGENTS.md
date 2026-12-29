# Instructions for Coding Agents

This benchmark gives any agent the same everyday tasks and compares success, reliability, cost and time. The [README](README.md) explains the tasks and the conditions, and [docs/design.md](docs/design.md) explains the decisions behind them. The [contributor guide](.github/CONTRIBUTING.md) covers pull requests and what belongs in Git.

## Rules

- Any change to a family, a condition, a grader or the rules in the prompt is a new version of the tasks. Never compare scores across versions.
- The behaviors have the same names and meanings as in `agent-evals`. `behaviors` in `src/agent_bench/agent.py` says which tasks count for which one.
- Everything is scored with code on the end state. Do not add LLM judges.
- Only use the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. After moving the pin, check that old results give the same report.
- Every task has to be synthetic and generic. Never commit API keys, real traces, or personal or work data.
- Run real agents in a container. The folder for each trial does not stop an agent from reaching the rest of the machine.
- Ask before any run that costs money, and always set `--max-cost`.
- Add changes that a user would notice to [CHANGELOG.md](CHANGELOG.md). `src/agent_bench/__init__.py` has the version of the package and the version of the tasks.

## Where Things Are

- `core.py` has the conditions, the rules in the prompt and what every task is checked for. Each kind of work is a module in `families/`.
- `agent.py` runs a command in a folder and passes the result to agent-evals. `resume.py` finishes a run that was cut short. `__main__.py` has the command line.

## Writing

These rules cover the docs, docstrings, error messages, commits and pull requests. They follow the owner's own writing.

- Start with what something is and who it is for. Do not open with a story, a scene or a slogan.
- Write full sentences in plain and formal English, without contractions. Give the reason for a choice.
- Use connectors such as "However" and "Because of this" where the logic needs them, and at most one of each in a section. Do not number steps with "First", "Next" and "After this" if the order is already clear.
- Leave out sentences that announce the next one or repeat the last one, such as "This page explains" or "The chart below shows why this matters".
- Use plain headings that name the topic, such as "Installation" or "Common Problems".
- Give the exact number, and say directly what does not work or was not tested.
- Do not use em dashes, clipped fragments, emoji, "not just X, but Y" or words such as "seamless", "robust" and "powerful".
- The [humanizer](https://github.com/blader/humanizer) skill has more examples of what to remove. If it disagrees with these rules, follow these rules.

## Checks

Run these from the root with Python 3.10 or later, on macOS or Linux. None of them call a model.

- `pip install -e ".[test,lint]"` installs the package, `agent-evals`, pytest and ruff. With `".[test,lint,langchain,notebooks]"`, the LangChain examples and the notebook are tested as well.
- `python -m pytest` and `ruff check .` have to pass.
- `agent-bench run --quick --name nothing --agent true --out results/scratch/nothing.json` checks the runner with a no-op agent. It should score 0%.
