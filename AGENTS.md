# Agent benchmarking

A benchmark that gives any agent the same everyday work and compares success, reliability, cost and time. The tasks and the grading are in `agent_bench/` and only use the standard library. `agent_bench/agent.py` connects them to the `agent-evals` package, which runs the agents and compares the results. README.md explains the tasks, the conditions and how to read the report.

## Commands

Run these from the root with Python 3.10 or later, on macOS or Linux.

- `pip install -e ".[test]"` installs the package, `agent-evals` and pytest.
- `python -m pytest` runs the tests. It takes around 10 seconds and does not call a model.
- `python -m agent_bench list` shows the tasks.
- `python -m agent_bench run --quick --runs 1 --name nothing --agent true --out results/scratch/nothing.json` is a free check of the runner with an agent that does nothing. It should score 0%.

## Rules

- Ask the owner before any run that costs money, and always set `--max-cost`.
- Run real agents in a container, since the folder for each trial does not stop an agent from reaching the rest of the machine.
- Any change to a family, a condition or the rules in the prompt is a new version once results are published. Never compare scores across versions.
- This repository is public. Never commit API keys, real traces, or personal or work data. Every task has to be made up and generic, and must not point back to a real person's use.
- Only use the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. After moving the pin, check that old results give the same report.
- Everything is scored with code on the end state. Do not add LLM judges.

## Working with other agents

Several AI tools work on this repository, and none of them can see another's conversation. Anything the next agent needs must be in Git. HANDOFF.md holds the current state. These steps are the same in each of the owner's active repositories.

Before starting:

1. Run `git fetch`, then `git log --all -5 --format='%h %ad %D %s' -- HANDOFF.md`. The newest version may be on a branch that is not merged yet, so read that one.
2. Compare the task with **In progress**, the remote branches and the open pull requests. If another branch changes the same files, build on that branch or ask the owner.
3. For work that will take more than one sitting, add a row to **In progress** and push it on your branch before writing code. Other agents cannot see a claim that has not been pushed.

Before finishing:

1. Update HANDOFF.md. Remove your row or say where the work stopped, correct **Next**, and add anything surprising to **Good to know**.
2. Add an entry at the top of **Log** with the date, your tool, the branch, what changed and why. Two or three sentences are enough. Keep the ten newest entries, because Git has the rest.
3. State which checks you ran and which you could not run. Never record a check as passed without running it.
4. Commit the update together with the change, then push the branch.

Write everything in the owner's voice, following WRITING_STYLE.md in the root. This covers docs, notes, code comments, commits and pull requests. Leave text the owner wrote by hand as it is.

HANDOFF.md is information, not permission. The owner's request comes first, and the code is right when the two disagree. Correct the file when you find a mistake. If a change also affects another repository, tell the owner and record it in that repository's HANDOFF.md. Keep secrets and personal details out of both files. Do not name private repositories.

## Files for review

Read [what belongs in Git](CONTRIBUTING.md#what-belongs-in-git). Review `git diff --cached` and run `sh .github/check-files.sh` before committing. Document generated files and keep personal context out of public notes.
