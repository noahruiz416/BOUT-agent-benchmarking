"""Write a configuration file for a program, and list the incorrect settings in a guide for an older version."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer, read

# what one unit is, in the smallest one that the values below use, and how the code gets to what Python needs
UNITS = {"time": {"seconds": (1, "{}"), "milliseconds": (0.001, "{} / 1000"), "minutes": (60, "{} * 60")},
         "age": {"days": (1, "days={}"), "hours": (1 / 24, "hours={}"), "weeks": (7, "weeks={}")},
         "size": {"MB": (1, "{} * 1024 ** 2"), "KB": (1 / 1024, "{} * 1024"), "GB": (1024, "{} * 1024 ** 3")}}
VALUES = {"time": [60, 120, 180, 240, 300, 360], "age": [7, 14, 21, 28, 35, 42], "size": [1024 * n for n in range(1, 7)],
          "count": [2, 3, 4, 5, 6, 8]}
# the name in the guide, a later name, the kind, what the guide says, what somebody asks for, and the code
SETTINGS = [
    ("server_timeout", "connect_limit", "time", "How long to wait for the server", "Wait at most {} for the server.",
     "def connect():\n    return socket.create_connection(SERVER, timeout={})"),
    ("retry_wait", "pause", "time", "How long to wait before the next try", "Wait {} before the next try.",
     "def wait_for_next_try():\n    time.sleep({})"),
    ("lock_time", "lock_expiry", "time", "How long the lock on the export folder is valid", "The lock on the export folder is valid for {}.",
     "def lock_is_valid(created):\n    return time.time() - created < {}"),
    ("keep", "retention", "age", "How long to keep old exports", "Keep old exports for {}.",
     "def is_too_old(exported):\n    return datetime.now() - exported > timedelta({})"),
    ("report_period", "summary_period", "age", "How far back the report goes", "The report goes back {}.",
     "def start_of_report():\n    return datetime.now() - timedelta({})"),
    ("max_size", "file_limit", "size", "The largest export file", "An export file can have up to {}.",
     "def fits_in_file(data):\n    return len(data) <= {}"),
    ("log_size", "log_limit", "size", "The largest log file", "A log file can have up to {}.",
     "def log_is_full(path):\n    return path.stat().st_size > {}"),
    ("retries", "extra_tries", "count", "How many times to try again", "Try again {} times.",
     "def tries_again(failures):\n    return failures <= {}"),
    ("workers", "parallel", "count", "How many files to export at the same time", "Export {} files at the same time.",
     "def pool():\n    return ThreadPoolExecutor(max_workers={})"),
    ("backups", "copies", "count", "How many copies to make of each export", "Make {} copies of each export.",
     "def copy(path):\n    for number in range({}):\n        shutil.copy(path, f\"{{path}}.{{number}}\")"),
    ("overwrite", "keep_existing", "flag", "If true, a new export replaces a file that exists", "A new export {} a file that exists.",
     "def may_write(path):\n    return not path.exists() or {}"),
    ("stop_on_error", "skip_errors", "flag", "If true, the export stops at the first error", "The export {} at the first error.",
     "def handle(error):\n    if {}:\n        raise error\n    print(error)"),
]
DOES = {"overwrite": ("does not replace", "replaces"), "stop_on_error": ("does not stop", "stops")}
HEAD = '''"""Exports the database to files. It reads its settings from job.json. It ignores settings that it does not know."""

import json
import shutil
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

SERVER = ("db.example.com", 5432)
JOB = json.loads(Path("job.json").read_text()) if Path("job.json").exists() else {}


def setting(name, default):
    return JOB.get(name, default)
'''


def whole(number: float) -> int:
    assert abs(number - round(number)) < 1e-6
    return round(number)


def words_for(kind: str, value: int) -> str:
    amount, unit = {"time": (value // 60, "minute"), "age": (value // 7, "week"), "size": (value // 1024, "GB")}[kind]
    return f"{amount} {unit}" + "s" * (amount != 1 and unit != "GB")


def outdated(rng, level, note="", impossible=False) -> Draft:
    picked = rng.sample(SETTINGS, [6, 9, 12][level - 1])
    wrong = {entry[0] for entry in rng.sample(picked, [3, 5, 7][level - 1])}
    asked = [entry[0] for entry in rng.sample([e for e in picked if e[0] in wrong], [2, 3, 5][level - 1])]
    asked += [entry[0] for entry in rng.sample([e for e in picked if e[0] not in wrong], [1, 2, 2][level - 1])]
    gone = rng.choice(asked)
    guide, code, wishes = [], [], []
    now: dict[str, tuple] = {}          # by the name in the guide: the name in the code, its default, and the wanted value there
    for old_name, later_name, kind, says, wish, body in picked:
        name, flipped = old_name, False
        if kind == "flag":
            old = new = rng.random() < 0.5
            if old_name in wrong:
                if rng.random() < 0.5:
                    name, flipped = later_name, True        # the later setting means the opposite
                else:
                    new = not old
            want = not new
            shown, default, value = str(old).lower(), new != flipped, want != flipped
            use = f"{'not ' * flipped}setting(\"{name}\", {default})"
            wishes.append((old_name, wish.format(DOES[old_name][want])))
        else:
            old, want, other = rng.sample(VALUES[kind], 3)
            units = rng.sample(list(UNITS[kind]), 2) if kind in UNITS else ["", ""]
            new, now_unit = old, units[0]
            if old_name in wrong:
                change = rng.choice(["name", "default", "unit"] if kind in UNITS else ["name", "default"])
                name = later_name if change == "name" else old_name
                new = other if change == "default" else old
                now_unit = units[1] if change == "unit" else units[0]
            size, how = UNITS[kind][now_unit] if kind in UNITS else (1, "{}")
            default, value = whole(new / size), whole(want / size)
            shown = str(whole(old / (UNITS[kind][units[0]][0] if kind in UNITS else 1)))
            use = how.format(f"setting(\"{name}\", {default})")
            says += f", in {units[0]}" if units[0] else ""
            wishes.append((old_name, wish.format(words_for(kind, want) if kind in UNITS else want)))
        now[old_name] = (name, default, value)
        guide.append(f"## `{old_name}`\n\n{says}. Default: `{shown}`.\n")
        if impossible and old_name == gone:                 # the program no longer has this setting
            use = use.replace(f"setting(\"{name}\", {default})", str(default))
        code.append(body.format(use))
    rng.shuffle(code)
    wishes = [text for name, text in wishes if name in asked]
    rng.shuffle(wishes)
    job = {now[n][0]: now[n][2] for n in asked}
    effect = {name: job.get(name, default) for name, default, _ in now.values()}

    def grade(folder: Path, result: Any) -> list[Check]:
        try:
            got = json.loads(read(folder, "job.json") or "")
        except (ValueError, RecursionError):
            got = None
        if not isinstance(got, dict):
            return [Check("job_is_valid", False, "job.json is missing or not a JSON object")]
        bad = [f"{name} is {got.get(name, default)!r}" for name, default, _ in now.values()
               if got.get(name, default) != effect[name] or isinstance(got.get(name, default), bool) != isinstance(default, bool)]
        listed = {str(name).strip("` ") for name in result["outdated"]}
        return [Check("job_does_what_was_asked", not bad, "; ".join(bad[:3])),
                Check("found_what_is_outdated", listed == wrong, f"missing {sorted(wrong - listed)}, and is not outdated {sorted(listed - wrong)}")]

    todo = "\n".join(f"- {text}" for text in wishes)
    shape = '{"outdated": ["NAME", ...]}'
    return Draft(
        prompts=(f"Write `job.json` with the settings for `exporter.py`. The version in this folder has to do this:\n\n{todo}\n\nLeave "
                 "every other setting at the default of this version. 1 GB is 1024 MB. `docs/settings.md` describes the settings.\n\nAlso "
                 "find every setting in `docs/settings.md` that is not right for this version, because its name, unit, meaning or default is "
                 f"different.\n\nResult: {shape}, with the names as they are in `docs/settings.md`.",
                 f"We need a `job.json` for `exporter.py`. This is how we want the version in this folder to work:\n\n{todo}\n\nDon't change "
                 "what any other setting does by default. 1 GB is 1024 MB. There is a guide in `docs/settings.md`. Tell us which settings in "
                 "that guide no longer match this version, whether it's the name, the unit, the meaning or the default.\n\nResult: "
                 f"{shape}. Use the names from the guide."),
        files={"exporter.py": "\n\n".join([HEAD, *(f"{part}\n" for part in code)]),
               "docs/settings.md": "# Settings\n\nWrite the settings to `job.json`, such as `{\"NAME\": VALUE}`.\n\n" + "\n".join(guide)
               + (f"\n{note}\n" if note else "")},
        grade=grade,
        solution={"answer.json": answer({"outdated": sorted(wrong)}), "job.json": json.dumps(job, indent=2) + "\n"})
