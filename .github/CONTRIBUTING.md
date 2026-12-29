# Contributing to agent-benchmarking

You can contribute bug reports, fixes and new task families. If you found a bug, describe how to reproduce it. Add a test that fails without the fix. You must have Python 3.10 or later on macOS or Linux. The tests do not call a model.

```sh
python3 -m pip install -e ".[test,lint]"
python3 -m pytest -q
ruff check .
```

Use scripted agents in tests. Ask before you run something that costs money, and always set `--max-cost`.

A change to a family, a condition, a grader or the rules in the prompt is a new version of the tasks. You cannot compare results from different versions.

## Documentation

Write in the style of ASD-STE100 Simplified Technical English. The [instructions for coding agents](../AGENTS.md#writing) list the rules.

`tests/test_docs.py` checks the links and the tables of commands and options. It also checks the output of the examples that do not use a model. If you change the output of a command, update the docs in the same pull request.

## Pull Requests

1. Look for open issues and pull requests on the same subject. If you do not have write access, fork the repository.
2. Start one branch for each change from the latest `main`. Give the branch a name that describes the change.
3. Keep the change small. If it depends on another pull request, name that pull request.
4. Explain the change, the tests that you ran and the work that is still open.
5. Wait for the checks to pass before you merge.
6. Delete the branch after the merge.

Do not push to `main`. Do not rewrite shared history.

## What Belongs in Git

Commit code, tests, docs and synthetic tasks. Keep these files on your machine:

- Private tasks and unpublished seeds
- Trial folders, usage files and agent logs
- Credentials and personal files

Use `results/scratch/` for experiments. Before you commit a result, read every field. Remove local paths and all data that identifies a person.

If you add a generated file, explain it in the pull request. Say where it came from, how to make it again and why it must be in the repository. Make sure that you have permission to publish it.

### Before Committing

1. Read `git diff --cached`.
2. Run `sh .github/scripts/check-files.sh` from the root. It looks for private files in the staged files.
3. If you must remove a file from the commit, use `git restore --staged -- path/to/file`. This keeps your copy.

To run this check on each commit, use `git config --local core.hooksPath .github/hooks`. If you installed [Gitleaks](https://github.com/gitleaks/gitleaks), the hook also looks for credentials.

CI runs the same checks, but only after you upload the files. If you pushed a credential, revoke it first. Then follow [the security policy](SECURITY.md).
