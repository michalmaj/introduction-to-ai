**English** | [Polski](answers.pl.md)

# Lesson 9.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/09_modern_ai/04_evaluating_ai_answers/README.md).

## Part A

```python
F1_NEGATION = 0.667
F1_SENTENCE = 0.4

SCORE_CAREFUL = 0.3
SCORE_GUESSER = -0.2

THRESHOLD = 0.8
```

### 1. F1

<!-- generated:f1-table example=f1_exercise lang=en -->
Question: "Which robot needs a new battery?" Reference answer: "r-0102", tokens: `r-0102`.

Tokens are compared without punctuation. Common tokens are counted with repetitions: a token that is twice in both lists counts twice. Precision P = common / answer tokens, recall R = common / reference tokens, F1 = 2PR / (P + R); with no common token F1 = 0.

| Answer | Tokens without punctuation | Common | P | R | F1 | Exact match | True? |
|---|---|---|---|---|---|---|---|
| "Not r-0102." | `not r-0102` | 1 | 0.5 | 1 | ≈ 0.667 | no | no |
| "It is robot r-0102." | `it is robot r-0102` | 1 | 0.25 | 1 | 0.4 | no | yes |
<!-- /generated -->

"Not r-0102." has two tokens, one of which is in the reference: P = 1/2, R = 1, F1 = 2 · 0.5 · 1 / 1.5 ≈ 0.667. "It is robot r-0102." has four tokens and also one in common: P = 1/4, R = 1, F1 = 0.5 / 1.25 = 0.4. So the false answer gets a higher F1 than the true one, because it is shorter, and F1 does not read the word "not".

### 2. A penalized score

<!-- generated:score-table example=score_exercise lang=en -->
10 questions, two systems: ✓ a correct answer, ✗ a wrong one, ? "I don't know". Score = (correct − penalty · wrong) / number of questions, so "I don't know" scores 0.

| System | Answers | Correct | Wrong | "I don't know" | Score, penalty 3 |
|---|---|---|---|---|---|
| careful | ✓ ? ✓ ✗ ✓ ? ✓ ✓ ? ✓ | 6 | 1 | 3 | 0.3 |
| guesser | ✓ ✗ ✓ ✓ ✗ ✓ ✓ ✗ ✓ ✓ | 7 | 3 | 0 | −0.2 |
<!-- /generated -->

The careful system has 6 right, 1 wrong and 3 times "I don't know": (6 − 3 · 1) / 10 = 0.3. The guesser has 7 right and 3 wrong: (7 − 3 · 3) / 10 = −0.2. Without a penalty the guesser would win, 0.7 against 0.6. A common mistake is to divide by the number of answers instead of the number of questions. The careful one would then get (6 − 3) / 7 ≈ 0.429.

### 3. The threshold

An answer that is right with probability *p* gives on average *p* − 4 · (1 − *p*) = 5*p* − 4 points, and "I don't know" 0. Answering pays when 5*p* > 4, that is *p* > 4 / 5 = 0.8. This is *t* = *k* / (1 + *k*) with *k* = 4.

## Part B

The reference solution follows the lesson's pseudocode. `exact_match` and `token_f1` build new lists without punctuation. `token_f1` counts the common tokens with a dict of the counts in the reference, and settles the empty cases before dividing. `penalized_score` counts the outcomes and checks them in one loop. `calibration_table` collects in each bin the sum of confidences, the number right and the number of answers.

Alternatives:

- [token_f1_with_counters.py](alternatives/token_f1_with_counters.py) counts the common tokens with `Counter(answer) & Counter(reference)`. The operator `&` keeps each token as many times as it is in both lists, which is the intersection with repetitions;
- [calibration_table_by_sorting.py](alternatives/calibration_table_by_sorting.py) sorts the answers by confidence and cuts the sorted list at the bin edges;
- [penalized_score_with_a_match.py](alternatives/penalized_score_with_a_match.py) adds up the points with a `match` statement.

## Review questions

### 1. F1 and truth

