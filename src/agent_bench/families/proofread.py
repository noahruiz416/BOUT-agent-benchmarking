"""Fix grammar in English, French, German and Spanish without changing sentences that are already correct."""

from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Any

from ..core import Check, Draft, read

# The mistake, every accepted correction, and the words for the gap. A task uses each row only once
MISTAKES = [
    (("She don't like the {}.", "She doesn't like the {}.", "She does not like the {}."), "plan|idea|room|music"),
    (("Their waiting in the {}.", "They're waiting in the {}.", "They are waiting in the {}."), "office|hall|garden|car"),
    (("He has went to the {}.", "He has gone to the {}.", "He went to the {}."), "station|bank|market|library"),
    (("Between you and I, the {} is late.", "Between you and me, the {} is late."), "train|report|bus|delivery"),
    (("Each of the {} have a window.", "Each of the {} has a window."), "rooms|offices|houses|cabins"),
    (("I should of called the {}.", "I should have called the {}.", "I should've called the {}."), "doctor|bank|office|school"),
    (("There is two {} on the table.", "There are two {} on the table."), "books|cups|keys|letters"),
    (("She sings more better than her {}.", "She sings better than her {}."), "sister|brother|teacher|friend"),
    (("He did not saw the {}.", "He did not see the {}.", "He didn't see the {}."), "sign|car|message|door"),
    (("I have lived in {} since five years.", "I have lived in {} for five years."), "Rome|Lisbon|Oslo|Vienna"),
    (("J'ai allé {}.", "Je suis allé {}.", "Je suis allée {}."), "au bureau|à la gare|au marché|à la plage"),
    (("Elle est plus grand que {}.", "Elle est plus grande que {}."), "lui|moi|son frère|sa mère"),
    (("Il faut que tu viens {}.", "Il faut que tu viennes {}."), "demain|ce soir|lundi|avec moi"),
    (("Je vais à le {}.", "Je vais au {}."), "marché|bureau|cinéma|musée"),
    (("Nous avons beaucoup des {}.", "Nous avons beaucoup de {}."), "questions|livres|problèmes|clients"),
    (("Les {} est ouverts.", "Les {} sont ouverts."), "magasins|bureaux|musées|restaurants"),
    (("Elle a né en {}.", "Elle est née en {}."), "mars|avril|mai|juin"),
    (("Le livre que je parle est {}.", "Le livre dont je parle est {}."), "nouveau|intéressant|rouge|long"),
    (("Si j'aurais le temps, je viendrais {}.", "Si j'avais le temps, je viendrais {}."), "demain|ce soir|lundi|avec toi"),
    (("Ich habe {} gegangen.", "Ich bin {} gegangen."), "nach Hause|zur Arbeit|zum Arzt|in den Park"),
    (("Das {} ist neu.", "Der {} ist neu."), "Tisch|Stuhl|Schrank|Computer"),
    (("Er ist größer wie {}.", "Er ist größer als {}."), "ich|du|sein Bruder|sein Vater"),
    (("Ich warte für {}.", "Ich warte auf {}."), "den Bus|den Zug|die Bahn|meine Schwester"),
    (("Ich helfe dich {}.", "Ich helfe dir {}."), "morgen|gern|heute|beim Umzug"),
    (("Wir haben kein {}.", "Wir haben keine {}."), "Zeit|Milch|Pause|Lösung"),
    (("Sie wohnt in die {}.", "Sie wohnt in der {}."), "Stadt|Schweiz|Türkei|Altstadt"),
    (("Ich bleibe hier, weil ich bin {}.", "Ich bleibe hier, weil ich {} bin."), "müde|krank|hungrig|allein"),
    (("Er geht zu die {}.", "Er geht zur {}.", "Er geht zu der {}."), "Schule|Post|Arbeit|Bank"),
    (("La problema es {}.", "El problema es {}."), "grande|serio|antiguo|conocido"),
    (("Me gusta los {}.", "Me gustan los {}."), "libros|perros|museos|trenes"),
    (("La reunión está a las {}.", "La reunión es a las {}."), "tres|cuatro|cinco|nueve"),
    (("Gracias para {}.", "Gracias por {}."), "tu ayuda|la cena|el libro|todo"),
    (("Ella es cansada {}.", "Ella está cansada {}."), "hoy|esta noche|ahora|después del viaje"),
    (("No sabo {}.", "No sé {}."), "la respuesta|nadar|su nombre|cocinar"),
    (("El casa es {}.", "La casa es {}."), "nueva|bonita|pequeña|blanca"),
    (("Tengo que ir a el {}.", "Tengo que ir al {}."), "banco|mercado|museo|cine"),
    (("Mi hermana es más alto que {}.", "Mi hermana es más alta que {}."), "yo|tú|mi madre|Luis"),
]
CORRECT = [
    (("If I were {}, I would wait.",), "you|him|her|them"), (("Neither of the {} is ready.",), "rooms|reports|cars|houses"),
    (("The news is {}.",), "good|bad|new|short"), (("Les {} sont prêts.",), "gens|enfants|repas|dossiers"),
    (("Elle a un rendez-vous {}.",), "demain|lundi|ce soir|à midi"), (("C'est une bonne {}.",), "idée|nouvelle|question|année"),
    (("Je me suis levé {}.",), "tôt|tard|à six heures|avant lui"),
    (("Das Mädchen {}.",), "liest ein Buch|spielt im Garten|trinkt Milch|schläft schon"),
    (("Ich bin seit {} hier.",), "Montag|gestern|einer Stunde|drei Tagen"), (("Der Junge gibt dem {} Wasser.",), "Hund|Pferd|Kind|Mann"),
    (("Die Brille ist {}.",), "neu|kaputt|teuer|alt"), (("El agua está {}.",), "fría|limpia|caliente|sucia"),
    (("La mano derecha está {}.",), "fría|limpia|caliente|sucia"), (("Este {} es importante.",), "tema|problema|mapa|sistema"),
    (("El día es {}.",), "largo|corto|bonito|claro"),
]


def some(rng, rows: list, count: int) -> list[list[str]]:
    """Each one is a sentence and its corrections, with the same words in the gap."""
    return [[text.replace("{}", word) for text in texts]
            for texts, words in rng.sample(rows, count) for word in [rng.choice(words.split("|"))]]


def plain(text: str) -> str:
    """A curly apostrophe or an accent that is stored as its own character is not a mistake."""
    return unicodedata.normalize("NFC", text).replace("\u2019", "'")


def proofread(rng, level, note="", impossible=False) -> Draft:
    lines = [(wrong, tuple(right)) for wrong, *right in some(rng, MISTAKES, [4, 8, 15][level - 1])]
    lines += [(text, (text,)) for [text] in some(rng, CORRECT, [3, 5, 9][level - 1])]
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
