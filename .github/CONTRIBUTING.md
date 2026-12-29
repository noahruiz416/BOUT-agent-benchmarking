# Contributing to Agent Benchmarking

Bug reports, fixes and new task families are welcome. If you found a bug, describe how to reproduce it and add a test that fails without the fix. You need Python 3.10 or later on macOS or Linux, and the tests do not call a model.

```sh
python3 -m pip install -e ".[test]"
python3 -m pytest -q
```

Use scripted agents in tests. Ask before you run anything that costs money, and always set `--max-cost`.

A change to a family, a condition, a grader or the rules in the prompt needs a new version of the tasks, because results from different versions cannot be compared.

## Pull Requests

1. Look for open issues and pull requests on the same subject. If you do not have write access, fork the repository.
2. Start one branch per change from the latest `main`, with a name that describes the change.
3. Keep the change small. If it depends on another pull request, name it.
4. Explain what changed, which tests you ran and what is still open. Wait for the checks to pass before merging.

Do not push to `main` or rewrite shared history. Delete the branch after it is merged.

## What Belongs in Git

Commit code, tests, docs and synthetic tasks. Private tasks, trial folders, usage files, unpublished seeds, agent logs, credentials and personal files stay on your machine.

Use `results/scratch/` for experiments. Before you commit a result, read every field and take out local paths and anything that identifies a person.

If you add a generated file, say in the pull request where it came from, how to make it again and why it has to be in the repository. Check that you are allowed to publish it.

### Before Committing

Read `git diff --cached`, and run `sh .github/scripts/check-files.sh` from the root. It looks for private files among the staged ones. `git restore --staged -- path/to/file` takes one out of the commit and keeps your copy.

To run this on each commit, use `git config --local core.hooksPath .github/hooks`. If [Gitleaks](https://github.com/gitleaks/gitleaks) is installed, the hook also looks for credentials.

CI runs the same checks, but only after the files are uploaded. If a credential reached Git, revoke it first and then follow [the security policy](SECURITY.md).
