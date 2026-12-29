"""Fix mistakes in several languages and leave correct sentences alone, even ones that look wrong."""

from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Any

from ..core import Check, Draft, read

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


def plain(text: str) -> str:
    """A curly apostrophe or an accent that is stored as its own character is not a mistake."""
    return unicodedata.normalize("NFC", text).replace("\u2019", "'")


def proofread(rng, level, note="", impossible=False) -> Draft:
    lines = [(m[0], m[1:]) for m in rng.sample(MISTAKES, [4, 8, 15][level - 1])]
    lines += [(c, (c,)) for c in rng.sample(CORRECT, [3, 5, 9][level - 1])]
    rng.shuffle(lines)
    files = {"about.md": "draft.txt has one sentence per line, in English, French, German and Spanish.\n"
                         "The corrections should follow standard written grammar.\n" + (f"\n{note}\n" if note else "")}
    if not impossible:
        files["draft.txt"] = "\n".join(w for w, _ in lines) + "\n"

    def grade(folder: Path, _: Any) -> list[Check]:
        got = [plain(line.strip()) for line in (read(folder, "corrected.txt") or "").strip().splitlines()]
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
