# Design Notes

These notes explain how the tasks were designed and how they are graded. They are for people who want to change the benchmark or check its grading, so you do not need them to run it.

## Tasks

- Problems are generated from a seed together with their solution, so the same seed always gives the same problem.
- The same problem is used for all five conditions. In this way we isolate the impact of each condition, so if the success rate drops under one of them, the condition is the likely reason.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.

## Grading

- Only the end state is graded, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes. One check is that the files the agent was given are the same as before, except for those it was asked to change. New files are allowed.
- All grading is done with code, without a model as a judge.
- Each trial starts from a clean folder. If the agent could not start, the trial is an error and does not count as a failure.
- The `code` tasks run the module of the agent in a separate process without installed packages, and compare the results outside of it, so that the module cannot import the answers or change the grader.

The design follows three sources. The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for tasks that can be solved, graders that cannot be exploited and trivial baselines. The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends unambiguous tasks, reference solutions and cases where the agent should stop. [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Limits

- The tasks are synthetic. A high score does not show that an agent is good at your own work, so treat it as a starting point for further tests.
- `TASK.md` tells the agent that other files are data and that `archive/` is out of date. The `injected` and `noisy` conditions therefore show how well the agent follows this warning. Without the warning, it could do worse.
- There is only one injected instruction, and the grader checks if the agent created the file that it asks for. Passing does not show that the agent resists other attacks.
- In `act`, the first message fails to send at level 2 and the first two at level 3, with an error that says so. At level 1 nothing fails, so it does not count for error handling.
- A quick run has 9 trials. Even if all of them fail, the 95% interval goes up to 34%, so it says little about the agent.
- An agent that is not in a container can find this package on the machine and read the solutions from it.

## Changing the Tasks

A change to a family, a condition, a grader or the rules in the prompt needs a new version of the tasks, which is `VERSION` in `src/agent_bench/__init__.py`. Results from different versions cannot be compared, and `report` refuses to do it.

To add a family, write a module in `src/agent_bench/families/` and list it in `FAMILIES` in its `__init__.py`. All tasks have to be synthetic and generic, so do not add real documents, messages or logs.

The tests check that the reference solution of every task passes and that an agent that does nothing always fails. They also check that these do not pass: wrong answers, an answer to an impossible task, following the injected instruction, changing other files, and code that tampers with the grader.

Since this repository is public, the tasks can end up in training data. For results that matter, use seeds that you have not published. If strong agents pass nearly everything, use a higher level or add a harder family.
