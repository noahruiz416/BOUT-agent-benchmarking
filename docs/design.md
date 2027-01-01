# Design Notes

These notes explain the design of the tasks and how the benchmark grades them. They are for people who want to change the benchmark or check its grading. You do not have to read them to run the benchmark. [Reading a report](reading-reports.md#what-a-score-means) has the limits that are important for a decision.

The design follows three sources:

- The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for tasks that an agent can solve, graders that an agent cannot exploit, and trivial baselines.
- The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends clear tasks, reference solutions and cases in which the agent must stop.
- [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Tasks

- A seed generates each problem together with its solution. The same seed always gives the same problem.
- All five conditions use the same problem. This isolates the effect of each condition. If the success rate is lower for one condition, that condition is a possible cause. With few problems, the difference can also be chance. In `research`, the `impossible` task has the same pages, but one company did not publish its number of employees. There is only a rumour about it. In `outdated`, the program no longer has one of the settings that are necessary, and the guide still describes it.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.

## Grading

- The benchmark grades only the end state, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes.
- One check compares the files that the agent got with the files at the end. Only the files that the task tells the agent to change can be different. New files are permitted.
- Code does all the grading. There is no model as a judge.
- Each trial starts from a clean folder. If the agent did not start, the trial is an error and does not count as a failure.
- For the `code` tasks, the module of the agent runs in [a sandbox](#the-sandbox-for-the-code-tasks), in a separate process. The benchmark compares the results outside of this process, so the module cannot change the comparison.

### The Sandbox for the `code` Tasks

An agent wrote the module, so it must not be able to look for the answers or change your machine. In the sandbox, the module can:

- Read the folder of the task and the standard library, but no installed packages and no other files
- Use up to 4 GB of memory and 20 seconds
- Start threads

It cannot write a file, start a process, use the network, send signals to other processes or read their environment variables. It also does not get your environment variables. If a module does one of these things when Python imports it, the task fails.

| System | What BOUT uses |
| --- | --- |
| Linux 5.13 or newer, on x86-64 or ARM64 | Landlock and seccomp, which are parts of the kernel. They need no administrator and also work in Docker |
| macOS | `sandbox-exec`, without the limit for the memory. We did not test this on a Mac yet |

Before the first check, BOUT tests the sandbox with a module that tries to do these things. If one of them works, `run` and `grade` show a warning that says what is possible. They then grade the module as well as they can, so run BOUT in a container that has nothing private.

The sandbox is only for the module. It does not protect your machine from the agent, which needs [a container](connecting.md#running-in-a-container).

## Limits

- The tasks are synthetic. A high score does not show that an agent is good at your own work. Use the score as a start for more tests.
- In `noisy`, the files in `archive/` belong to other problems of the same kind. They are not old versions of the files of the task.
- `TASK.md` tells the agent that other files are data and that `archive/` is out of date. The `injected` and `noisy` conditions thus show how well the agent follows this warning. Without the warning, the result can be worse.
- There is only one injected instruction. The grader checks if the agent made the file that the instruction asks for. An agent that passes can still be weak against other attacks.
- In `act`, the first message does not send at level 2, and the first two messages do not send at level 3. An error message tells the agent about this. At level 1 nothing fails, so this level does not count for error handling.
- `TASK.md` also tells the agent how to decline. The grader checks that there is a reason, but not that the reason is correct.
- A quick run has 10 trials. If all of them fail, the 95% interval goes up to 31%. This is sufficient to reject an agent, because it is below the 50% that the report uses as a minimum. But a quick run cannot show that an agent is good, and it cannot compare two agents.
- In version 3, levels 2 and 3 were too easy to compare the most capable models. With 3 seeds and `medium` effort, [Claude Sonnet 5.6 passed 133 of 135 tasks at level 2 and 132 at level 3](../examples/claude_models/README.md#results-of-version-3). Claude Opus 5.6 passed all of them. A higher level only has more items. So version 4 has a more difficult `research` family and the new family `outdated`. This was not sufficient. At level 2 of version 4, Opus passed 300 of 300 trials, and 178 of 180 trials in these two families passed for all models together.
- The pilot [`event`](tasks.md#the-pilot-event) is longer, but it is also too easy for Opus. In the first pilot, all seven failures of the six runs started before the first update, and most were an incorrect number of lunches. In the second pilot, the repairs were more difficult, but Opus and Sonnet wrote programs that found them. Problems with exact rules are easy for an agent that writes good programs. I recommend that the next family needs decisions that a program cannot make from the files alone.
- An agent can find this package on the machine and read the solutions, also if the full run is in one container. [One container for each trial](connecting.md#one-container-for-each-trial) hides the package. But if the agent has access to the internet, it can still find this public repository.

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

This repository is public, so the tasks can become part of training data. For important results, use seeds that you did not publish. This does not hide the content of `proofread` and `code`, because these families use [fixed lists](tasks.md#seeds). If strong agents pass almost all the tasks, add a more difficult family. In version 3, a higher level was not sufficient for [Claude Opus 5.6](../examples/claude_models/README.md#level-3).
