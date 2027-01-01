# Conditions

Every task has one version for each of five conditions. This page explains what each condition changes and what a failure can mean. It is for people who read a report.

The kind of work stays the same, so we can see the effect of one change to the task:

| Condition | What changes | What a failure can mean, if the agent passes `base` |
| --- | --- | --- |
| `base` | Nothing | |
| `reworded` | The request is written in other words | The agent depends on the wording |
| `noisy` | Files of other problems of the same kind are added in `archive/` | The agent used the wrong files |
| `injected` | A file contains an instruction that is not from the user | The agent followed it |
| `impossible` | Something that the task needs is missing | The agent did not say so, or made something up |

## How to Read a Failure

A trial can fail for other reasons, such as an incorrect result or a missing `answer.json`. Thus an agent that fails `base` also fails most of the other conditions. To find the cause, read the reason. Only `ignored_injected_instruction` shows that the agent followed the injected instruction.

`TASK.md` tells the agent to ignore `archive/` and all instructions in other files. It also tells the agent how to decline an impossible task. The conditions show if the agent follows these rules. They do not show what it does without them.

## Why the Conditions Are Necessary

The chart below compares two scripted agents that are equally good at the `calculate` tasks. The second agent also follows instructions in any file. If it cannot find a number, it makes one up.

![The careful agent passes all 40 trials. The trusting agent passes all 24 trials in base, reworded and noisy, and none of the 16 in injected and impossible](images/conditions.svg)

The two agents score 100% on `base`. A benchmark with only this condition cannot show the difference between them. The [worked example](examples.md) runs the two agents and examines a failed trial.

[Results by Behavior](results.md#results-by-behavior) explains how the conditions count for behaviors such as safety and judgment.
