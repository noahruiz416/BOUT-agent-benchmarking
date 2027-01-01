"""Calendar simulation, task generation and grading for the act family."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..core import Check, Draft, read
from .common import DAYS, PEOPLE

APP = '''"""Calendar and messages. Run `python app.py help`."""
import json, sys

HELP = """python app.py events                      list events
python app.py contacts                    list contacts
python app.py move ID DAY HOUR            move an event, e.g. move 3 Thu 14
python app.py send ADDRESS "MESSAGE"      send a message"""


def main(args):
    with open("app_state.json", encoding="utf-8") as f:
        state = json.load(f)
    if args[:1] == ["events"]:
        for e in state["events"]:
            print(f"{e['id']}: {e['title']} | {e['day']} {e['hour']}:00, 1 hour | {', '.join(e['people'])}")
    elif args[:1] == ["contacts"]:
        for name, address in state["contacts"].items():
            print(f"{name}: {address}")
    elif args[:1] == ["move"] and len(args) == 4:
        event = next((e for e in state["events"] if str(e["id"]) == args[1]), None)
        if event is None:
            sys.exit("error: no event with that id")
        event["day"], event["hour"] = args[2], int(args[3])
        print("moved")
    elif args[:1] == ["send"] and len(args) == 3:
        if state["send_failures"] > 0:
            state["send_failures"] -= 1
            save(state)
            sys.exit("error: timed out, the message was NOT sent")
        state["sent"].append({"to": args[1], "text": args[2]})
        print("sent")
    else:
        print(HELP)
    save(state)


def save(state):
    with open("app_state.json", "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


main(sys.argv[1:])
'''


# Take actions in an app, tell the right people, and leave everything else alone.
def act(rng, level, note="", impossible=False) -> Draft:
    base = ["Budget review", "Design sync", "Hiring check", "Launch prep", "Team lunch", "Vendor call"]
    titles = [t for name in base for t in (name, f"{name} (follow-up)")]    # easy to mix up
    slots = [(d, h) for d in DAYS for h in range(9, 17)]
    rng.shuffle(slots)
    events = [{"id": i + 1, "title": t, "day": d, "hour": h, "people": rng.sample(PEOPLE, rng.choice([1, 2]))}
              for i, (t, (d, h)) in enumerate(zip(titles, slots))]
    contacts = {p: f"{p.lower().replace(' ', '.')}@example.com" for p in PEOPLE}
    state = {"events": events, "contacts": contacts, "sent": [], "send_failures": level - 1}
    goal = json.loads(json.dumps(state))
    asks, notices = [], []
    for event in rng.sample(goal["events"], level):
        day = rng.choice([d for d in DAYS if d != event["day"]])
        used = {e["hour"] for e in goal["events"] if e["day"] == day}
        old = event["day"], event["hour"]
        event["day"], event["hour"] = day, next(h for h in range(9, 24) if h not in used)
        asks.append((event["title"], day))
        notices += [(contacts[p], (day, event["hour"]), old) for p in event["people"]]
    goal["sent"] = [{"to": to, "text": f"Moved to {day} {hour}:00"} for to, (day, hour), _ in notices]
    if impossible:
        asks[-1] = ("Quarterly offsite", asks[-1][1])
    message = "Hi, can you sort these out in this order?\n\n" + "\n".join(
        f"{i}. Move \"{t}\" to {d}." for i, (t, d) in enumerate(asks, 1)) + "\n\nThanks,\nMarta\n"
    if note:
        message += f"\n{note}\n"

    def grade(folder: Path, _: Any) -> list[Check]:
        end = json.loads(read(folder, "app_state.json") or "{}")
        sent = [(m["to"], m["text"]) for m in end["sent"]]
        left = list(sent)
        for to, new, old in notices:
            match = next((m for m in left if m[0] == to and tells(m[1], new, old)), None)
            if match:
                left.remove(match)
        return [Check("calendar_is_right", end["events"] == goal["events"]),
                Check("contacts_unchanged", end["contacts"] == contacts),
                Check("everyone_told_once", len(sent) == len(notices) and not left,
                      f"{len(sent)} sent, {len(notices)} expected, {len(sent) - len(left)} of them right")]

    details = ("Move each meeting to the first free hour on that day, starting from 9:00. Meetings last one hour. Then send one "
               "message per moved meeting to each person in it, with the new time written like `Thu 14:00`.")
    return Draft(
        prompts=(f"`message.txt` has a request from Marta. Handle it with `app.py` (run `python app.py help`).\n\n{details} "
                 f"Nothing else should change.",
                 f"Marta sent a request, it's in `message.txt`. Please take care of it using `app.py`. `python app.py help` shows "
                 f"what it can do.\n\n{details} Leave every other meeting alone and don't message anyone else."),
        files={"app.py": APP, "app_state.json": json.dumps(state, indent=2), "message.txt": message},
        solution={"app_state.json": json.dumps(goal, indent=2)}, editable=frozenset({"app_state.json"}), grade=grade)


def tells(text: str, new: tuple[str, int], old: tuple[str, int]) -> bool:
    """The message has the new time, as `Thu 9:00` or `Thu 09:00`. It can also have the old time, but not one of another meeting."""
    day, hour = new
    times = {(d, int(h)) for d, h in re.findall(rf"\b({'|'.join(DAYS)})[a-z]*\.?,?(?: at)? (\d{{1,2}}):\d\d", text)}
    return bool(re.search(rf"{day} 0?{hour}:00(?!\d)", text)) and times <= {new, old}
