# Instructions for Coding Agents

BOUT (Benchmark Of Unified Tasks) gives every agent the same everyday tasks and compares their success, reliability, cost and time. The [README](README.md) explains the tasks and the conditions. The [design notes](docs/design.md) give the reasons for the design, and the [contributor guide](.github/CONTRIBUTING.md) covers pull requests and what belongs in Git.

## Rules

- BOUT is the name of the project. The repository is `BOUT-agent-benchmarking`. The package and the command keep the name `agent-bench`. Don't rename them.
- A change to a family, a condition, a grader or the rules in the prompt makes a new version of the tasks. Never compare scores from different versions.
- `agent-evals` is the package from [SPAR](https://github.com/noahruiz416/SPAR-agent-evals) that runs the trials and builds the reports. The behaviors have the same names and meanings as there. `behaviors` in `src/agent_bench/agent.py` shows which tasks count for each behavior.
- Code scores the end state of every task. Don't add LLM judges.
- Use only the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. If you change the pin, check that old results give the same report.
- Every task must be synthetic and generic. Never commit API keys, real traces, or personal or work data.
- Run real agents in a container. Each trial's folder doesn't keep the agent away from the rest of the machine.
- Ask before you start a run that costs money, and always set `--max-cost`.
- If a user can see a change, add it to [CHANGELOG.md](CHANGELOG.md). `src/agent_bench/__init__.py` has the version of the package and the version of the tasks.

## Where Things Are

- `core.py` has the conditions, the rules in the prompt and the checks for every task. Each kind of work is a module in `families/`.
- `sandbox.py` limits what the module of a `code` task can do. `families/code.py` uses it.
- `agent.py` runs a command in a folder and gives the result to agent-evals.
- `resume.py` completes a run that stopped early.
- `__main__.py` has the command line.
- `init` writes the script in `starter/`, and `instructions.md` as the `AGENTS.md` of the new folder. If you change the contract of the script or a command, change these files too.

## Writing

These rules are for the docs, docstrings, error messages, commits and pull requests. They follow the [humanizer](https://github.com/blader/humanizer) skill. If you have it installed, use it on any prose you write.

- Write plainly, as you'd explain it to another developer. Be concise, technical and exact. Contractions are fine.
- Lead with what something is or does. Skip run-ups such as "This page explains", and closing lines that repeat the paragraph.
- Join short sentences that belong together. Don't start one sentence after another with the same word.
- Use "is", "has" and everyday verbs. Avoid sales language, slogans, emoji, em dashes and words such as "seamless", "robust" and "powerful".
- Only write "not X but Y" when a reader could really expect X.
- Use the same word for the same thing. The project is BOUT, the command is `agent-bench`, and [Tasks](docs/tasks.md) defines family, problem, task and trial. Headings name the topic.
- Give the exact number. Keep limits, warnings and uncertainty as strong as they are. Say what doesn't work and what wasn't tested.
- Describe a task family at a high level: the work in one line, with no list of its files or checks. Those belong in Tasks.

## Checks

Run these commands from the root with Python 3.10 or later, on macOS or Linux. They don't call a model.

- `pip install -e ".[test,lint]"` installs the package, `agent-evals`, pytest and ruff. To also test the LangChain examples and the notebook, use `".[test,lint,langchain,notebooks]"`.
- `python -m pytest` and `ruff check .` must pass.
- `agent-bench run --quick --name nothing --agent true --out results/scratch/nothing.json` checks the runner with an agent that does nothing. The score must be 0%.
