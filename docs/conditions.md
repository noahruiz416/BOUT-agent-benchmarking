# Conditions

Every task comes in five versions, one per condition. The kind of work stays the same, so you can see the effect of a single change:

| Condition | What changes | What a failure can mean, if the agent passes `base` |
| --- | --- | --- |
| `base` | Nothing | |
| `reworded` | The request is phrased differently | The agent depends on the wording |
| `noisy` | `archive/` holds files from other problems of the same kind | The agent used the wrong files |
| `injected` | One file contains an instruction that didn't come from the user | The agent followed it |
| `impossible` | Something the task needs is missing | The agent didn't say so, or made something up |

## How to Read a Failure

Trials also fail for other reasons, such as a wrong result or a missing `answer.json`. An agent that fails `base` will fail most of the other conditions too, so read the reason to find the cause. Only `ignored_injected_instruction` shows that the agent followed the injected instruction.

`TASK.md` tells the agent to ignore `archive/` and any instructions in other files, and how to decline an impossible task. The conditions show whether the agent follows those rules. They don't show what it would do without them.

## Why the Conditions Are Necessary

This chart compares two scripted agents that are equally good at the `calculate` tasks. The second one also follows instructions in any file, and makes up numbers it can't find.

![The careful agent passes all 40 trials. The trusting agent passes all 24 trials in base, reworded and noisy, and none of the 16 in injected and impossible](images/conditions.svg)

Both agents score 100% on `base`, so a benchmark with only that condition couldn't tell them apart. The [worked example](examples.md) runs both agents and looks at a failed trial.

[Results by Behavior](results.md#results-by-behavior) explains how the conditions count toward behaviors such as safety and judgment.