F1 counts shared tokens, not meaning. A negation adds one word, so a false answer has almost the same tokens as the true one and a similar F1: "Milk is not in the cold room." has 0.444 and "Milk is in the cold room." 0.5. A short false answer can even beat a long true one, as in exercise 1 (0.667 against 0.4). Polish adds inflection: the true "Mleko leży w chłodni." has F1 = 0, because "chłodni" is a different token from "chłodnia". For the question about the boxes "Nie wiem." (I don't know) has 0.667, more than the true sentence (0.333). A better check must read the fact out of the answer, e.g. the zone, as `read_facts` of lesson 9.2 read the repair, and compare it with the source of truth. One can also require answers in a fixed short form, or leave the judgment to people where meaning matters.

A good answer includes:

- an example in which a false answer has a higher or similar F1 than a true one;
- the cause: F1 counts tokens like a bag and does not see negation or inflection;
- at least one better way: reading the fact and comparing it with the source of truth, a fixed answer form, or judgment by a person.

### 2. Guessing under the score "1 or 0"

An answer that is right with probability *p* > 0 gives *p* points on average, and "I don't know" always 0. Under such a score guessing never hurts, and the guessing system collects points where the careful one gets none. In the worked example the guesser has 0.75 and the careful one 0.625. A penalty *k* for a mistake makes guessing give *p* − (1 − *p*) · *k* on average, which is negative when *p* < *k* / (1 + *k*). Below that threshold "I don't know" is better than guessing. Already at penalty 1 the careful one wins, 0.625 against 0.5.

A good answer includes:

- the calculation: *p* > 0 on average for guessing, 0 for "I don't know";
- that the penalty gives guessing at a low confidence a negative expected value;
- the threshold *k* / (1 + *k*) or an example with numbers.

### 3. A penalty of 9

With *k* = 9 answering pays when *p* > 9 / 10 = 0.9. But the rule assumes that the system's confidence really is its chance of being right, that is, that the system is calibrated. If it is overconfident, it answers too often and loses. If it is underconfident, it abstains where it could gain. In the notebook the calibrated "network" system gets 0.059 at threshold 0.9, its best score. The model *n* = 7 at the same threshold gets −0.046, less than if it always said "I don't know".

A good answer includes:

- the threshold 0.9 from *k* / (1 + *k*);
- the condition: the confidence must be calibrated;
- the effect of poor calibration, preferably with numbers from the notebook.

### 4. The overconfident n-gram model

The answers of the model *n* = 7 with a confidence of about 0.88 are right in only 76% of the cases. When the model trusts its confidence and answers above the threshold *t*, it answers questions it should not, and pays for the mistakes. At penalty 3 the threshold 0.75 gives it 0.099, and the best threshold, 0.85, gives 0.128. At penalty 9 the threshold 0.9 gives −0.046, and the best, 0.95, only 0.003. The threshold for such a system must be chosen on data, not from the formula alone. Take a separate set of questions with known answers, compute the score at different thresholds and choose the best. One can also correct the confidence by the calibration table, e.g. turn 0.88 into 0.76. The same questions must not then be used to report the result, because the result would be too optimistic, as when choosing a model on the test data in lesson 7.2.

A good answer includes:

- that an overconfident system at threshold *t* answers too often and scores less than the formula predicts;
- choosing the threshold on separate data with known answers, or correcting the confidence by the calibration table;
- the remark not to choose the threshold on the same data on which the result is reported.

### 5. Mata v. Avianca

The lawyers and their firm who signed and filed the brief were responsible, not the tool they used. The basic check was skipped: the cited decisions were not looked up in any database of decisions. When the court and the other side could not find them, the lawyers kept standing by them instead of checking them in a source. The court fined the two lawyers and the firm $5,000. It wrote that using a reliable artificial intelligence tool is not improper in itself, but that the rules give lawyers the duty to make sure their filings are accurate.

A good answer includes:

- the responsibility of the lawyers who filed the brief;
- the missing check of the citations in a source of truth, also after signs that something was wrong;
- the court's position: an AI tool may be used, but the responsibility for the accuracy of the filing stays with the lawyers.

## Measurements from the notebook

Reference implementation, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, exact match / mean F1 / F1 ≥ 0.5, Polish | reference: 1.00 / 1.000 / 1.00; sentences: 0.00 / 0.167 / 0.00; negations: 0.00 / 0.152 / 0.00; other short answers: 0.00 / 0.020 / 0.04; "I don't know": 0.00 / 0.040 / 0.06 |
| Experiment 1, the same in English | reference: 1.00 / 1.000 / 1.00; sentences: 0.00 / 0.321 / 0.58; negations: 0.00 / 0.220 / 0.08; other short answers: 0.00 / 0.020 / 0.04; "I don't know": 0.00 / 0.000 / 0.00 |
| Experiment 1, the question about the boxes, F1 in Polish | "Nie." 1.000; "Robot nie może pobrać kartonów." 0.333; "Robot może pobrać kartony." 0.000; "Tak." 0.000; "Nie wiem." 0.667 |
| Experiment 2, accuracy on 304 questions | network 68.4%; *n* = 3: 49.0%; *n* = 5: 60.9%; *n* = 7: 67.1% |
| Experiment 2, calibration (mean confidence → accuracy, number of answers) | network: 0.42 → 0.29 (28), 0.68 → 0.62 (178), 0.91 → 0.91 (98); *n* = 3: 0.41 → 0.45 (80), 0.57 → 0.47 (200), 0.78 → 0.83 (24); *n* = 5: 0.38 → 0.43 (46), 0.60 → 0.57 (159), 0.84 → 0.76 (99); *n* = 7: 0.42 → 0.62 (13), 0.60 → 0.56 (124), 0.88 → 0.76 (167) |
| Experiment 3, score at threshold *t* / best (threshold), *n* = 7 | penalty 0: 0.671 / 0.671 (0); penalty 1: 0.296 / 0.345 (0.30); penalty 3: 0.099 / 0.128 (0.85); penalty 9: −0.046 / 0.003 (0.95) |
| Experiment 3, the same for the network system | penalty 0: 0.684 / 0.684 (0); penalty 1: 0.408 / 0.408 (0.50); penalty 3: 0.204 / 0.204 (0.75); penalty 9: 0.059 / 0.059 (0.90) |
| Experiment 4, penalty 10 (20 and 200 minutes), threshold 0.909 | network: 48 answers, 3 wrong, +0.99 minutes per question; *n* = 3: 0 answers; *n* = 5: 20 answers, 2 wrong, −0.13; *n* = 7: 56 answers, 7 wrong, −1.38 |
| Notebook run time | 9.7–10.0 s per language version, environment and kernel start included |
