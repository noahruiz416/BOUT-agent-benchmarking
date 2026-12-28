# Contributing to Agent Benchmarking

If you found a bug, describe how to reproduce it and add a test that fails without the fix. You need Python 3.10 or later on macOS or Linux, and the tests do not call a model.

```sh
python3 -m pip install -e ".[test]"
python3 -m pytest -q
```

Use scripted agents in tests, not real ones. Ask before you run anything that costs money, and always set `--max-cost`.

A change to a family, a condition or the rules in the prompt needs a new version, since results from different versions cannot be compared.

## Pull requests

1. Look for open issues and pull requests on the same subject. If you do not have write access, fork the repository.
2. Start one branch per change from the latest `main`, with a name that describes the change.
3. Keep the change small. If it depends on another pull request, name it.
4. Explain what changed, which tests you ran and what is still open. Wait for the checks to pass before merging.

Do not push to `main` or rewrite shared history. Delete the branch after it is merged.

## What belongs in Git

Commit code, tests, docs and synthetic tasks. Private tasks, trial folders, usage files, unpublished seeds, agent logs, credentials and personal files stay on your machine.

Use `results/scratch/` for experiments. Before you move a result into a versioned folder such as `results/v1/`, read every field and take out raw output, local paths and anything that identifies a person. Only publish what others need to repeat the comparison: the versions of the benchmark and the agent, the command without credentials, the number of runs, the cost limit and if every run finished.

If you add a generated file, say in the pull request where it came from, how to make it again and why it has to be in the repository. Check that you are allowed to publish it.

### Before committing

Read `git diff --cached`, and run `sh .github/scripts/check-files.sh` from the root. It checks every staged file against the ignore rules, including files that were added with `git add -f`. If it finds a private file, `git restore --staged -- path/to/file` takes it out of the commit and keeps your copy.

To run this on each commit, use `git config --local core.hooksPath .github/hooks`. Read the hook first, and check that you do not already have a hooks path. If [Gitleaks](https://github.com/gitleaks/gitleaks) is installed, the hook also looks for credentials in the staged changes. `gitleaks git --redact --log-opts="--all"` checks the whole local history, and `sh .github/scripts/test-files.sh` tests the rules themselves.

CI runs the same checks, though only after the files are uploaded, and it cannot recognize every private record. If a credential reached Git, revoke it first and then follow [the security policy](SECURITY.md).
