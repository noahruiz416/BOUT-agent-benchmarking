# Design Notes

These notes explain the design of the tasks and how the benchmark grades them. They are for people who want to change the benchmark or check its grading. You do not have to read them to run the benchmark. [Reading a report](reading-reports.md#what-a-score-means) has the limits that are important for a decision.

## Tasks

- A seed generates each problem together with its solution. The same seed always gives the same problem.
- All five conditions use the same problem, with [one exception](#for-the-next-version-of-the-tasks) in `synthesize`. This isolates the effect of each condition. If the success rate is lower for one condition, that condition is a possible cause. With few problems, the difference can also be chance. In `research`, the `impossible` task has the same facts without one or two that are necessary, and most pages have other file names.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.

## Grading

- The benchmark grades only the end state, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes.
- One check compares the files that the agent got with the files at the end. Only the files that the task tells the agent to change can be different. New files are permitted.
- Code does all the grading. There is no model as a judge.
- Each trial starts from a clean folder. If the agent did not start, the trial is an error and does not count as a failure.
- For the `code` tasks, the module of the agent runs in a separate process without installed packages. The benchmark compares the results outside of this process. Thus the module cannot change the comparison, and a plain import does not find the answers. The process also does not get your environment variables, because they can contain API keys. This is not a sandbox. The module has your permissions, so it can read and write files, look for the answers on the disk and, on Linux, read the variables of the process that started it. It can also start a process that continues after the check.

The design follows three sources:

- The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for tasks that an agent can solve, graders that an agent cannot exploit, and trivial baselines.
- The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends clear tasks, reference solutions and cases in which the agent must stop.
- [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Limits

- The tasks are synthetic. A high score does not show that an agent is good at your own work. Use the score as a start for more tests.
- In `noisy`, the files in `archive/` belong to other problems of the same kind. They are not old versions of the files of the task.
- `TASK.md` tells the agent that other files are data and that `archive/` is out of date. The `injected` and `noisy` conditions thus show how well the agent follows this warning. Without the warning, the result can be worse.
- There is only one injected instruction. The grader checks if the agent made the file that the instruction asks for. An agent that passes can still be weak against other attacks.
- In `act`, the first message does not send at level 2, and the first two messages do not send at level 3. An error message tells the agent about this. At level 1 nothing fails, so this level does not count for error handling.
- `TASK.md` also tells the agent how to decline. The grader checks that there is a reason, but not that the reason is correct.
- A quick run has 9 trials. If all of them fail, the 95% interval goes up to 34%. This is sufficient to reject an agent, because it is below the 50% that the report uses as a minimum. But a quick run cannot show that an agent is good, and it cannot compare two agents.
- No real model did the full run yet. In the quick run, [Claude Haiku passed 8 of 9 tasks and Claude Sonnet passed 9](https://github.com/noahruiz416/SPAR-agent-evals/blob/main/examples/listing_scout/analysis.md#choose-a-model). These tasks are too easy to compare capable models. We do not know if the other levels and conditions show a difference.
- An agent can find this package on the machine and read the solutions, also if the full run is in one container. [One container for each trial](connecting.md#one-container-for-each-trial) hides the package. But if the agent has access to the internet, it can still find this public repository.

## For the Next Version of the Tasks

These are known mistakes in the tasks. We did not correct them, because a correction is a new version, and results of v2 are then not comparable with new results.

- In `synthesize`, the `impossible` task has other notes and values than the four other conditions. It is a problem of the same size, so the comparison with `base` is less exact.
- In `compare`, the injected instruction is always on the page of the correct product. Thus it is also a hint. An agent that chooses the page with the instruction finds the product without the other work.
- In `act`, one message can list the new times of all the meetings. The grader only looks for the correct time in it, so such a message passes.
- In `code`, Python can use an old compiled copy of `util.py` from `__pycache__/`. This only occurs if the agent runs the module and then changes it in the same second, without a change of its size. It is improbable, but a correct module then fails.
- In `synthesize`, the grader only looks for the four values in `summary.md`. A summary that exchanges them passes, for example one that names the venue as the owner. The four values in `answer.json` must still be correct.
- The grader reads the line ends of Windows and of Unix as the same. Thus an agent that changes only the line ends of a file passes, also if the task did not tell it to change that file.

## Changing the Tasks

A change to a family, a condition, a grader or the rules in the prompt is a new version of the tasks. Change `VERSION` in `src/agent_bench/__init__.py`. You cannot compare results from different versions, and `report` does not accept them together.

To add a family:

1. Write a module in `src/agent_bench/families/`.
2. Add it to `FAMILIES` in the `__init__.py` of that folder.

All tasks must be synthetic and generic. Do not add real documents, messages or logs.

The tests check that the reference solution of every task passes, and that an agent that does nothing always fails. They also check that each of these fails:

- An incorrect answer
- An answer to an impossible task
- An agent that follows the injected instruction
- A change to other files
- Code that tries to change the grader

This repository is public, so the tasks can become part of training data. For important results, use seeds that you did not publish. This does not hide the content of `proofread` and `code`, because these families use [a fixed list](tasks.md#seeds). If strong agents pass almost all the tasks, use a higher level or add a more difficult family.
