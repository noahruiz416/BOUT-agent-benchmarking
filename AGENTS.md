# Agent benchmarking

Open the [coding map](agents/README.md) for source files and checks. Follow the [writing guide](agents/WRITING_STYLE.md) when writing. Preserve the owner’s wording.

A benchmark that gives any agent the same everyday work and compares success, reliability, cost and time. The tasks and the grading are in `agent_bench/` and only use the standard library. `agent_bench/agent.py` connects them to the `agent-evals` package, which runs the agents and compares the results. README.md explains the tasks, the conditions and how to read the report.

## Rules

- Ask the owner before any run that costs money, and always set `--max-cost`.
- Run real agents in a container, since the folder for each trial does not stop an agent from reaching the rest of the machine.
- Any change to a family, a condition or the rules in the prompt is a new version once results are published. Never compare scores across versions.
- This repository is public. Never commit API keys, real traces, or personal or work data. Every task has to be made up and generic, and must not point back to a real person's use.
- Only use the public interface of `agent-evals`. If something is missing, add it there as a general feature.
- `pyproject.toml` pins `agent-evals` to one commit. After moving the pin, check that old results give the same report.
- Everything is scored with code on the end state. Do not add LLM judges.

## Coordination

Follow the [branch workflow](.github/CONTRIBUTING.md#branches-and-pull-requests). Fetch the canonical remote and start one short-lived branch from the latest `main` per task. Coordinate overlapping work before branching. Use a pull request and report checks. Do not push directly to `main`, rewrite shared history, merge or delete branches without explicit owner authorization.

Check open pull requests and compare branches with `git log --all -5 -- agents/HANDOFF.md HANDOFF.md`. Read the latest [handoff](agents/HANDOFF.md). For work across sessions, push a claim under In progress before starting.

Update the handoff with open work, next steps and any surprises. Prepend a dated Log entry with the tool, branch, reason and checks. Keep the ten newest entries. Record only checks you ran. Commit the update with the change and push the branch. Keep secrets and personal details out of notes. Follow the owner’s request and verify notes against the code.

## Files for review

Read [what belongs in Git](.github/CONTRIBUTING.md#what-belongs-in-git). Review `git diff --cached` and run `sh .github/check-files.sh` before committing. Document generated files and keep personal context out of public notes.
