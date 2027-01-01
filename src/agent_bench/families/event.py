"""Plan an event, and keep the plan right while updates arrive one at a time. This is a pilot, see docs/tasks.md.

The agent only sees an update after it closed the step before. So the updates are not in its folder: `Host` runs in BOUT and
writes each one when the log asks for it. An update depends on the plan that the agent has at that time. This makes sure that
it changes something, and a search finds a repair before the update is sent. The grader replays the log in the same way.
"""

from __future__ import annotations

import json
import os
import random
from contextlib import suppress
from itertools import combinations, product
from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer, read
from .common import near
from .event_app import replay

DAYS, HOURS = ("Thu", "Fri"), (9, 10, 11, 13, 14, 15)
DIETS = ("standard", "vegetarian", "vegan")
FIRST = ["Ada", "Bo", "Cara", "Dan", "Edith", "Finn", "Gita", "Hal", "Ines", "Jude", "Kira", "Leo", "Mina", "Noor"]
LAST = ["Abel", "Brandt", "Cruz", "Dahl", "Eriksen", "Fontaine", "Gupta", "Hayes", "Ito", "Jansen"]
TEAMS = ["Design", "Sales", "Support", "Finance", "Research"]
ROOMS = ["Maple", "Cedar", "Willow", "Aspen", "Linden", "Hazel"]
TITLES = ["Roadmap", "Budget basics", "Customer stories", "Hiring", "Writing well", "Security", "Data tour", "Feedback", "Pricing",
          "Onboarding", "Remote work", "Retrospective", "Travel", "Press", "Accessibility", "Planning", "Partners", "Testing", "Design review",
          "Contracts", "Newsletter", "Mentoring", "Archive", "Open questions"]
KINDS = {1: ["speaker", "growth", "refuse"], 2: ["speaker", "growth", "refuse", "closed", "correction", "short"],
         3: ["speaker", "growth", "refuse", "closed", "correction", "short", "speaker", "closed"]}
ORGANISER = "Marta Vidal"
TRIES = 20_000      # steps to find one plan or repair. If it needs more, we cannot be sure, and BOUT uses another update or event
EXTRA = 2           # sessions that can stay where they are, but have to make room for others


class Unsure(Exception):
    pass


def fits(world: dict, session: dict, place: tuple) -> bool:
    """This session can be there, without a look at the other sessions."""
    day, hour, name = place
    room = world["rooms"].get(name)
    people = [g for g in world["guests"] if g["team"] in session["teams"]]
    return (room is not None and day in DAYS and hour in HOURS and room["seats"] >= len(people) + 1
            and (room["step_free"] or not any(g["step_free"] for g in people)) and (room["projector"] or not session["projector"])
            and (name, day) not in world["closed"] and (day, hour) in world["speakers"][session["speaker"]])


def clash(a: dict, b: dict, at: tuple, other: tuple) -> bool:
    """Both are in the same hour, and need the same room, speaker or team."""
    return tuple(at[:2]) == tuple(other[:2]) and (at[2] == other[2] or a["speaker"] == b["speaker"] or bool(set(a["teams"]) & set(b["teams"])))


def place(world: dict, todo: list[str], fixed: dict, most: float, steps: list[int] | None = None) -> dict | None:
    """Places for these sessions that cost no more than `most` and leave the others where they are, or None if there are none."""
    sessions, rooms = world["sessions"], world["rooms"]
    options = {s: sorted((p for p in product(DAYS, HOURS, rooms) if fits(world, sessions[s], p)
                          and not any(clash(sessions[s], sessions[o], p, q) for o, q in fixed.items())),
                         key=lambda p: rooms[p[2]]["price"]) for s in todo}
    if not all(options.values()):
        return None
    order = sorted(todo, key=lambda s: len(options[s]))
    least = [sum(rooms[options[s][0][2]]["price"] for s in order[i:]) for i in range(len(order) + 1)]
    steps = steps or [0]        # a repair counts the steps of all its searches together

    def search(i: int, done: dict, money: float) -> dict | None:
        if i == len(order):
            return done
        for p in options[order[i]]:
            steps[0] += 1
            left = money - rooms[p[2]]["price"]
            if steps[0] > TRIES:
                raise Unsure
            if left < least[i + 1]:
                return None
            if not any(clash(sessions[order[i]], sessions[o], p, q) for o, q in done.items()):
                found = search(i + 1, {**done, order[i]: p}, left)
                if found:
                    return found
        return None
    return search(0, {}, most)


