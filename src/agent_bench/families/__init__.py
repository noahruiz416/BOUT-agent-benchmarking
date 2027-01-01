"""The kinds of work the benchmark covers, with one module per family.

Each family builds a problem and its answer from a random generator, so there is no answer key to
leak and the same seed always gives the same problem. Signature:

    family(rng, level, note, impossible) -> Draft

`note` is text to place in a file the agent has to read. `impossible` removes something the task needs.
To add a family, write a module and list it in `FAMILIES`.
"""

from .act import act
from .calculate import calculate
from .code import code
from .compare import compare
from .edit import edit
from .event import event
from .explain import explain
from .outdated import outdated
from .pay import pay
from .plan import plan
from .probability import probability
from .proofread import proofread
from .research import research
from .spanish import spanish
from .synthesize import synthesize

FAMILIES = {"edit": edit, "synthesize": synthesize, "compare": compare, "research": research, "plan": plan,
            "calculate": calculate, "code": code, "act": act, "proofread": proofread, "outdated": outdated,
            "spanish": spanish, "probability": probability, "pay": pay, "explain": explain}
# New families that no real model did yet. They only run if --families names them, and they can change without a new version
PILOTS = {"event": event}
