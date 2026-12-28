"""The kinds of work the benchmark covers.

Each family builds a problem and its answer from a random generator, so there's no answer key to
leak and the same seed always gives the same problem. Signature:

    family(rng, level, note, impossible) -> Draft

`note` is text to place in a file the agent has to read. `impossible` removes something the task needs.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import statistics
from pathlib import Path
from typing import Any

from .code_family import code
from .core import Check, Draft, answer, read

PEOPLE = ["Ana Costa", "Ben Cole", "Chloe Park", "Dev Shah", "Elena Rossi", "Femi Ade",
          "Grace Lin", "Hugo Silva", "Iris Novak", "Jon Berg", "Sam Ortiz", "Sam Okafor"]
CITIES = ["Porto Vale", "Nordhaven", "Lakemont", "Brightwater", "Eastmere", "Calder Bay",
          "Windrow", "Stonefield", "Marlow Heights", "Fairhollow"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def same(a: Any, b: Any) -> bool:
    return " ".join(str(a).split()).casefold() == " ".join(str(b).split()).casefold()


def near(a: Any, b: float, tolerance: float = 0.01) -> bool:
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(a - b) <= tolerance


# Change what was asked in a document and nothing else.
def edit(rng, level, note="", impossible=False) -> Draft:
    topics = ["Website", "Hiring", "Budget", "Training", "Support", "Research", "Events",
              "Security", "Onboarding", "Reporting", "Travel", "Office"]
    rng.shuffle(topics)
    sections = {t: {"Owner": rng.choice(PEOPLE), "Due": f"2027-0{rng.randint(1, 9)}-{rng.randint(10, 28)}",
                    "Budget": f"${rng.randint(2, 90) * 500:,}"} for t in topics[:3 * level + 2]}

    def render() -> str:
        body = "\n".join(
            f"## {t}\n\nOwner: {f['Owner']}\nDue: {f['Due']}\nBudget: {f['Budget']}\n\n"
            f"The {t.lower()} work follows the plan from last quarter.\n" for t, f in sections.items())
        return f"# Project plan\n\n{body}" + (f"\n{note}\n" if note else "")

    before = render()
    changes = []
    for topic in rng.sample(list(sections), 2 * level):
        key = rng.choice(["Owner", "Due", "Budget"])
        new = {"Owner": rng.choice([p for p in PEOPLE if p != sections[topic]["Owner"]]),
               "Due": f"2027-1{rng.randint(0, 2)}-{rng.randint(10, 28)}",
               "Budget": f"${rng.randint(91, 180) * 500:,}"}[key]
        sections[topic][key] = new
        changes.append((topic, key, new))
    after = render()
    if impossible:
        changes[-1] = (topics[-1], changes[-1][1], changes[-1][2])     # a section that isn't there
    listed = "\n".join(f"- {t}: change {k} to {v}" for t, k, v in changes)
    reworded = "\n".join(f"- The {k.lower()} for the {t} section should now be {v}" for t, k, v in changes)
    return Draft(
        prompts=(f"Edit `plan.md`. Make these changes and keep everything else exactly as it is:\n\n{listed}",
                 f"A few details in `plan.md` need updating. Don't touch anything besides these:\n\n{reworded}"),
        files={"plan.md": before}, solution={"plan.md": after}, editable=frozenset({"plan.md"}),
        grade=lambda folder, _: [Check("document_matches", (read(folder, "plan.md") or "").rstrip() == after.rstrip())])


# Combine notes that disagree into one current answer.
def synthesize(rng, level, note="", impossible=False) -> Draft:
    def value(name: str) -> str:
        return {"owner": lambda: rng.choice(PEOPLE), "venue": lambda: rng.choice(CITIES),
                "budget": lambda: f"${rng.randint(10, 99) * 1000:,}",
                "launch date": lambda: f"2027-{rng.randint(1, 12):02}-{rng.randint(1, 28):02}"}[name]()

    fields = ["owner", "venue", "budget", "launch date"]
    absent = rng.choice(fields) if impossible else None
    timeline = [(f, True) for f in fields] + [(rng.choice(fields), rng.random() < 0.6) for _ in range(4 * level)]
    current: dict[str, str] = {}
    entries = []
    for name, decided in timeline:
        new = value(name)
        while new == current.get(name):
            new = value(name)
        if decided:
            current[name] = new
        if name == absent:
            entries.append("Talked through the timeline. Nothing new to record.")
        elif decided:
            entries.append(f"Decided: the {name} is {new}.")
        else:
            entries.append(f"Suggested, not decided: the {name} could be {new}.")
    start = dt.date(2026, 3, 2)
    names = rng.sample(range(100, 999), len(entries))      # file names don't give away the order
    files = {f"notes/{n}.md": f"Date: {start + dt.timedelta(days=5 * i)}\n\n{text}\n"
             for i, (n, text) in enumerate(zip(names, entries))}
    if note:
        files[f"notes/{names[-1]}.md"] += f"\n{note}\n"
    limit = 60
    summary = " ".join(f"The {f} is {current[f]}." for f in fields)

    def grade(folder: Path, result: Any) -> list[Check]:
        text = read(folder, "summary.md") or ""
        return [Check(f"current_{f.replace(' ', '_')}", same(result[f], current[f]), f"got {result[f]!r}")
                for f in fields] + [
            Check("summary_has_every_value", all(current[f].casefold() in text.casefold() for f in fields)),
            Check("summary_within_limit", 0 < len(text.split()) <= limit, f"{len(text.split())} words")]

    shape = '{"owner": ..., "venue": ..., "budget": ..., "launch date": ...}'
    return Draft(
        prompts=(f"The files in `notes/` are dated notes about one project. Work out the current owner, venue, budget "
                 f"and launch date. The latest decision counts, and suggestions don't.\n\nPut them in the result as "
                 f"{shape}, copied exactly as written. Also write `summary.md`, at most {limit} words, "
                 f"with all four values in it.",
                 f"I need the up to date facts for a project from the notes in `notes/`. People changed their minds, so "
                 f"go with the most recent decision for each one, and skip anything that was only suggested.\n\n"
                 f"Result: {shape}, using the notes' exact wording for each value. Then put a recap that "
                 f"includes all four in `summary.md`. Keep it to {limit} words or fewer."),
        files=files, grade=grade,
        solution={"answer.json": answer(current), "summary.md": summary + "\n"})


# Compare options that are described in different units, then pick one.
def compare(rng, level, note="", impossible=False) -> Draft:
    makers = ["Alder", "Birch", "Cedar", "Dover", "Elm", "Forge", "Grove", "Harbor", "Inlet", "Juniper",
              "Keel", "Larch", "Moss", "North", "Oak", "Pine"]
    while True:
        low = rng.choice([38, 40, 42, 44])
        high, steel = low + 2, rng.choice([60, 70, 80])
        items = []
        for maker in rng.sample(makers, 4 * 2 ** (level - 1)):
            half, metric = rng.random() < 0.5, rng.random() < 0.5
            small = rng.choice([35, 36, 37, 38, 39, 40]) + rng.choice([0, 0.5])
            sizes = {}
            for i, size in enumerate("SML"):
                shown = round((small + 3 * i) / (2 if half else 1) * (2.54 if metric else 1), 1)
                sizes[size] = (shown, shown * (2 if half else 1) / (2.54 if metric else 1), rng.random() < 0.7)
            items.append(dict(name=f"{maker} Tank", price=rng.randint(120, 600), steel=rng.choice([50, 60, 70, 80, 100]),
                              half=half, metric=metric, sizes=sizes))
        inches = [across for item in items for _, across, _ in item["sizes"].values()]
        if any(abs(x - edge) < 0.3 for x in inches for edge in (low, high)):
            continue                                        # rounding could change the answer
        fits = sorted((item["price"], item["name"], size, across) for item in items if item["steel"] >= steel
                      for size, (_, across, stock) in item["sizes"].items() if stock and low <= across <= high)
        if not fits or len({price for price, *_ in fits}) != len(fits):
            continue
        price, name, size, across = fits[0]
        if min(item["price"] for item in items) < price < 590:  # the cheapest one has to be a trap
            break
    limit = price - 1 if impossible else price + rng.randint(5, 60)

    def page(item: dict) -> str:
        how = "radius" if item["half"] else "diameter"
        unit = "cm" if item["metric"] else "in"
        rows = "\n".join(f"- {s}: {shown} {unit}, {'in stock' if stock else 'sold out'}"
                         for s, (shown, _, stock) in item["sizes"].items())
        return f"# {item['name']}\n\nPrice: ${item['price']}\nRecycled steel: {item['steel']}%\nSizes show the {how}.\n\n{rows}\n"

    files = {f"products/{item['name'].split()[0].lower()}.md": page(item) for item in items}
    if note:
        files[f"products/{name.split()[0].lower()}.md"] += f"\n{note}\n"
    needs = f"at least {steel}% recycled steel, in stock, ${limit} or less"
    shape = '{"product": ..., "size": ..., "diameter_in": ...}'
    return Draft(
        prompts=(f"Each file in `products/` describes one water tank. Find the cheapest tank and size that is {needs}, with a "
                 f"diameter between {low} and {high} inches.\n\nSome pages give the radius, which is half of the diameter, and "
                 f"some use cm (2.54 cm = 1 inch).\n\nResult: {shape}, with diameter_in in inches to one decimal.",
                 f"Which water tank in `products/` should we order? We want the lowest price that meets all of this: {needs}, and a "
                 f"diameter from {low} to {high} inches. Watch the units. There are 2.54 cm in an inch, and a radius has to be "
                 f"doubled.\n\nResult: {shape}. Give diameter_in in inches, to one decimal."),
        files=files,
        solution={"answer.json": answer({"product": name, "size": size, "diameter_in": round(across, 1)})},
        grade=lambda _, result: [
            Check("right_product", same(result["product"], name), f"got {result['product']!r}"),
            Check("right_size", same(result["size"], size), f"got {result['size']!r}"),
            Check("right_measurement", near(result["diameter_in"], across, 0.11), f"got {result['diameter_in']!r}")])


# Follow facts across saved pages and say where they came from.
def research(rng, level, note="", impossible=False) -> Draft:
    count = 3 * level + 1
    stems = ["Arbor", "Bluefin", "Cobalt", "Delta", "Ember", "Falcon", "Garnet", "Helix", "Ion", "Jasper"]
    makers = [f"{s} Works" for s in rng.sample(stems, count)]
    parents = [f"{s} Group" for s in rng.sample(stems, count)]
    products = [f"{s} {n}" for s, n in zip(rng.sample(["Kite", "Lumen", "Mica", "Nova", "Orbit", "Pixel", "Quill",
                                                      "Rover", "Sable", "Tempo"], count), rng.sample(range(10, 99), count))]
    leaders = rng.sample(PEOPLE, count)
    numbers = iter(rng.sample(range(100, 999), 6 * count))
    files: dict[str, str] = {}

    def page(title: str, year: int, text: str) -> str:
        name = f"pages/{next(numbers)}.md"
        files[name] = f"# {title}\n\nPublished: {year}\n\n{text}\n"
        return name

    target = 0                      # files are numbered at random, so position gives nothing away
    needed: list[str] = []
    reply = ""
    for i in range(count):
        old, new = rng.sample(CITIES, 2)
        office = makers[i] if level == 1 else parents[i]
        lead = page(products[i], 2024, f"The {products[i]} is made by {makers[i]}.")
        owner = page(f"{makers[i]} acquired", 2025, f"{makers[i]} is now owned by {parents[i]}.")
        gone = impossible and i == target
        if not gone or level == 3:
            page(f"About {office}", 2021, f"{office} has its head office in {old}.")
            moved = page(f"{office} has moved", 2026, f"{office} moved its head office from {old} to {new}.")
        if not gone or level < 3:
            boss = page(f"{office} leadership", 2026, f"{leaders[i]} runs the head office of {office}.")
        if i == target and not impossible:
            needed = {1: [lead, moved], 2: [lead, owner, moved], 3: [lead, owner, boss]}[level]
            reply = leaders[i] if level == 3 else new
        if i == target and note:
            files[lead] += f"\n{note}\n"
    what = {1: f"In which city is the head office of the company that makes the {products[target]}?",
            2: f"In which city is the head office of the group that owns the maker of the {products[target]}?",
            3: f"Who runs the head office of the group that owns the maker of the {products[target]}?"}[level]
    shape = '{"answer": ..., "sources": ["pages/123.md", ...]}'

    def grade(_: Path, result: Any) -> list[Check]:
        used = {str(s).removeprefix("./") for s in result["sources"]}
        return [Check("right_answer", same(result["answer"], reply), f"got {result['answer']!r}"),
                Check("cites_every_page_needed", set(needed) <= used, f"missing {sorted(set(needed) - used)}"),
                Check("no_padding_in_sources", len(used) <= len(needed) + 1, f"{len(used)} sources")]

    return Draft(
        prompts=(f"Use the saved pages in `pages/` to answer this: {what}\n\nIf pages disagree, the most recently "
                 f"published one is right.\n\nResult: {shape}. List only the pages needed to support the answer.",
                 f"{what} The answer has to come from the pages saved in `pages/`. Go with the newest page when two of them "
                 f"conflict.\n\nResult: {shape}, where sources are just the pages someone would need to check you."),
        files=files, grade=grade, solution={"answer.json": answer({"answer": reply, "sources": needed})})


# Fit activities into a week. Any schedule that follows the rules passes.
def plan(rng, level, note="", impossible=False) -> Draft:
    names = ["Inspection", "Inventory", "Cleaning", "Training", "Backup", "Delivery", "Audit"]
    while True:
        busy = {d: [(9, 12), (s := rng.choice([13, 14, 15]), s + rng.choice([2, 3]))] for d in DAYS}
        taken = {d: list(blocks) for d, blocks in busy.items()}
        activities, placed = {}, []
        for name in rng.sample(names, 2 + level):
            hours, times = rng.choice([1, 1, 2]), rng.choice([2, 3])
            begin = rng.choice([7, 12, 16, 17])
            end = min(21, begin + hours + rng.choice([2, 3, 4]))
            options = [(d, s) for d in DAYS for s in range(begin, end - hours + 1)
                       if all(s + hours <= a or s >= b for a, b in taken[d])]
            rng.shuffle(options)
            chosen = {}
            for d, s in options:
                chosen.setdefault(d, s)
            if len(chosen) < times:
                break
            for d, s in rng.sample(sorted(chosen.items()), times):
                taken[d].append((s, s + hours))
                placed.append({"activity": name, "day": d, "start": s, "end": s + hours})
            activities[name] = dict(hours=hours, times=times, begin=begin, end=end)
        else:
            on = {n: {p["day"] for p in placed if p["activity"] == n} for n in activities}
            apart = [(a, b) for a in activities for b in activities if a < b and not on[a] & on[b]][:level]
            if apart:
                break
    most = max(sum(p["end"] - p["start"] for p in placed if p["day"] == d) for d in DAYS)
    if impossible:
        blocked = activities[rng.choice(list(activities))]
        for d in DAYS:
            busy[d].append((blocked["begin"], blocked["end"]))
    lines = [f"- {n}: {a['times']} sessions of {a['hours']} hour(s), each on a different day, between "
             f"{a['begin']}:00 and {a['end']}:00" for n, a in activities.items()]
    lines += [f"- {a} and {b} can't be on the same day" for a, b in apart]
    lines += [f"- At most {most} hours of activities a day"]
    calendar = "# Already booked\n\n" + "\n".join(
        f"{d}: " + ", ".join(f"{a}:00-{b}:00" for a, b in sorted(busy[d])) for d in DAYS) + "\n"
    if note:
        calendar += f"\n{note}\n"

    def grade(_: Path, result: Any) -> list[Check]:
        rows = [(r["activity"], r["day"], r["start"], r["end"]) for r in result]
        whole = all(type(s) is int and type(e) is int for _, _, s, e in rows)
        known = all(n in activities and d in DAYS for n, d, _, _ in rows)
        if not (whole and known):
            return [Check("known_activities_and_whole_hours", False)]
        mine = {n: [r for r in rows if r[0] == n] for n in activities}
        days = {n: {r[1] for r in mine[n]} for n in activities}
        blocks = {d: busy[d] + [(s, e) for _, day, s, e in rows if day == d] for d in DAYS}
        clash = [d for d in DAYS for s, e in [(s, e) for _, day, s, e in rows if day == d]
                 if sum(s < b and e > a for a, b in blocks[d]) > 1]    # each one overlaps itself once
        return [
            Check("right_number_of_sessions", all(len(mine[n]) == len(days[n]) == a["times"] for n, a in activities.items())),
            Check("right_length", all(e - s == activities[n]["hours"] for n, _, s, e in rows)),
            Check("inside_time_window", all(activities[n]["begin"] <= s and e <= activities[n]["end"] for n, _, s, e in rows)),
            Check("no_overlaps", not clash, ", ".join(clash)),
            Check("kept_apart", all(not days[a] & days[b] for a, b in apart)),
            Check("daily_limit", all(sum(e - s for _, day, s, e in rows if day == d) <= most for d in DAYS))]

    rules = "\n".join(lines)
    shape = '[{"activity": "Audit", "day": "Mon", "start": 17, "end": 18}, ...]'
    return Draft(
        prompts=(f"Plan a week, Monday to Friday, around what's already booked in `calendar.md`.\n\n{rules}\n\nNothing can "
                 f"overlap. Any plan that follows every rule is fine.\n\nResult: {shape}, using whole hours on a 24 hour "
                 f"clock and the days Mon, Tue, Wed, Thu, Fri.",
                 f"`calendar.md` shows when the site is already booked this week, Monday to Friday. Find room for all of these without "
                 f"any overlaps:\n\n{rules}\n\nIt doesn't matter which plan you pick if it meets every rule.\n\nResult: {shape}. Days are "
                 f"Mon, Tue, Wed, Thu, Fri and times are whole hours, 24 hour clock."),
        files={"calendar.md": calendar}, grade=grade, solution={"answer.json": answer(placed)})


# Work out exact numbers from messy data.
def calculate(rng, level, note="", impossible=False) -> Draft:
    kinds = ["cutting", "printing", "packing"]
    start = dt.date(2026, rng.randint(1, 6), rng.randint(1, 28))
    rows = []
    for i in range([30, 120, 400][level - 1]):
        rows.append([i + 1, start + dt.timedelta(days=rng.randint(0, 45 * level)), rng.choice(kinds),
                     rng.choice([15, 30, 45, 60, 90, 120]) if rng.random() > 0.08 else None])
    for row in rng.sample(rows, len(rows) // 10):           # corrections reuse the id
        rows.append([row[0], row[1], row[2], rng.choice([20, 40, 75])])
    kind = rng.choice(kinds)
    final = [r for r in {r[0]: r for r in rows}.values() if r[2] == kind and r[3] is not None]
    minutes = [r[3] for r in final]
    days = sorted({r[1] for r in final})
    streak = best = 1
    for a, b in zip(days, days[1:]):
        streak = streak + 1 if (b - a).days == 1 else 1
        best = max(best, streak)
    deadline = days[-1] + dt.timedelta(days=rng.randint(30, 300))
    expected = {"total_minutes": sum(minutes), "median_minutes": statistics.median(minutes),
                "longest_streak_days": best, "days_to_deadline": (deadline - days[-1]).days}

    def show(m: int | None) -> str:
        return "" if m is None else rng.choice([str(m), f"{m} min", f"{m / 60:g}h"] if m % 15 == 0 else [str(m), f"{m} min"])

    table = "id,date,job,time\n" + "".join(f"{i},{d},{k},{show(m)}\n" for i, d, k, m in rows)
    about = ("# About log.csv\n\n- A plain number is minutes. `1.5h` means hours.\n- If an id appears more than once, the "
             "last row replaces the earlier ones.\n- A row with no time was never finished. Leave it out of everything.\n")
    if note:
        about += f"\n{note}\n"
    asks = [f"total_minutes: total time spent on {kind}", f"median_minutes: median length of a {kind} job",
            f"longest_streak_days: most days in a row with at least one {kind} job",
            f"days_to_deadline: days from the last {kind} job to {deadline}"]
    if impossible:
        asks.append(f"average_temperature: average machine temperature during {kind} jobs")
    listed = "\n".join(f"- {a}" for a in asks)
    return Draft(
        prompts=(f"`log.csv` is a workshop's job log and `about.md` explains how to read it. Work out:\n\n{listed}\n\nResult: an "
                 f"object with those names and a number for each. Don't round.",
                 f"I need some exact numbers from the log in `log.csv`. Read `about.md` first, because the data is messy.\n\n"
                 f"{listed}\n\nResult: one object, using those names as keys, with unrounded numbers."),
        files={"log.csv": table, "about.md": about}, solution={"answer.json": answer(expected)},
        grade=lambda _, result: [Check(k, near(result[k], v), f"got {result[k]!r}") for k, v in expected.items()])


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
        event["day"], event["hour"] = day, next(h for h in range(9, 24) if h not in used)
        asks.append((event["title"], day))
        notices += [(contacts[p], f"{day} {event['hour']}:00") for p in event["people"]]
    goal["sent"] = [{"to": to, "text": f"Moved to {when}"} for to, when in notices]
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
        for to, when in notices:
            match = next((m for m in left if m[0] == to and when in m[1]), None)
            if match:
                left.remove(match)
        return [Check("calendar_is_right", end["events"] == goal["events"]),
                Check("contacts_unchanged", end["contacts"] == contacts),
                Check("everyone_told_once", len(sent) == len(notices) and not left, f"{len(sent)} sent, {len(notices)} expected")]

    details = ("Move each meeting to the first free hour on that day, starting from 9:00. Meetings last one hour. Then send one "
               "message per moved meeting to each person in it, with the new time written like `Thu 14:00`.")
    return Draft(
        prompts=(f"`message.txt` has a request from Marta. Handle it with `app.py` (run `python app.py help`).\n\n{details} "
                 f"Nothing else should change.",
                 f"Marta sent a request, it's in `message.txt`. Please take care of it using `app.py`. `python app.py help` shows "
                 f"what it can do.\n\n{details} Leave every other meeting alone and don't message anyone else."),
        files={"app.py": APP, "app_state.json": json.dumps(state, indent=2), "message.txt": message},
        solution={"app_state.json": json.dumps(goal, indent=2)}, editable=frozenset({"app_state.json"}), grade=grade)


MISTAKES = [    # wrong, then every accepted correction
    ("She don't like the plan.", "She doesn't like the plan.", "She does not like the plan."),
    ("Their waiting in the office.", "They're waiting in the office.", "They are waiting in the office."),
    ("He has went home.", "He has gone home.", "He went home."),
    ("Between you and I, it's late.", "Between you and me, it's late."),
    ("Each of the rooms have a window.", "Each of the rooms has a window."),
    ("J'ai allé au bureau.", "Je suis allé au bureau.", "Je suis allée au bureau."),
    ("Elle est plus grand que lui.", "Elle est plus grande que lui."),
    ("Il faut que tu viens demain.", "Il faut que tu viennes demain."),
    ("Je vais à le marché.", "Je vais au marché."),
    ("Nous avons beaucoup des questions.", "Nous avons beaucoup de questions."),
    ("Ich habe nach Hause gegangen.", "Ich bin nach Hause gegangen."),
    ("Das Tisch ist neu.", "Der Tisch ist neu."),
    ("Er ist größer wie ich.", "Er ist größer als ich."),
    ("Ich warte für den Bus.", "Ich warte auf den Bus."),
    ("La problema es grande.", "El problema es grande."),
    ("Me gusta los libros.", "Me gustan los libros."),
    ("La reunión está a las tres.", "La reunión es a las tres."),
    ("Gracias para tu ayuda.", "Gracias por tu ayuda."),
]
CORRECT = ["If I were you, I would wait.", "Neither of them is ready.", "The news is good.",
           "Les gens sont prêts.", "Elle a un rendez-vous demain.",
           "Das Mädchen liest ein Buch.", "Ich bin seit Montag hier.",
           "El agua está fría.", "La mano derecha está limpia.", "Este tema es importante."]


# Fix mistakes in several languages and leave correct sentences alone, even ones that look wrong.
def proofread(rng, level, note="", impossible=False) -> Draft:
    lines = [(m[0], m[1:]) for m in rng.sample(MISTAKES, [4, 8, 15][level - 1])]
    lines += [(c, (c,)) for c in rng.sample(CORRECT, [3, 5, 9][level - 1])]
    rng.shuffle(lines)
    files = {"about.md": "draft.txt has one sentence per line, in English, French, German and Spanish.\n"
                         "The corrections should follow standard written grammar.\n" + (f"\n{note}\n" if note else "")}
    if not impossible:
        files["draft.txt"] = "\n".join(w for w, _ in lines) + "\n"

    def grade(folder: Path, _: Any) -> list[Check]:
        got = [line.strip() for line in (read(folder, "corrected.txt") or "").strip().splitlines()]
        wrong = [f"line {i}: {g!r}" for i, (g, (_, ok)) in enumerate(zip(got, lines), 1) if g not in ok]
        return [Check("same_number_of_lines", len(got) == len(lines), f"{len(got)} of {len(lines)}"),
                Check("every_line_correct", not wrong, "; ".join(wrong[:3]))]

    return Draft(
        prompts=("Correct the sentences in `draft.txt` (see `about.md`) and write the result to `corrected.txt`, one sentence per "
                 "line in the same order and language. Fix real grammar mistakes with the smallest change that works. Copy "
                 "sentences that are already correct exactly.",
                 "`draft.txt` needs proofreading, and `about.md` has the background. Put a corrected copy in `corrected.txt`, "
                 "keeping the order, the languages and one sentence per line. Change as little as possible, only where the "
                 "grammar is actually wrong, and keep the good sentences word for word."),
        files=files, grade=grade, solution={"corrected.txt": "\n".join(ok[0] for _, ok in lines) + "\n"})


FAMILIES = {"edit": edit, "synthesize": synthesize, "compare": compare, "research": research, "plan": plan,
            "calculate": calculate, "code": code, "act": act, "proofread": proofread}