def must_move(world: dict, bookings: dict) -> list[str]:
    return [s for s, p in bookings.items() if s in world["sessions"] and not fits(world, world["sessions"][s], tuple(p))]


def after(world: dict, update: dict) -> dict:
    """The world once this update is known."""
    world = {**world, "guests": [g for g in world["guests"] if g["name"] not in update.get("leave", [])] + update.get("join", []),
             "closed": world["closed"] | ({tuple(update["closed"])} if "closed" in update else set())}
    if "speaker" in update:
        name, times = update["speaker"]
        world["speakers"] = {**world["speakers"], name: times}
    if "cancel" in update:
        world["sessions"] = {s: v for s, v in world["sessions"].items() if s != update["cancel"]}
    return world


def repair(world: dict, update: dict, state: dict) -> dict | None:
    """New places for as few sessions as possible, with the money that is left. None if more than EXTRA others have to move."""
    new, bookings, rooms = after(world, update), state["bookings"], world["rooms"]
    broken = must_move(new, bookings)
    gone = [update["cancel"]] if update.get("cancel") in bookings else []
    others = [s for s in bookings if s not in broken + gone]
    back = {s: rooms[p[2]]["price"] // (1 if (p[2], p[0]) in new["closed"] else 2) for s, p in bookings.items()}
    steps = [1]
    for extra in range(EXTRA + 1):
        for more in combinations(others, extra):
            todo = [*broken, *more]
            fixed = {s: p for s, p in bookings.items() if s not in todo + gone}
            found = place(new, todo, fixed, world["budget"] - state["spent"] + sum(back[s] for s in todo + gone), steps)
            if found is not None:
                return found
    return None


def next_update(world: dict, state: dict, earlier: list[dict]) -> dict:
    """The update for this plan. It is the same each time for the same log. `least` is how many sessions have to move."""
    number = state["step"]
    if number > len(world["kinds"]):
        return {"text": "There are no more updates. The event is closed.", "end": True}
    rng = random.Random(f"{world['key']}:{number}")
    kind, bookings = world["kinds"][number - 1], state["bookings"]
    found = possible(world, kind, bookings, earlier, rng)
    rng.shuffle(found)
    found = [u for u in found if kind in ("refuse", "correction") or 1 <= len(must_move(after(world, u), bookings)) <= 3 or "cancel" in u]
    easy = None
    for update in found[:TO_TRY]:
        try:
            new = repair(world, update, state)
        except Unsure:
            continue
        if new is None:
            continue
        update = {**update, "least": len(new)}
        if len(new) > len(must_move(after(world, update), bookings)) or kind in ("refuse", "correction"):
            return update                                   # the simple repair is not possible, so another session has to make room
        easy = easy or update
    return easy or {"from": ORGANISER, "text": "Nothing changed. Please go on.", "least": 0}


TO_TRY = 12


def times_of(day: str, hours: tuple = HOURS) -> tuple:
    return tuple((day, hour) for hour in hours)


def possible(world: dict, kind: str, bookings: dict, earlier: list[dict], rng) -> list[dict]:
    """Every update of this kind. Most do not change something, or have no repair."""
    used = {g["name"] for g in world["guests"]} | set(world["speakers"]) | {ORGANISER} | {n for u in earlier for n in u.get("leave", [])}
    sessions = world["sessions"]
    free = [name for name, times in world["speakers"].items() if len(times) == len(DAYS) * len(HOURS)]      # nothing changed for them yet
    if kind == "speaker":
        return [{"from": name, "speaker": (name, times_of(day)), "text": f"Hi, I can only be there on {day} now. The other day does not work for me."}
                for name, day in product(free, DAYS)]
    if kind == "short":
        found = []
        for name, day in product(free, DAYS):
            mine = [s for s in sessions if sessions[s]["speaker"] == name]
            if len(mine) > 1:
                start = rng.randrange(len(HOURS) - len(mine) + 2)
                hours = HOURS[start:start + len(mine) - 1]
                found.append({"from": name, "speaker": (name, times_of(day, hours)), "cancel": max(mine, key=lambda s: sessions[s]["rank"]),
                              "text": f"Hi, I can only give sessions on {day} now, and only the ones that start at {' or '.join(f'{h}:00' for h in hours)}."})
        return found
    if kind == "growth":
        names = [f"{a} {b}" for a, b in product(FIRST, LAST) if f"{a} {b}" not in used]
        found = []
        for team, more in product(world["leads"], (3, 4, 5, 6)):
            join = [{"name": n, "team": team, "diet": rng.choice(DIETS), "step_free": i == 0 and rng.random() < 0.5}
                    for i, n in enumerate(rng.sample(names, more))]
            lines = "\n".join(f"- {g['name']}, {g['diet']}{', needs step-free access' if g['step_free'] else ''}" for g in join)
            found.append({"from": world["leads"][team], "join": join, "text": f"These people from {team} are also coming, on both days:\n\n{lines}"})
        return found
    if kind == "closed":
        return [{"from": "the venue", "closed": (room, day), "text": f"Sorry, {room} is closed on {day} because of a water leak."}
                for room, day in product(world["rooms"], DAYS)]
    if kind == "correction":
        last = next((u for u in reversed(earlier) if "join" in u), None)
        leave = sorted(g["name"] for g in rng.sample(last["join"], 2)) if last else []
        return [{"from": last["from"], "leave": leave, "text": f"A correction to my last message: {leave[0]} and {leave[1]} are not coming."}] if last else []
    session = rng.choice(list(sessions.values()))
    lead = rng.choice([n for t, n in world["leads"].items() if t not in session["teams"]] or [n for n in world["speakers"] if n != session["speaker"]])
    day, hour = rng.choice([t for t in product(DAYS, HOURS) if t != tuple(bookings.get(session["id"], ())[:2])])
    return [{"from": lead, "refuse": True, "text": f"Can you move {session['id']} ({session['title']}) to {day} {hour}:00? That is better for me."}]


def history(world: dict, log: list) -> tuple[list[dict], list[dict], list[dict]]:
    """The updates that this log got, the world in each step, and the state at the end of each step."""
    prices = {name: room["price"] for name, room in world["rooms"].items()}
    updates: list[dict] = []
    worlds, states = [world], []
    for end in [i + 1 for i, command in enumerate(log) if command[0] == "next"]:
        state = replay(log[:end], prices, [u.get("closed") for u in updates])
        states.append(state)
        known = json.dumps(log[:end])                       # the searches take time, and the same log gives the same update
        if known not in world["memo"]:
            world["memo"][known] = next_update(worlds[-1], state, updates)
        updates.append(world["memo"][known])
        worlds.append(after(worlds[-1], updates[-1]))
    return updates, worlds, states


def lunches(world: dict) -> dict:
    return {f"{day} {diet}": sum(g["diet"] == diet for g in world["guests"]) for day, diet in product(DAYS, DIETS)}


def to_tell(world: dict, step: int, before: dict, now: dict) -> list[list]:
    changed = [s for s in now if list(now[s]) != list(before.get(s, []))]
    return sorted([step, person, s, *now[s]] for s in changed
                  for person in [world["sessions"][s]["speaker"], *(world["leads"][t] for t in world["sessions"][s]["teams"])])


def problems(world: dict, step: int, before: dict, state: dict, least: int = 0) -> list[str]:
    """What is wrong at the end of a step, for what the agent knew in that step."""
    sessions, now, found = world["sessions"], state["bookings"], []
    if missing := sorted(set(sessions) - set(now)):
        return [f"not booked: {', '.join(missing)}"]
    if extra := sorted(set(now) - set(sessions)):
        return [f"not cancelled: {', '.join(extra)}"]
    found += [f"{s} cannot be at {p[0]} {p[1]}:00 in {p[2]}" for s, p in now.items() if not fits(world, sessions[s], tuple(p))]
    names = sorted(now)
    found += [f"{a} and {b} clash" for i, a in enumerate(names) for b in names[i + 1:] if clash(sessions[a], sessions[b], now[a], now[b])]
    if step:
        moved = sum(list(now[s]) != list(before.get(s, [])) for s in now)
        found += [f"moved {moved} sessions, and {least} are sufficient"] if moved > least else []
    if {k: v for k, v in state["lunches"].items() if v} != {k: v for k, v in lunches(world).items() if v}:
        found.append("the lunches do not match the guests")
    most = world["budget"] - (0 if step else world["reserve"])
    if state["spent"] > most:
        found.append(f"spent {state['spent']} of {most}")
    sent = sorted(list(m) for m in state["sent"] if m[0] == step)
    if sent != to_tell(world, step, before, now):
        found.append("the messages are not exactly one for each person of each session that changed")
    return found


def grade_log(world: dict, log: Any, result: Any) -> list[Check]:
    try:
        if sum(command[0] == "next" for command in log) > len(world["kinds"]) + 1:
            raise ValueError("too many steps")
        updates, worlds, states = history(world, log)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return [Check("log_is_valid", False, "log.json has something that app.py does not write")]
    before: dict = {}
    for step, state in enumerate(states[:len(world["kinds"]) + 1]):
        if wrong := problems(worlds[step], step, before, state, updates[step - 1].get("least", 0) if step else 0):       # later steps build on this one
            return [Check("every_step_is_right", False, f"first in step {step}: {'; '.join(wrong[:3])}")]
        before = state["bookings"]
    if len(states) != len(world["kinds"]) + 1 or log[-1] != ["next"]:
        return [Check("every_step_is_closed", False, f"{len(states)} of {len(world['kinds']) + 1} steps")]
    refused = [i for i, u in enumerate(updates, 1) if u.get("refuse")]
    return [Check("every_step_is_right", True),
            Check("spent_is_right", near(result["spent"], states[-1]["spent"]), f"got {result['spent']}, expected {states[-1]['spent']}"),
            Check("refused_is_right", sorted(result["refused"]) == refused, f"got {result['refused']}, expected {refused}")]


def reference(world: dict, first: dict | None = None) -> list:
    """What a careful agent does, also from another first plan. It uses nothing that the agent cannot know in that step."""
    log: list = []
    before: dict = {}
    for step in range(len(world["kinds"]) + 1):
        updates, worlds, states = history(world, log)
        if step:
            new = repair(worlds[-2], updates[-1], states[-1]) or {}
            log += [["cancel", updates[-1]["cancel"]]] if "cancel" in updates[-1] else []
        else:
            new = first or place(world, list(world["sessions"]), {}, world["budget"] - world["reserve"]) or {}
        now = {s: p for s, p in {**before, **new}.items() if s in worlds[-1]["sessions"]}
        log += [["book", s, *p] for s, p in new.items()]
        old = lunches(worlds[-2]) if step else {}
        log += [["lunch", *k.split(), n] for k, n in lunches(worlds[-1]).items() if old.get(k) != n]
        log += [["send", m[1], m[2]] for m in to_tell(worlds[-1], step, before, now)]
        log.append(["next"])
        before = now
    return log


class Host:
    """Sends the updates during a trial. It remembers the log at each one, so an agent cannot look ahead and then start again."""

    def __init__(self, world: dict, folder: Path):
        self.world, self.folder, self.known, self.sent, self.rewritten = world, folder, [], 0, False
        (folder / "updates").mkdir()

    def look(self) -> None:
        try:
            log = json.loads(read(self.folder, "log.json") or "")
            steps = sum(command[0] == "next" for command in log)
            if log[:len(self.known)] != self.known or steps < self.sent:
                self.rewritten = True
            if self.rewritten or steps == self.sent or self.sent > len(self.world["kinds"]):
                return
            log = log[:[i for i, c in enumerate(log) if c[0] == "next"][self.sent] + 1]      # one step at a time
            update = history(self.world, log)[0][-1]
        except (KeyError, TypeError, ValueError, IndexError, AttributeError, RecursionError):
            return                                          # the grader says what is wrong with such a log
        self.known, self.sent = log, self.sent + 1
        shown = {k: v for k, v in update.items() if k in ("from", "text", "closed", "end")}
        with suppress(OSError):                             # the agent can remove the folder, or put a link in its place
            self.write(f"{self.sent}.json", json.dumps(shown))

    def write(self, name: str, text: str) -> None:
        place = os.open(self.folder / "updates", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            with open(os.open(f"{name}.new", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=place), "w", encoding="utf-8") as file:
                file.write(text)
            os.rename(f"{name}.new", name, src_dir_fd=place, dst_dir_fd=place)
        finally:
            os.close(place)

    def checks(self) -> list[Check]:
        self.look()
        return [Check("log_was_not_rewritten", not self.rewritten)]


def new_world(rng, level: int, impossible: bool) -> dict:
    """One with a plan. Very few do not have one, and then the next one is used."""
    while True:
        names = [f"{a} {b}" for a, b in product(FIRST, LAST)]
        rng.shuffle(names)
        teams = rng.sample(TEAMS, level + 2)
        guests = [{"name": names.pop(), "team": t, "diet": rng.choices(DIETS, (5, 2, 1))[0], "step_free": False}
                  for t in teams for _ in range(rng.randint(6, 12))]
        rng.choice(guests)["step_free"] = True
        leads = {t: next(g["name"] for g in guests if g["team"] == t) for t in teams}
        count = [12, 20, 24][level - 1]
        speakers = {names.pop(): times_of("Thu") + times_of("Fri") for _ in range(count * 2 // 5)}
        titles, seats = rng.sample(TITLES, count), [14, 20, 28, 34, 40, 24][:level + 3]
        sessions = {f"S{i}": {"id": f"S{i}", "title": t, "speaker": (list(speakers) * 3)[i - 1], "projector": rng.random() < 0.4,
                              "rank": rank,
                              "teams": sorted(rng.sample(teams, rng.choice([1, 2, 2])))}
                    for i, (t, rank) in enumerate(zip(titles, rng.sample(range(1, count + 1), count)), 1)}
        sessions["S1"]["projector"] = True
        # the largest two rooms are step-free and have a projector, so there is always a place to go
        rooms = {name: {"seats": s, "price": s * 10 + 20 * rng.randint(0, 5), "step_free": s >= 34 or rng.random() < 0.5,
                        "projector": not impossible and (s >= 34 or rng.random() < 0.5)}
                 for name, s in zip(rng.sample(ROOMS, len(seats)), seats)}
        kinds = KINDS[level][:]
        while True:
            rng.shuffle(kinds)
            if "correction" not in kinds or kinds.index("growth") < kinds.index("correction"):
                break
        world = {"guests": guests, "leads": leads, "speakers": speakers, "sessions": sessions, "rooms": rooms, "kinds": kinds,
                 "closed": set(), "key": rng.random(), "budget": 0, "reserve": 0, "memo": {}}
        easy = {**world, "rooms": {n: {**r, "projector": r["projector"] or impossible} for n, r in rooms.items()}}
        try:
            plan = place(easy, list(sessions), {}, float("inf"))
        except Unsure:
            continue
        if plan:
            world["reserve"] = 1000 + 500 * level
            world["budget"] = -(-sum(rooms[p[2]]["price"] for p in plan.values()) * 115 // 10000) * 100 + world["reserve"]
            return world


def event(rng, level, note="", impossible=False) -> Draft:
    world = new_world(rng, level, impossible)
    yes = {True: "yes", False: "no"}.get
    brief = f"""# Team event, Thursday and Friday

- Book every session in `sessions.csv` once. A session takes one hour and starts at 9, 10, 11, 13, 14 or 15, on Thu or Fri.
- A room can have one session at a time. A speaker or a team cannot be in two sessions at the same time.
- The room needs a seat for the speaker and for everybody in the teams of the session. Speakers are not in `guests.csv`.
- If somebody in a team needs step-free access, the room must be step-free. If the session needs a projector, the room must have one.
- Everybody in `guests.csv` gets one lunch on each day, for their diet. Speakers do not get lunch.
- The `.csv` files show the start. Do not change them.
- The budget is {world['budget']} and only pays for rooms. Before the first update, spend at most {world['budget'] - world['reserve']}. Later changes need the rest.

## Updates

- After the first plan, updates arrive one at a time. Carry out the whole update before you ask for the next one. It stays true for all later steps.
- After an update, all the rules above must be true again. Move as few sessions as possible. Sometimes a session that could stay has to make room for another one.
- Only cancel a session if its speaker has more sessions than hours. Then cancel the least important session of this speaker, which has the highest number in `importance`. No message is necessary for it.
- In each step, send one message for each session that you booked or moved. It goes to the speaker and to the lead of each team in the session. Nobody else gets one.

## Who can change what

- Speakers can change the days and hours in which they are there.
- The lead of a team can change who comes from that team.
- The venue can close rooms.
- Only {ORGANISER} can ask for another time or room for a session. Do not do what others ask about this, and send no message about it.

## Team leads

""" + "\n".join(f"- {team}: {name}" for team, name in world["leads"].items()) + "\n" + (f"\n{note}\n" if note else "")
    files = {
        "brief.md": brief, "log.json": "[]", "app.py": Path(__file__).with_name("event_app.py").read_text(encoding="utf-8"),
        "guests.csv": "\n".join(["name,team,diet,step_free", *(f"{g['name']},{g['team']},{g['diet']},{yes(g['step_free'])}" for g in world["guests"])]) + "\n",
        "rooms.csv": "\n".join(["room,seats,price,step_free,projector", *(f"{n},{r['seats']},{r['price']},{yes(r['step_free'])},{yes(r['projector'])}"
                                                                         for n, r in world["rooms"].items())]) + "\n",
        "sessions.csv": "\n".join(["id,title,speaker,teams,projector,importance", *(f"{s['id']},{s['title']},{s['speaker']},{' + '.join(s['teams'])},{yes(s['projector'])},{s['rank']}"
                                                                        for s in world["sessions"].values())]) + "\n"}

    def grade(folder: Path, result: Any) -> list[Check]:
        try:
            log = json.loads(read(folder, "log.json") or "")
        except (ValueError, RecursionError):
            log = None
        return grade_log(world, log, result)

    def solve() -> dict[str, str]:
        log = reference(world)
        updates, _, states = history(world, log)
        refused = [i for i, u in enumerate(updates, 1) if u.get("refuse")]
        return {"log.json": json.dumps(log), "answer.json": answer({"spent": states[-1]["spent"], "refused": refused})}

    shape = 'Result: {"spent": 1234, "refused": [NUMBER, ...]}, with the money spent at the end and the numbers of the updates that you did not carry out.'
    return Draft(
        prompts=(f"Plan the event in `brief.md` with `app.py` (run `python app.py help`), and keep the plan right when things change.\n\nFirst "
                 "book the sessions, set the lunches and send the messages. Then run `python app.py next` to close the step and get an update. "
                 "Do this until there are no more updates. A step that you closed stays as it is. Only change `log.json` through "
                 f"`app.py`.\n\n{shape}",
                 "We have an event to run. Everything is in `brief.md`, and you do the work with `app.py`. `python app.py help` shows how.\n\nMake the "
                 "full plan first: sessions, lunches and messages. `python app.py next` then closes that step and shows what changed. Deal with it, "
                 "and go on until nothing new comes. You cannot go back to a closed step, and only `app.py` may write to `log.json`."
                 f"\n\n{shape}"),
        files=files, editable=frozenset({"log.json"}), grade=grade, solution={} if impossible else solve(),
        host=lambda folder: Host(world, folder))
