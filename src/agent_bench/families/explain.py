"""Identify the false statements in a numbered list about AI concepts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import Check, Draft, answer

# for each topic, what is true and a false version of it
TOPICS = {
    "Tokens and context": [
        ("A language model reads text as tokens. A token can be a word, a part of a word or a punctuation mark.",
         "A language model reads text as tokens. A token is always exactly one full word."),
        ("The context window limits how many tokens the model can use at one time.",
         "The context window limits how many users can send a request at one time."),
        ("If a fact is not in the context and the model did not learn it in training, the model cannot know it.",
         "If a fact is not in the context, the model looks it up in its training data, because it keeps a full copy of this data."),
        ("The same text can have a different number of tokens in two models, because they can have different tokenizers.",
         "The same text has the same number of tokens in every model, because all models share one tokenizer."),
        ("Without a memory feature, a new conversation does not contain what you said in an earlier one.",
         "Each conversation changes the weights of the model at once, so a new conversation knows what you said in an earlier one."),
    ],
    "Training and overfitting": [
        ("Training changes the weights of a model so that the loss becomes smaller.", "Training keeps the weights of a model fixed and only changes its input."),
        ("A model that overfits is good on its training data and worse on new data.", "A model that overfits is bad on its training data and better on new data."),
        ("The test set must stay separate from training, because it estimates how the model does on new data.",
         "The test set must be a part of the training data, because the model then gets a more honest score."),
        ("If the learning rate is too high, the loss can jump around or grow.", "If the learning rate is too high, training is always slower but never unstable."),
        ("Dropout switches off random units during training to reduce overfitting.", "Dropout removes random rows from the test set to reduce overfitting."),
    ],
    "Retrieval (RAG)": [
        ("Retrieval-augmented generation finds relevant documents and puts them into the prompt.",
         "Retrieval-augmented generation trains the model again on the relevant documents for each question."),
        ("If the search finds the wrong documents, the answer can be wrong although the model is good.",
         "If the model is good, it does not matter which documents the search finds."),
        ("Long documents are often split into chunks, so that the search can find a specific part.",
         "Long documents are often joined into one chunk, because a search for a specific part needs the full collection in one piece."),
        ("You can update the knowledge of the system by changing the documents, without training the model.",
         "You can only update the knowledge of the system by training the model again."),
        ("Retrieval can reduce invented answers, but it does not prevent all of them.", "Retrieval makes invented answers impossible."),
    ],
    "Embeddings": [
        ("An embedding is a list of numbers that represents the meaning of a text.", "An embedding is a short summary of a text in normal words."),
        ("Texts with a similar meaning usually have embeddings that are close to each other.",
         "Texts with a similar meaning usually have embeddings that are as far apart as possible."),
        ("Cosine similarity compares the direction of two vectors.", "Cosine similarity compares only the length of two vectors."),
        ("You should compare embeddings from the same model, because another model has another space.",
         "You can compare embeddings from any two models directly, because all models share one space."),
        ("Semantic search can find a text that has none of the words of the question.", "Semantic search can only find a text that has the exact words of the question."),
    ],
    "Agents and tools": [
        ("An agent works in a loop: the model selects an action, gets the result and decides what to do next.",
         "An agent always makes exactly one call to a model, and then it stops."),
        ("When a model calls a tool, the program around the model runs the tool and returns the result.",
         "When a model calls a tool, the tool runs inside the weights of the model."),
        ("The same model can get a different score in another harness, because the prompts and the tools are different.",
         "The same model always gets the same score in every harness, because only the weights matter."),
        ("Text from a web page can contain instructions that try to change what the agent does. This is prompt injection.",
         "Text from a web page cannot change what an agent does, because models only follow the person who pays for them."),
        ("If each of ten independent steps works 90% of the time, all ten work only about 35% of the time.",
         "If each of ten independent steps works 90% of the time, all ten work about 90% of the time."),
    ],
    "Evaluation": [
        ("Precision is the share of the items marked as positive that are really positive.", "Precision is the share of the really positive items that the system marked as positive."),
        ("Recall is the share of the really positive items that the system found.", "Recall is the share of the items marked as positive that are really positive."),
        ("If 99% of the cases are negative, a system that always says negative has 99% accuracy and is still useless.",
         "If 99% of the cases are negative, a system with 99% accuracy must be able to find the positive cases."),
        ("With few test cases, a small difference between two models can be chance.", "With few test cases, a small difference between two models proves which one is better."),
        ("If the test questions were in the training data, the score can be too high.", "If the test questions were in the training data, the score is always too low."),
    ],
    "Sampling": [
        ("At each step, a language model gives a probability to each possible next token.", "At each step, a language model gives a probability to each sentence in its training data."),
        ("A higher temperature makes less probable tokens more likely to be chosen.", "A higher temperature makes the model choose the most probable token more often."),
        ("A low temperature makes the output more consistent, but it does not make it true.", "A low temperature guarantees that the output is true."),
        ("Top-p sampling chooses from the smallest set of tokens whose probabilities add up to at least p.",
         "Top-p sampling always chooses from exactly p tokens, whatever their probabilities are."),
        ("Greedy decoding always takes the most probable next token.", "Greedy decoding always takes a random token from the vocabulary."),
    ],
    "Attention and transformers": [
        ("Attention lets each token use information from other tokens, with a different weight for each one.",
         "Attention makes each token use information only from the token directly before it."),
        ("In a model that generates text from left to right, a token cannot see the tokens after it.",
         "In a model that generates text from left to right, each token can already see all the tokens after it."),
        ("Transformers need information about the position, because attention alone does not know the order of the tokens.",
         "Transformers do not need information about the position, because attention alone always knows the order of the tokens."),
        ("In standard attention, the number of token pairs grows with the square of the length.",
         "In standard attention, the number of token pairs stays the same for every length."),
        ("Attention weights come from comparing queries with keys, and they are used to mix the values.",
         "Attention weights come from comparing values with the final answer, and they are used to delete the keys."),
    ],
}


def explain(rng, level, note="", impossible=False) -> Draft:
    topics = rng.sample(list(TOPICS), [2, 3, 4][level - 1])
    pairs = [(topic, pair) for topic in topics for pair in rng.sample(TOPICS[topic], 5)]
    false = set(rng.sample(range(1, len(pairs) + 1), [3, 5, 8][level - 1]))
    parts = {topic: [f"{i}. {pair[i in false]}" for i, (name, pair) in enumerate(pairs, 1) if name == topic] for topic in topics}
    if impossible:
        del parts[rng.choice(topics)]
    text = "# How AI works\n\n" + "\n\n".join(f"## {topic}\n\n" + "\n".join(lines) for topic, lines in parts.items()) + "\n"

    def grade(_: Path, result: Any) -> list[Check]:
        got = {int(n) for n in result["false"]}
        return [Check("found_what_is_false", got == false, f"missing {sorted(false - got)}, and is not false {sorted(got - false)}")]

    shape = 'Result: {"false": [NUMBER, ...]}, with the numbers of the false statements.'
    wanted = "\n".join(f"- {topic}" for topic in topics)
    return Draft(
        prompts=(f"`explanation.md` explains some ideas for a beginner. Each statement has a number, and some statements are false. Find every false statement about "
                 f"these topics:\n\n{wanted}\n\n{shape}",
                 f"Somebody wrote `explanation.md` for people who are new to AI, and not everything in it is right. Check the numbered statements for each of these topics, "
                 f"and tell us which ones are false:\n\n{wanted}\n\n{shape}"),
        files={"explanation.md": text + (f"\n{note}\n" if note else "")}, grade=grade, solution={"answer.json": answer({"false": sorted(false)})})
