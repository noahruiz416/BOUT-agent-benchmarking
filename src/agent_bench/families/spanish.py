"""Do a Spanish exercise: fill gaps, translate short sentences, and correct what a learner wrote."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer
from .proofread import plain

# a sentence, what belongs in the gap, and each word that is right
GAPS = [
    ("Mi hermana ___ médica.", "ser or estar, present", "es"), ("La sopa ___ fría; caliéntala, por favor.", "ser or estar, present", "está"),
    ("La fiesta ___ en casa de Marta esta noche.", "ser or estar, present", "es"), ("Las llaves ___ encima de la mesa.", "ser or estar, present", "están"),
    ("Nosotros ___ cansados después del viaje.", "ser or estar, present", "estamos"), ("El examen ___ el próximo martes.", "ser or estar, present", "es"),
    ("Este regalo es ___ ti; ábrelo ahora.", "por or para", "para"), ("Gracias ___ venir tan pronto.", "por or para", "por"),
    ("Tengo que terminar el informe ___ el viernes, no más tarde.", "por or para", "para"), ("Pagué veinte euros ___ la entrada.", "por or para", "por"),
    ("Estudio mucho ___ aprobar el examen.", "por or para", "para"), ("Hablamos ___ teléfono todos los días.", "por or para", "por"),
    ("Ayer yo ___ al mercado y compré fruta.", "ir, past", "fui"), ("Cuando era niño, yo ___ al fútbol todos los días.", "jugar, past", "jugaba"),
    ("Anoche nosotros ___ una película muy larga.", "ver, past", "vimos"), ("Mientras yo ___, sonó el teléfono.", "cocinar, past", "cocinaba"),
    ("El año pasado mis padres ___ a Chile dos veces.", "viajar, past", "viajaron"), ("Quiero que tú ___ conmigo.", "venir", "vengas"),
    ("Espero que ellos ___ bien.", "estar, present", "estén"), ("Es importante que nosotros ___ más agua.", "beber, present", "bebamos"),
    ("Cuando yo ___ a casa mañana, te llamo.", "llegar", "llegue"), ("No creo que ella ___ razón.", "tener, present", "tenga"),
    ("Si yo ___ más dinero, viajaría más.", "tener", "tuviera|tuviese"), ("A mis padres les ___ los museos.", "gustar, present", "gustan"),
    ("A Pablo le ___ nadar.", "gustar, present", "gusta"), ("¿El libro? Ya ___ leí.", "a pronoun for the book", "lo"),
    ("¿Las cartas? ___ envié ayer.", "a pronoun for the letters", "las"), ("Yo no ___ a tu hermano. ¿Cómo se llama?", "saber or conocer, present", "conozco"),
    ("¿___ tú nadar?", "saber or conocer, present", "sabes"), ("Mañana yo ___ la cena.", "hacer, future in one word", "haré"),
    ("Todavía no hemos ___ la carta.", "escribir", "escrito"), ("¿Has ___ mis gafas?", "ver", "visto"),
]
# an English sentence, the words to use, and one answer and then a pattern for every other one, in lower case and without punctuation
TRANSLATIONS = [
    ("She needs two tickets for tomorrow.", "necesitar, dos, entrada, mañana", "Necesita dos entradas para mañana.",
     "(ella )?necesita dos entradas para mañana"),
    ("We are going to eat at nine.", "ir, comer, nueve", "Vamos a comer a las nueve.",
     "(nosotros |nosotras )?vamos a comer a las nueve|a las nueve (nosotros |nosotras )?vamos a comer"),
    ("My brothers live in a small house.", "hermano, vivir, casa, pequeño", "Mis hermanos viven en una casa pequeña.",
     "mis hermanos viven en una (casa pequeña|pequeña casa)"),
    ("I bought the blue shoes yesterday.", "comprar, zapato, azul, ayer", "Ayer compré los zapatos azules.",
     "ayer (yo )?compré los zapatos azules|(yo )?compré los zapatos azules ayer|(yo )?compré ayer los zapatos azules|yo ayer compré los zapatos azules"),
    ("I don't like cold coffee.", "gustar, café, frío", "No me gusta el café frío.", "(a mí )?no me gusta el café frío"),
    ("She has to work on Saturday.", "tener, trabajar, sábado", "Tiene que trabajar el sábado.",
     "(ella )?tiene que trabajar (el|este) sábado|(el|este) sábado (ella )?tiene que trabajar"),
    ("Where is the train station?", "estar, estación, tren", "¿Dónde está la estación de tren?", "dónde está la estación (de tren|de trenes|del tren)"),
    ("I am hungry and thirsty.", "tener, hambre, sed", "Tengo hambre y sed.", "(yo )?tengo hambre y (tengo )?sed"),
    ("The doors were open.", "puerta, estar, abierto", "Las puertas estaban abiertas.", "las puertas (estaban|estuvieron) abiertas|(estaban|estuvieron) abiertas las puertas"),
    ("Can you help me?", "poder, ayudar", "¿Puedes ayudarme?", "(tú )?(me puedes ayudar|puedes ayudarme)|me puedes tú ayudar|puedes tú ayudarme"),
    ("There are many people in the street.", "haber, mucho, gente, calle", "Hay mucha gente en la calle.", "hay mucha gente en la calle|en la calle hay mucha gente"),
    ("It is one o'clock.", "ser, una", "Es la una.", "es la una( en punto)?"),
    ("I have lived here for two years.", "hace, dos, año, vivir, aquí", "Hace dos años que vivo aquí.",
     "hace (ya )?dos años que (yo )?vivo aquí|(yo )?(vivo|he vivido) aquí (desde )?hace dos años|desde hace dos años (yo )?vivo aquí"),
    ("The girl is taller than her brother.", "niña, ser, alto, hermano", "La niña es más alta que su hermano.", "la niña es más alta que su hermano"),
    ("They did not sleep last night.", "dormir, anoche", "No durmieron anoche.", "(ellos |ellas )?no durmieron anoche|anoche (ellos |ellas )?no durmieron"),
    ("I am looking for a cheap hotel.", "buscar, hotel, barato", "Busco un hotel barato.", "(yo )?(busco|estoy buscando) un hotel barato"),
]
# what the learner wrote, and then every correction
MISTAKES = [
    ("Yo soy veinte años.", "Yo tengo veinte años.", "Tengo veinte años."), ("Ella tiene mucho hambre.", "Ella tiene mucha hambre."),
    ("Nosotros vamos a la playa en lunes.", "Nosotros vamos a la playa el lunes.", "Nosotros vamos a la playa los lunes.", "Nosotros vamos a la playa este lunes."),
    ("Estoy buscando por mis llaves.", "Estoy buscando mis llaves."),
    ("Estoy interesado a la historia.", "Estoy interesado en la historia.", "Estoy interesado por la historia.", "Estoy interesado en historia."),
    ("El clase empieza a las ocho.", "La clase empieza a las ocho."), ("Quiero que vienes mañana.", "Quiero que vengas mañana."),
    ("Ayer yo como pizza.", "Ayer yo comí pizza.", "Ayer comí pizza.", "Ayer yo comía pizza."), ("Pedro y yo va al cine.", "Pedro y yo vamos al cine."),
    ("Ellos es de Perú.", "Ellos son de Perú.", "Ellos son del Perú.", "Él es de Perú."), ("Hay muchos cosas en la mesa.", "Hay muchas cosas en la mesa."),
    ("Conozco que ella vive aquí.", "Sé que ella vive aquí.", "Yo sé que ella vive aquí."), ("Voy visitar a mi abuela.", "Voy a visitar a mi abuela."),
    ("Ella se llama es Carmen.", "Ella se llama Carmen.", "Ella es Carmen."),
    ("Hoy hace frío mucho.", "Hoy hace mucho frío."), ("Mis amigos vive en Quito.", "Mis amigos viven en Quito."),
]
CORRECT = ["Tengo sueño y quiero dormir.", "El mapa está en la mesa.", "Me duele la cabeza.", "En verano hace mucho calor.", "Los problemas son pequeños.",
           "Vamos al cine esta noche.", "Hay una farmacia cerca de aquí.", "Ella toca el piano muy bien."]


def bare(text: Any) -> str:
    """Upper case, punctuation and spaces do not matter. Accents do."""
    return " ".join(re.sub(r"[^\w\s]", " ", plain(str(text))).casefold().split())


def spanish(rng, level, note="", impossible=False) -> Draft:
    gaps, english = rng.sample(GAPS, [4, 8, 12][level - 1]), rng.sample(TRANSLATIONS, [2, 4, 6][level - 1])
    learner = rng.sample(MISTAKES, [3, 5, 7][level - 1]) + [(text, text) for text in rng.sample(CORRECT, [1, 2, 3][level - 1])]
    rng.shuffle(learner)
    numbered = lambda lines: "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1)) + "\n"
    files = {"about.md": "# Spanish exercise\n\n"
                         "- `gaps.txt`: write only the one word that is missing. The verb or the choice is in brackets.\n"
                         "- `translate.txt`: translate each sentence. Use the Spanish words in brackets in the correct form, and add the small words that "
                         "are necessary. Use `tú` for \"you\".\n"
                         "- `learner.txt`: a learner wrote these sentences. Correct the mistake with the smallest change. Some sentences are already "
                         "correct, so copy those.\n- Accents count. Upper case and punctuation do not.\n" + (f"\n{note}\n" if note else ""),
             "gaps.txt": numbered(f"{text} ({hint})" for text, hint, _ in gaps), "translate.txt": numbered(f"{text} ({use})" for text, use, *_ in english)}
    if not impossible:
        files["learner.txt"] = numbered(wrong for wrong, *_ in learner)

    def grade(_: Path, result: Any) -> list[Check]:
        rules = {"gaps": [lambda got, ok=ok: got in ok.split("|") for *_, ok in gaps],
                 "translations": [lambda got, ok=ok: bool(re.fullmatch(ok, got)) for *_, ok in english],
                 "corrections": [lambda got, ok=ok: got in map(bare, ok) for _, *ok in learner]}
        checks = []
        for part, right in rules.items():
            got = list(result[part])
            wrong = [f"{i}: {g!r}" for i, (g, ok) in enumerate(zip(got, right), 1) if not ok(bare(g))]
            if len(got) != len(right):
                wrong = [f"{len(got)} of {len(right)} answers"]
            checks.append(Check(f"{part}_are_right", not wrong, "; ".join(wrong[:3])))
        return checks

    shape = 'Result: {"gaps": ["...", ...], "translations": ["...", ...], "corrections": ["...", ...]}, each in the order of its file and without the numbers.'
    return Draft(
        prompts=(f"Do the Spanish exercise in `gaps.txt`, `translate.txt` and `learner.txt`. `about.md` has the instructions for each part.\n\n{shape}",
                 f"There is a Spanish exercise with three parts: `gaps.txt`, `translate.txt` and `learner.txt`. Please complete all of it, the way `about.md` "
                 f"describes.\n\n{shape}"),
        files=files, grade=grade,
        solution={"answer.json": answer({"gaps": [ok.split("|")[0] for *_, ok in gaps], "translations": [text for _, _, text, _ in english],
                                         "corrections": [right for _, right, *_ in learner]})})
