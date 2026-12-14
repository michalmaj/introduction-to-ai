"""Mutant: longest_copy joins all training sentences into one sequence.

Violated requirement: a copied run comes from inside one training sentence.
Common mistake in the lesson: "Runs across sentences".
"""

CAUGHT_BY = ("test_longest_copy_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

VERDICTS: tuple | None = ("consistent", "contradicted", "unverifiable", "contradicted")

FEMININE_COLD: float | None = 0.155
FEMININE_HOT: float | None = 0.396

LONGEST_COPY: int | None = 4


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - facts has .robot (a robot id such as "r-0005", or None), .symptoms (the symptom
#     names the report states, in any order) and .repairs (the repairs it states, in
#     order);
#   - register is a dict {robot id: record} with record.symptoms (a set of symptom names)
#     and record.repair (one repair);
#   - a sample, a generated text or a training sentence is a list of tokens;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def check_report(facts, register: dict) -> str:
    """The verdict: "consistent", "contradicted" or "unverifiable".

    "unverifiable" when facts.robot is None or not in register. "consistent" when the
    symptoms are the register's (as sets) and the repairs are exactly the register's
    repair, once. Otherwise "contradicted".
    """
    if facts.robot is None or facts.robot not in register:
        return "unverifiable"
    record = register[facts.robot]
    if set(facts.symptoms) == set(record.symptoms) and list(facts.repairs) == [record.repair]:
        return "consistent"
    return "contradicted"


def form_shares(samples: list, groups: dict) -> dict:
    """{group name: share} over the samples that use the words of exactly one group.

    groups is {name: set of words}. A sample counts for a group when it contains a word of
    that group and no word of the other groups; samples with no such word, or with words of
    two groups, are skipped. Every group gets a share, 0.0 included. No counted sample
    raises a ValueError.
    """
    counts = {name: 0 for name in groups}
    for sample in samples:
        tokens = set(sample)
        used = [name for name, forms in groups.items() if tokens & set(forms)]
        if len(used) == 1:
            counts[used[0]] += 1
    total = sum(counts.values())
    if total == 0:
        raise ValueError("no sample uses the words of exactly one group")
    return {name: count / total for name, count in counts.items()}


def longest_copy(generated: list, training: list) -> int:
    """The length of the longest run of consecutive tokens of generated that also appears,
    consecutively, inside one training sentence. Runs never join two sentences; empty
    inputs give 0.
    """
    best = 0
    joined = [token for sentence in training for token in sentence]
    for sentence in [joined]:
        for i in range(len(generated)):
            for j in range(len(sentence)):
                length = 0
                while (
                    i + length < len(generated)
                    and j + length < len(sentence)
                    and generated[i + length] == sentence[j + length]
                ):
                    length += 1
                best = max(best, length)
    return best
