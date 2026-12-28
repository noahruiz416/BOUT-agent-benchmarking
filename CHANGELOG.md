# Changelog

The package and the tasks have separate versions. Results can only be compared if the version of the tasks is the same.

## 1.1.0 (tasks v1)

- Added the `agent-bench` command. `python -m agent_bench` still works.
- Added diagrams, [worked examples](docs/examples.md) and two example agents, one of them for Claude Code.
- `--out` is now optional. Results go in `results/NAME.json`, and a run never replaces them unless you ask for it with `--out`.
- A mistake in an option or a file name now gives a short message, and no traceback.
- If an agent cannot be started, the output says where to find the reason.
- Two results with the same name can be told apart in a report.
- Fixed a crash when a run was stopped before the first trial finished.
- Moved the code to `src/`. The tasks are the same, so results from 1.0.0 can still be compared.

## 1.0.0 (tasks v1)

- First version, with nine families, five conditions and three levels.
