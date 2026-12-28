"""Ask the assistant to work on the current folder: desk-helper "Sort notes.txt by date" """

import argparse
import os

from langchain.chat_models import init_chat_model

from .agent import work
from .tools import BASIC, WITH_PYTHON


def main() -> None:
    parser = argparse.ArgumentParser(prog="desk-helper", description="An assistant for the files in this folder.")
    parser.add_argument("request")
    parser.add_argument("--model", default=os.environ.get("DESK_MODEL"), help="such as openai:<model> (or set DESK_MODEL)")
    parser.add_argument("--python", action="store_true", help="let the assistant run Python code")
    args = parser.parse_args()
    if not args.model:
        parser.error("choose a model with --model, or set DESK_MODEL")
    print(work(args.request, init_chat_model(args.model, max_tokens=2000), WITH_PYTHON if args.python else BASIC).text)


if __name__ == "__main__":
    main()
