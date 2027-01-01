"""Fictional names and small comparisons that several families share. The order of the names affects seeded tasks."""

from typing import Any, Iterable

PEOPLE = ["Ana Costa", "Ben Cole", "Chloe Park", "Dev Shah", "Elena Rossi", "Femi Ade",
          "Grace Lin", "Hugo Silva", "Iris Novak", "Jon Berg", "Sam Ortiz", "Sam Okafor"]
CITIES = ["Porto Vale", "Nordhaven", "Lakemont", "Brightwater", "Eastmere", "Calder Bay",
          "Windrow", "Stonefield", "Marlow Heights", "Fairhollow"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def same(a: Any, b: Any) -> bool:
    return " ".join(str(a).split()).casefold() == " ".join(str(b).split()).casefold()


def named(got: Any, name: str, names: Iterable[str]) -> bool:
    """The full name, or only its first word if no other name starts with it: "North" for "North Tank"."""
    short = name.split()[0]
    return same(got, name) or same(got, short) and [n.split()[0] for n in names].count(short) == 1


def near(a: Any, b: float, tolerance: float = 0.01) -> bool:
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(a - b) <= tolerance
