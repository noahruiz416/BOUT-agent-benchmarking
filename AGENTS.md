# Instructions for Coding Agents

BOUT (Benchmark Of Unified Tasks) gives all agents the same everyday tasks. It compares success, reliability, cost and time. The [README](README.md) explains the tasks and the conditions. The [design notes](docs/design.md) give the reasons for the design. The [contributor guide](.github/CONTRIBUTING.md) is about pull requests and the files that belong in Git.

## Rules

- BOUT is the name of the project. The repository is `BOUT-agent-benchmarking`. The package and the command keep the name `agent-bench`. Do not rename them.
- A change to a family, a condition, a grader or the rules in the prompt is a new version of the tasks. Never compare scores from different versions.
- The behaviors have the same names and meanings as in `agent-evals`. `behaviors` in `src/agent_bench/agent.py` shows which tasks count for each behavior.
- Code scores the end state of every task. Do not add LLM judges.
- Use only the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. If you change the pin, check that old results give the same report.
- Every task must be synthetic and generic. Never commit API keys, real traces, or personal or work data.
- Run real agents in a container. The folder for each trial does not prevent access to the rest of the machine.
- Ask before you start a run that costs money, and always set `--max-cost`.
- If a user can see a change, add it to [CHANGELOG.md](CHANGELOG.md). `src/agent_bench/__init__.py` has the version of the package and the version of the tasks.

## Where Things Are

- `core.py` has the conditions, the rules in the prompt and the checks for every task. Each kind of work is a module in `families/`.
- `sandbox.py` limits what the module of a `code` task can do. `families/code.py` uses it.
- `agent.py` runs a command in a folder and gives the result to agent-evals.
- `resume.py` completes a run that stopped early.
- `__main__.py` has the command line.
- `init` writes the script in `starter/`, and `instructions.md` as the `AGENTS.md` of the new folder. If you change the contract of the script or a command, also change these files.

## Writing

These rules are for the docs, docstrings, error messages, commits and pull requests. The owner asked for the style of ASD-STE100 Simplified Technical English. These rules are a summary of that style, and not a full check against the standard.

- Write short sentences. Use a maximum of 20 words for an instruction, and a maximum of 25 words for a description.
- Give one instruction in each sentence. Start it with the verb, such as "Run" or "Set".
- Put a condition before the instruction: "If the case fails, read the report."
- Use the active voice and simple tenses. Write "The command prints a table", and not "A table is printed".
- Use plain words, and use the same word for the same thing. Use "must" for a rule, "can" for a possibility and "I recommend" for advice.
- Use "because" for a reason and "but" for a contrast. Do not use "since", "however" or "therefore".
- Do not write more than six sentences in a paragraph. Use a list for steps or for more than three items.
- Do not use contractions, em dashes, emoji, slogans or words such as "seamless", "robust" and "powerful".
- Start with what something is and who it is for. Use plain headings that name the topic.
- Give the exact number. Say directly what does not work and what was not tested.

## Checks

Run these commands from the root with Python 3.10 or later, on macOS or Linux. They do not call a model.

- `pip install -e ".[test,lint]"` installs the package, `agent-evals`, pytest and ruff. To also test the LangChain examples and the notebook, use `".[test,lint,langchain,notebooks]"`.
- `python -m pytest` and `ruff check .` must pass.
- `agent-bench run --quick --name nothing --agent true --out results/scratch/nothing.json` checks the runner with an agent that does nothing. The score must be 0%.
