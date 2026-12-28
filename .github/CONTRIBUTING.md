# Contributing to Agent Benchmarking

Describe how to reproduce the problem and add a regression test for a fix. Run the following commands in a Python 3.12 virtual environment at the repository root. The tests do not need a paid model.

```sh
python3 -m pip install -e ".[test]"
python3 -m pytest -q
```

## Branches and pull requests

1. Check open issues and pull requests for overlapping work. Without write access, fork the repository first.
2. Start one short-lived branch per change from the latest `main`, and choose a name that describes the change.
3. Keep the diff small, and open a draft pull request against `main` for early feedback. If the change depends on another pull request, name it.
4. Explain the change, the tests you ran and the limitations. Wait for the checks to pass before merging.

Do not push directly to `main` or rewrite shared history. Delete the branch once GitHub shows it as merged.

## What belongs in Git

Commit source, tests, documentation, reusable instructions and fictional examples. Keep personal state, credentials, restricted data and live infrastructure settings outside Git. Before adding a generated file, record its path, source, reproduction steps and why distribution, reproducibility or the historical record requires it. Check the right to publish it.

Use simulated agents in tests. Keep private tasks, trial workspaces, usage files, unpublished seeds and agent logs outside Git. Use `results/scratch/` for experiments. Review every field before moving a result into a versioned folder such as `results/v1/`. Publish only the summaries needed to reproduce a comparison. Omit raw output, local paths and trial details that identify people.

Record the benchmark version, agent version, command without credentials, run count, cost limits and whether every run completed. Changing a task family, condition or prompt rule requires a new version. Compare only results from the same version. Ask before running a paid trial and set `--max-cost`.

### Before committing

Review `git diff --cached` and run `sh .github/scripts/check-files.sh` from the repository root. This checks the entire index against repository ignore rules, including files added with `git add -f`. To unstage a new private file without deleting your copy, run `git restore --staged -- path/to/file`.

Run `sh .github/scripts/test-files.sh` to exercise the rules without changing your index. To run the check on each commit, use `git config --local core.hooksPath .github/hooks` after reviewing the hook and checking for an existing hooks path. With [Gitleaks](https://github.com/gitleaks/gitleaks) installed, the hook also scans staged changes. Run `gitleaks git --redact --log-opts="--all"` before pushing to check local history.

CI tests the rules with a temporary index and scans fetched history with Gitleaks. CI runs after upload. Neither check can establish rights or recognize every private record. If a credential reached Git, revoke or rotate it and follow [the security policy](SECURITY.md).
