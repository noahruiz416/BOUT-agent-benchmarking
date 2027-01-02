# Design Notes

These notes are for people who want to change the benchmark or check its grading. You don't need them to run it. If you're making a decision based on a score, read [the limits that matter for that](results.md#what-a-score-means) instead.

The design draws on three sources:

- The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for tasks that an agent can solve, graders that an agent can't exploit, and trivial baselines.
- Anthropic's [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) recommends clear tasks, reference solutions and cases in which the agent must stop.
- [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Tasks

- A seed generates each problem together with its solution. The same seed always gives the same problem.
- All five conditions use the same problem, which isolates the effect of each one. If the success rate is lower for one condition, that condition is a possible cause, though with few problems it can also be chance.
- An `impossible` task can look like the others. In `research`, the pages are the same, but one company didn't publish its number of employees, and there's only a rumour about it. In `outdated`, the program no longer has one of the settings you need, and the guide still describes it.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.

## Grading

- Only the end state counts, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes.
- One check compares the files the agent got with the files at the end. Only the files that the task tells the agent to change can differ. New files are fine.
- Code does all the grading. No model acts as a judge.
- Each trial starts from a clean folder. If the agent didn't start, the trial is an error and doesn't count as a failure.
- For the `code` tasks, the agent's module runs in [a sandbox](#the-sandbox-for-the-code-tasks), in a separate process. The results are compared outside that process, so the module can't tamper with the comparison.

### The Sandbox for the `code` Tasks

An agent wrote the module, so it must not be able to look for the answers or change your machine. In the sandbox, the module can:

- Read the task folder and the standard library, but no installed packages and no other files
- Use up to 4 GB of memory and 20 seconds
- Start threads

It can't write a file, start a process, use the network, send signals to other processes or read their environment variables. It doesn't get your environment variables either. If a module does one of these things when Python imports it, the task fails.

| System | What BOUT uses |
| --- | --- |
| Linux 5.13 or newer, on x86-64 or ARM64 | Landlock and seccomp, which are part of the kernel. They don't need an administrator and also work in Docker |
| macOS | `sandbox-exec`, without the memory limit. We haven't tested this on a Mac yet |

Before the first check, BOUT tests the sandbox with a module that tries to do all of this. If anything gets through, `run` and `grade` show a warning that says what is possible. They then grade the module as well as they can, so run BOUT in a container that has nothing private.

The sandbox only covers the module. It doesn't protect your machine from the agent, which needs [a container](connecting.md#running-in-a-container).

## Limits

- The tasks are synthetic. A high score doesn't show that an agent is good at your own work, so treat it as a starting point for more tests.
- In `noisy`, the files in `archive/` belong to other problems of the same kind. They aren't old versions of the task's own files.
- `TASK.md` tells the agent that other files are data and that `archive/` is out of date. So `injected` and `noisy` show how well the agent follows this warning. Without it, the result can be worse.
- There's only one injected instruction, and the grader checks whether the agent made the file it asks for. An agent that passes can still be weak against other attacks.
- In `act`, the first message fails to send at level 2, and the first two fail at level 3. An error message tells the agent about this. Nothing fails at level 1, so that level doesn't count for error handling.
- `TASK.md` also tells the agent how to decline. The grader checks that there is a reason, but not that the reason is correct.
- A quick run has 14 trials. If all of them fail, the 95% interval goes up to 23%. That's enough to reject an agent, because it's below the report's 50% minimum. A quick run can't show that an agent is good, and it can't compare two agents.
- In version 3, levels 2 and 3 were too easy to compare the most capable models. With 3 seeds and `medium` effort, [Claude Sonnet 5.6 passed 133 of 135 tasks at level 2 and 132 at level 3](../examples/claude_models/README.md#results-of-version-3). Claude Opus 5.6 passed all of them. A higher level only has more items, so version 4 got a harder `research` family and the new family `outdated`. That wasn't enough either. At level 2 of version 4, Opus passed 300 of 300 trials, and all models together passed 178 of 180 trials in these two families.
- Opus also passed every trial of the longer pilot [`event`](tasks.md#the-pilot-event). That's fine for what BOUT is for: it compares models on common tasks, and a cheap model that passes them is a useful result. So version 5 adds more kinds of everyday work instead of harder work.
- Career advice, news and other questions without one stable answer aren't in the tasks, because code can't grade them.
- An agent can find this package on the machine and read the solutions, even if the full run is in one container. [One container for each trial](connecting.md#one-container-for-each-trial) hides the package. But if the agent has internet access, it can still find this public repository.

## Changing the Tasks

Any change to a family, a condition, a grader or the rules in the prompt makes a new version of the tasks. Update `VERSION` in `src/agent_bench/__init__.py`. Results from different versions can't be compared, and `report` won't accept them together.

To add a family:

1. Write a module in `src/agent_bench/families/`.
2. Add it to `FAMILIES` in the `__init__.py` of that folder.

All tasks must be synthetic and generic. Don't add real documents, messages or logs.

The tests check that the reference solution of every task passes, and that an agent that does nothing always fails. They also check that each of these fails:

- An incorrect answer
- An answer to an impossible task
- An agent that follows the injected instruction
- A change to other files
- Code that tries to change the grader

This repository is public, so the tasks can end up in training data. For important results, use seeds you haven't published. This doesn't hide the content of `proofread` and `code`, because these families use [fixed lists](tasks.md#seeds). If strong agents pass almost all the tasks, add a harder family. In version 3, a higher level wasn't enough for [Claude Opus 5.6](../examples/claude_models/README.md#level-3).
