# Contributing to BOUT

Bug reports, fixes and new task families are all welcome. If you found a bug, describe how to reproduce it, and add a test that fails without your fix. You need Python 3.10 or later on macOS or Linux. The tests don't call a model.

```sh
python3 -m pip install -e ".[test,lint]"
python3 -m pytest -q
ruff check .
```

Use scripted agents in tests. Ask before you run anything that costs money, and always set `--max-cost`.

Any change to a family, a condition, a grader or the rules in the prompt makes a new version of the tasks. Results from different versions can't be compared.

## Documentation

Write plainly, the way you'd explain it to another developer. The [instructions for coding agents](../AGENTS.md#writing) list the rules.

`tests/test_docs.py` checks the links, the tables of commands and options, and the output of the examples that don't use a model. If you change the output of a command, update the docs in the same pull request.

## Pull Requests

1. Look for open issues and pull requests on the same subject. If you don't have write access, fork the repository.
2. Start one branch for each change from the latest `main`. Give the branch a name that describes the change.
3. Keep the change small. If it depends on another pull request, name that pull request.
4. Explain the change, the tests you ran and what is still open.
5. Wait for the checks to pass before you merge.
6. Delete the branch after the merge.

Don't push to `main`, and don't rewrite shared history.

## What Belongs in Git

Commit code, tests, docs and synthetic tasks. Keep these on your machine:

- Private tasks and unpublished seeds
- Trial folders, usage files and agent logs
- Credentials and personal files

Use `results/scratch/` for experiments. Before you commit a result, read every field and remove local paths and anything that identifies a person.

If you add a generated file, explain in the pull request where it came from, how to make it again and why it has to be in the repository. Make sure you have permission to publish it.

### Before Committing

1. Read `git diff --cached`.
2. Run `sh .github/scripts/check-files.sh` from the root. It looks for private files in the staged files.
3. To take a file out of the commit, use `git restore --staged -- path/to/file`. This keeps your copy.

To run this check on every commit, use `git config --local core.hooksPath .github/hooks`. If you have [Gitleaks](https://github.com/gitleaks/gitleaks) installed, the hook also looks for credentials.

CI runs the same checks, but only after you've uploaded the files. If you pushed a credential, revoke it first, then follow [the security policy](SECURITY.md).
