"""Tokens, vocabularies and unknown words of module 9."""

from introai.language.text import (
    END,
    START,
    UNKNOWN,
    detokenize,
    vocabulary_of,
    with_unknown,
    words,
)


def test_special_tokens():
    assert (START, END, UNKNOWN) == ("<s>", "</s>", "<unk>")


def test_words_lowercases_and_keeps_robot_ids():
    assert words("Robot r-0005. Objawy: wolna jazda.") == [
        "robot", "r-0005", ".", "objawy", ":", "wolna", "jazda", ".",
    ]  # fmt: skip


def test_words_keeps_apostrophes_inside_words():
    assert words("I reduced the robot's load.") == ["i", "reduced", "the", "robot's", "load", "."]
    assert words("the robot’s load") == ["the", "robot's", "load"]


def test_words_keeps_polish_letters_and_punctuation():
    assert words("Zażółć gęślą jaźń; czy?! Tak, OK") == [
        "zażółć", "gęślą", "jaźń", ";", "czy", "?", "!", "tak", ",", "ok",
    ]  # fmt: skip


def test_words_drops_digits_and_other_characters():
    assert words("Step 3 (of 10) - done 42%") == ["step", "of", "done"]
    assert words("x2 and _y_") == ["x", "and", "y"]
    assert words("") == []


def test_words_drops_superscripts_and_fractions():
    assert words("x² + y³ and ½ cup, 10⁻⁹ s") == ["x", "y", "and", "cup", ",", "s"]


def test_words_does_not_split_ids_from_words():
    assert words("per-0005 r-12") == ["per", "r-12"]


def test_detokenize_restores_spaces_and_capitals():
    tokens = ["robot", "r-0005", ".", "objawy", ":", "wolna", "jazda", "i", "gorący", "silnik", "."]
    assert detokenize(tokens) == "Robot r-0005. Objawy: wolna jazda i gorący silnik."
    assert detokenize(["what", "?", "yes", "!", "ok", ",", "fine", "."]) == "What? Yes! Ok, fine."
    assert detokenize([]) == ""
    assert detokenize(["r-0654", "found", ".", "r-12"]) == "r-0654 found. r-12"


def test_vocabulary_of_sorts_words_and_ends_with_end():
    sentences = [["start", "pick", "dock"], ["start", "charge", "dock"]]
    assert vocabulary_of(sentences) == ["charge", "dock", "pick", "start", END]
    assert START not in vocabulary_of(sentences)
    assert vocabulary_of([]) == [END]


def test_with_unknown_replaces_unseen_words():
    sentences = [["start", "jump", "dock"], ["fly"]]
    got = with_unknown(sentences, ["dock", "start", END])
    assert got == [["start", UNKNOWN, "dock"], [UNKNOWN]]
    assert sentences == [["start", "jump", "dock"], ["fly"]]
