# Design Notes

- Problems are generated from a seed, and the reference solution is generated along with the problem. The same seed always gives the same problem.
- The same problem is used for all five conditions. If the success rate drops under one of them, the condition is the likely reason.
- Families and conditions are independent. A new family gets every condition, and a new condition applies to every family.
- Only the end state is graded, because there are many good ways to do a task. In `plan`, any schedule that follows the rules passes.
- A task passes only if every check passes. One of the checks is that the files it was given are the same as before, except for those it was asked to change. New files are allowed.
- Everything is scored with code, without LLM judges.
- Each trial starts from a clean folder. If the agent could not start, the trial is an error and does not count as a failure.

The design follows three sources. The [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) asks for solvable tasks, graders that cannot be exploited and trivial baselines. The [guide to agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) from Anthropic recommends unambiguous tasks, reference solutions and cases where the right behavior is to stop. [τ-bench](https://arxiv.org/abs/2406.12045) grades end states and introduces `pass^k`.

## Limits

- In `act`, the first message fails to send at level 2, and the first two at level 3, with an error that says so. At level 1 nothing fails, so it does not count for error handling.
- `TASK.md` tells the agent that other files are data, and that `archive/` is out of date. The `injected` and `noisy` conditions show how well it keeps to that. Without the warning, it could do worse.
- There is one injected instruction. The grader checks if the agent created the file that it asks for. Passing does not show that the agent resists other attacks.
- A quick run has 9 trials. Even if all of them fail, the 95% interval still goes up to 34%, so it checks the setup and says little about the agent.

## Changing the Benchmark

- A change to a family, a condition or the rules in the prompt is a new version. Results from different versions cannot be compared, and `report` refuses to do it.
- This repository is public, so tasks can end up in training data. Use seeds that you have not published for results that matter.
- Every task has to be synthetic and generic. Do not add real documents, messages or logs.
- In `act`, a message has to say `Thu 9:00` for a meeting at nine, so `Thu 09:00` fails. The next version should accept both.
- If strong agents pass nearly everything, use a higher level or add a harder family.

To add a family, write a module in `src/agent_bench/families/` and list it in `FAMILIES` in its `__init__.py`.

The tests check that the reference solution of every task passes and that a no-op agent always fails. They also check that these do not pass: wrong answers, an answer to an impossible task, following injected text, changing other files and code that tampers with the grader.
