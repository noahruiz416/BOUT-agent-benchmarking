"""Lets agent-bench run the assistant: this script does one task, in the folder that the benchmark starts it in.

Everything the benchmark needs to know about the product is in this file. Options after the script name choose the
version to measure, so two versions are two commands.
"""

import argparse
import json
import os
from pathlib import Path

from langchain.chat_models import init_chat_model

from desk_helper.agent import work
from desk_helper.tools import BASIC, WITH_PYTHON

PRICE_IN, PRICE_OUT = None, None        # dollars per million tokens of your model. --max-cost needs them

parser = argparse.ArgumentParser()
parser.add_argument("--model", default=os.environ.get("DESK_MODEL"), required="DESK_MODEL" not in os.environ)
parser.add_argument("--python", action="store_true")
args = parser.parse_args()

reply = work(Path("TASK.md").read_text(encoding="utf-8"), init_chat_model(args.model, temperature=0.7, max_tokens=2000),
             WITH_PYTHON if args.python else BASIC)
print(*reply.steps, reply.text, sep="\n")          # the benchmark keeps this for the trials that fail

usage = {"tokens_in": reply.tokens_in, "tokens_out": reply.tokens_out}
if PRICE_IN is not None:
    usage["cost"] = (reply.tokens_in * PRICE_IN + reply.tokens_out * PRICE_OUT) / 1e6
Path(os.environ["BENCH_USAGE"]).write_text(json.dumps(usage))
