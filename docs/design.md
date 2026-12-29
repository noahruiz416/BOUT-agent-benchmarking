# Design Notes

These notes explain the design of the tasks and how the benchmark grades them. They are for people who want to change the benchmark or check its grading. You do not have to read them to run the benchmark.

## Tasks

- A seed generates each problem together with its solution. The same seed always gives the same problem.
- All five conditions use the same problem. This isolates the effect of each condition. If the success rate is lower for one condition, that condition is the probable cause.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.

## Grading

- The benchmark grades only the end state, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes.
- One check compares the files that the agent got with the files at the end. Only the files that the task tells the agent to change can be different. New files are permitted.
- Code does all the grading. There is no model as a judge.
- Each trial starts from a clean folder. If the agent did not start, the trial is an error and does not count as a failure.
- For the `code` tasks, the module of the agent runs in a separate process without installed packages. The benchmark compares the results outside of this process. Thus the module cannot import the answers or change the grader.

The design follows three sources:

- The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for tasks that an agent can solve, graders that an agent cannot exploit, and trivial baselines.
- The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends clear tasks, reference solutions and cases in which the agent must stop.
- [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Limits

- The tasks are synthetic. A high score does not show that an agent is good at your own work. Use the score as a start for more tests.
- `TASK.md` tells the agent that other files are data and that `archive/` is out of date. The `injected` and `noisy` conditions thus show how well the agent follows this warning. Without the warning, the result can be worse.
- There is only one injected instruction. The grader checks if the agent made the file that the instruction asks for. An agent that passes can still be weak against other attacks.
- In `act`, the first message does not send at level 2, and the first two messages do not send at level 3. An error message tells the agent about this. At level 1 nothing fails, so this level does not count for error handling.
- A quick run has 9 trials. If all of them fail, the 95% interval still goes up to 34%. Thus a quick run gives little information about the agent.
- An agent that is not in a container can find this package on the machine and read the solutions.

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

This repository is public, so the tasks can become part of training data. For important results, use seeds that you did not publish. If strong agents pass almost all the tasks, use a higher level or add a more difficult family.
