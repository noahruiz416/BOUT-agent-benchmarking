"""Bookings for the event. Run `python app.py help`. It does not check if your plan follows the brief."""

import csv
import json
import os
import sys
import time
from pathlib import Path

DAYS, DIETS = ("Thu", "Fri"), ("standard", "vegetarian", "vegan")
HELP = """python app.py show                         show the bookings, lunches, messages and money
python app.py book SESSION DAY HOUR ROOM   book a room, or move a session, e.g. book S3 Thu 14 Maple
python app.py cancel SESSION               cancel a session. The app tells its people
python app.py lunch DAY DIET COUNT         set the number of lunches, e.g. lunch Thu vegan 4
python app.py send "NAME" SESSION          send a person the day, hour and room that the session has now
python app.py next                         close this step and get the next update

Each command is final. A message cannot be taken back. If you move a session, you pay for the new room and get back
half the price of the old one, or the full price if the venue closed that room on that day. The same is true if you cancel."""


def replay(log, prices, closed):
    """The state after these commands. `closed` has a list of (room, day) for each update."""
    state = {"step": 0, "bookings": {}, "lunches": {}, "sent": [], "spent": 0}
    for command in log:
        name, *args = command
        if name in ("book", "cancel"):
            session = args[0]
            old = state["bookings"].pop(session, None)
            if old:
                gone = {tuple(c) for c in closed[:state["step"]] if c}
                state["spent"] -= prices[old[2]] if (old[2], old[0]) in gone else prices[old[2]] // 2
            if name == "book":
                _, day, hour, room = args
                state["spent"] += prices[room]
                state["bookings"][session] = [day, hour, room]
        elif name == "lunch":
            state["lunches"][f"{args[0]} {args[1]}"] = args[2]
        elif name == "send":
            state["sent"].append([state["step"], *args, *state["bookings"][args[1]]])
        elif name == "next":
            state["step"] += 1
        else:
            raise ValueError(name)
    return state


def rows(name):
    with open(name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def update(number):
    return json.loads(Path("updates", f"{number}.json").read_text(encoding="utf-8"))


def main(args):
    log = json.loads(Path("log.json").read_text(encoding="utf-8"))
    updates = [update(n + 1) for n in range(sum(c[0] == "next" for c in log))]
    prices = {r["room"]: int(r["price"]) for r in rows("rooms.csv")}
    closed = [u.get("closed") for u in updates]
    sessions = {r["id"] for r in rows("sessions.csv")}
    state = replay(log, prices, closed)
    name, args = (args[0], args[1:]) if args else ("help", [])
    if name == "show" and not args:
        print(f"step {state['step']}, spent {state['spent']}")
        for session, (day, hour, room) in sorted(state["bookings"].items()):
            print(f"{session}: {day} {hour}:00 {room}")
        print("lunches:", json.dumps(state["lunches"]))
        for step, person, session, day, hour, room in state["sent"]:
            print(f"sent in step {step}: {person}, {session}, {day} {hour}:00 {room}")
        return
    if updates and updates[-1].get("end"):
        sys.exit("error: the event is closed, there are no more steps")
    if name == "book" and len(args) == 4 and args[0] in sessions and args[1] in DAYS and args[2].isdecimal() and args[3] in prices:
        command = ["book", args[0], args[1], int(args[2]), args[3]]
    elif name == "cancel" and len(args) == 1 and args[0] in state["bookings"]:
        command = ["cancel", *args]
    elif name == "lunch" and len(args) == 3 and args[0] in DAYS and args[1] in DIETS and args[2].isdecimal():
        command = ["lunch", args[0], args[1], int(args[2])]
    elif name == "send" and len(args) == 2 and args[1] in state["bookings"]:
        command = ["send", *args]
    elif name == "next" and not args:
        command = ["next"]
    elif name == "help":
        print(HELP)
        return
    else:
        sys.exit("error: this command, session, day, diet or room does not exist. Nothing changed. Run `python app.py help`")
    Path("log.json.new").write_text(json.dumps([*log, command]), encoding="utf-8")
    os.replace("log.json.new", "log.json")
    if name != "next":
        print("done, spent", replay([*log, command], prices, closed)["spent"])
        return
    for _ in range(300):
        if Path("updates", f"{len(updates) + 1}.json").exists():
            new = update(len(updates) + 1)
            print(new["text"] if new.get("end") else f"Update {len(updates) + 1}, from {new['from']}:\n\n{new['text']}")
            return
        time.sleep(0.1)
    sys.exit("error: no update came. Updates only come while `agent-bench run` runs this task")


if __name__ == "__main__":
    main(sys.argv[1:])
