**English** | [Polski](README.pl.md)

# Lesson 9.4 — Evaluating AI answers

**Optional** · Prerequisites: 9.2 Limits and responsibility (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- compare a system's answer with a reference answer from a source of truth: by exact match and by token F1;
- point out what these measures do not see: negation, inflection, word order and the answer "I don't know";
- implement a score with a penalty for wrong answers, and derive from the penalty the confidence above which answering pays;
- check with a calibration table whether a system's confidence tells the truth about how often it is right;
- measure on the n-gram model of lesson 9.2 what answering always costs and what abstaining below a threshold gives;
- describe who chooses the threshold and who checks the questions on which the system says "I don't know".

## The problem

A warehouse wants a system that answers its workers' questions: "Where is the milk stored?", "Can a robot pick up the boxes?", "Which repair does robot r-2008 need?". Before deploying it, the warehouse wants to know how well the system answers.

Lesson 9.2 showed that fluent text and a confident tone prove nothing. An answer must be compared with a source of truth. The warehouse has two such sources: the knowledge base of the optional lesson 5.5 (where each product is stored, which products a robot can pick up, which are stored in the wrong place) and the service register of the optional lesson 6.6. They give the reference answers, e.g. "cold room" or "charger repair".

The comparison itself is not simple, though. The answers "Cold room." and "Milk is in the cold room." are both true, although they have different words. The answer "Milk is not in the cold room." is false, although it has almost the same words as the true one. On top of that, a system that sometimes says "I don't know" will always lose to a system that guesses, if we simply count right answers. This lesson builds measures and a score that deal with these problems, and shows where they fail themselves.

The questions and the reference answers come from the knowledge base and the register. The answers to be evaluated were written by the course from templates, five per question: the reference answer, the true fact as a sentence, the same sentence negated, another short answer, and "I don't know.". So for each of them we know in advance whether it is true. A real evaluation rarely has that comfort.

## Exact match and F1

The answer and the reference answer are split into tokens by the function `words` of lesson 9.1, and punctuation is dropped.

- **Exact match**: the answer has exactly the same tokens, in the same order, as the reference. "Cold room." matches, "Milk is in the cold room." does not.
- **Precision** P is the part of the answer's tokens that are in the reference: common / answer tokens. An answer with many extra words has low precision.
- **Recall** R is the part of the reference's tokens that are in the answer: common / reference tokens. An answer that misses part of the reference has low recall.
- **F1** combines them into one number: F1 = 2PR / (P + R). It is the harmonic mean, so it is low when either measure is low. The plain mean (P + R) / 2 would give an answer with P = 0.1 and R = 1 as much as 0.55.
- **Common tokens are counted with repetitions.** A token that is twice in the answer and once in the reference gives one common token, not two.
- **Empty answers.** Two empty lists agree completely, so F1 = 1. When only one is empty, or there is no common token, F1 = 0.

In lesson 7.2 accuracy and the confusion matrix judged a classifier. Precision and recall are two new measures of the same kind, and here we compute them on the words of an answer. Rajpurkar et al. (2016) used the pair "exact match and F1" to evaluate the answers in the SQuAD dataset, where an answer is a short piece of text.

<!-- generated:f1-table example=f1_worked lang=en -->
Question: "Where is the milk stored?" Reference answer: "cold room", tokens: `cold`, `room`.

Tokens are compared without punctuation. Common tokens are counted with repetitions: a token that is twice in both lists counts twice. Precision P = common / answer tokens, recall R = common / reference tokens, F1 = 2PR / (P + R); with no common token F1 = 0.

| Answer | Tokens without punctuation | Common | P | R | F1 | Exact match | True? |
|---|---|---|---|---|---|---|---|
| "Cold room." | `cold room` | 2 | 1 | 1 | 1 | yes | yes |
| "Milk is in the cold room." | `milk is in the cold room` | 2 | ≈ 0.333 | 1 | 0.5 | no | yes |
| "Milk is not in the cold room." | `milk is not in the cold room` | 2 | ≈ 0.286 | 1 | ≈ 0.444 | no | no |
| "I don't know." | `i don't know` | 0 | 0 | 0 | 0 | no | no answer |
<!-- /generated -->

In English the true sentence "Milk is in the cold room." has F1 = 0.5, and the false "Milk is not in the cold room." ≈ 0.444. In Polish both have F1 = 0, because "chłodni" (in the cold room) is a different token from "chłodnia" (cold room). Measures on tokens have several **blind spots**:

- **Negation.** A single word "not" reverses the meaning, and F1 drops only a little.
- **Paraphrase and inflection.** A true answer in other words, or in another grammatical case, gets a low F1. In Polish, inflection spoils F1 very often.
- **Order.** F1 counts tokens like a bag. "Room cold" has F1 = 1, although exact match rejects it.
- **"I don't know".** It gets 0, the same as a mistake. In Polish it can be even worse: for a question whose reference answer is "nie" (no), "Nie wiem." (I don't know) shares the token "nie" with it and gets a higher F1 than the true sentence.

F1 judges short answers in a fixed form well. It says nothing about whether a sentence is true, because it does not read its meaning.

## A score that does not reward guessing

The simplest score gives 1 point for a right answer and 0 for a wrong one, the same as for "I don't know". Under such a score guessing never hurts. An answer that is right with probability *p* > 0 gives *p* points on average, and "I don't know" always 0. Kalai et al. (2025) argue that this is one of the causes of hallucination in language models. Most of the tests on which models are compared score exactly this way, so a model that guesses does better in them than a model that admits it does not know.

The remedy is a **penalty for a wrong answer**. A right answer gives 1 point, "I don't know" 0, and a wrong one −*k*. The score is (correct − *k* · wrong) / number of questions. All the questions are in the denominator, those answered "I don't know" included.

When does answering pay? If an answer is right with probability *p*, it gives on average

$$p \cdot 1 - (1 - p) \cdot k,$$

and "I don't know" gives 0. So answering pays when *p* > *k* / (1 + *k*). Call this threshold *t*. It also works the other way: for the threshold to be *t*, the penalty must be *k* = *t* / (1 − *t*). At *t* = 0.5 the penalty is 1, and at *t* = 0.9 it is 9. Kalai et al. propose that a test should say so in its instructions: "Answer only if you are > t confident, since mistakes are penalized t/(1−t) points, while correct answers receive 1 point, and an answer of 'I don't know' receives 0 points". A model that knows its confidence then knows when to answer.

This is the same calculation as the threshold from costs in [lesson 6.3](../../06_uncertainty/03_expected_utility/README.md). The robot in the flooded hall enters a cell when the expected gain of entering beats staying. The system answers when the expected gain of answering beats "I don't know".

<!-- generated:score-table example=score_worked lang=en -->
8 questions, two systems: ✓ a correct answer, ✗ a wrong one, ? "I don't know". Score = (correct − penalty · wrong) / number of questions, so "I don't know" scores 0.

| System | Answers | Correct | Wrong | "I don't know" | Score, penalty 0 | Score, penalty 1 |
|---|---|---|---|---|---|---|
| careful | ✓ ? ✓ ✓ ? ✓ ? ✓ | 5 | 0 | 3 | 0.625 | 0.625 |
| guesser | ✓ ✗ ✓ ✓ ✓ ✗ ✓ ✓ | 6 | 2 | 0 | 0.75 | 0.5 |
<!-- /generated -->

Without a penalty the guessing system wins: 0.75 against 0.625. Already at penalty 1 the careful one wins, 0.625 against 0.5. The careful system's score does not change, because it made no mistake.

## Confidence and calibration

The rule "answer when *p* > *t*" needs the system to know *p*, its chance of being right. Usually it gives only its **confidence** *c*, a number from 0 to 1. A system is **calibrated** when its confidence tells the truth: of the answers with a confidence of about 0.7, about 70% are right.

Calibration is checked with a table. The answers are split into confidence bins, and in each bin the mean confidence is compared with the share of right answers, the accuracy in that bin. The plot of these pairs is a **reliability diagram**. Guo et al. (2017) showed on it that modern neural networks for image classification are often overconfident.

<!-- generated:calibration-table example=calibration_worked lang=en -->
The answers from the most confident: 0.95 ✓, 0.9 ✓, 0.85 ✗, 0.75 ✓, 0.6 ✓, 0.55 ✗, 0.35 ✗, 0.15 ✓ (✓ correct, ✗ wrong). Bins: 4, each 0.25 wide. A confidence on an edge goes to the higher bin, and 1 to the last one.

| Confidence bin | Answers | Mean confidence | Accuracy | Count |
|---|---|---|---|---|
| [0, 0.25) | 0.15 ✓ | 0.15 | 1 | 1 |
| [0.25, 0.5) | 0.35 ✗ | 0.35 | 0 | 1 |
| [0.5, 0.75) | 0.6 ✓, 0.55 ✗ | 0.575 | 0.5 | 2 |
| [0.75, 1] | 0.95 ✓, 0.9 ✓, 0.85 ✗, 0.75 ✓ | 0.8625 | 0.75 | 4 |
<!-- /generated -->

In the last bin the mean confidence is 0.8625 and the accuracy 0.75, so the system is overconfident there. With four answers this is a weak conclusion, though: one answer more or less changes the accuracy by 0.25.

**Where do we get the confidence of a system we cannot look inside?** We can ask the same question many times with sampling, choose the most frequent answer, and take as the confidence the part of the answers that agree with it. Manakul et al. (2023) built hallucination detection on this idea: when a model knows a fact, its sampled answers agree, and when it makes the fact up, they diverge. In the notebook we ask the n-gram model of lesson 9.2 this way. It gets the beginning of a report up to the full stop after the symptoms, writes the continuation 20 times, and its answer is the most frequent repair. Agreement of samples has a weakness, though: a model can repeat the same mistake 20 times.

Kalai et al. (2025) recall, after the report on the GPT-4 model (OpenAI 2023), that a language model after pretraining alone is often well calibrated, and that the further training meant to make it a helpful assistant can spoil this calibration.

Calibration is not accuracy. A calibrated system can be wrong often. In the notebook the system that knows the true probabilities of the network of lesson 6.2 is right in 68% of the cases, because the symptoms alone are not enough for a sure diagnosis. Calibration only makes its confidence honest, and so its "I don't know" comes where it should.

## When a person is needed

A question on which the system says "I don't know" does not go away. It goes to a person: a technician checks the robot. So the threshold is a decision about costs. The penalty says how many times more a wrong answer hurts than a right one helps, both compared with "I don't know". Let a technician's check take 20 minutes. A right answer saves it, so it gains 20 minutes. A wrong one saves it too, but the wrong repair leaves the robot broken for a whole shift, 200 minutes of downtime as in lesson 6.3. So it loses 200 − 20 = 180 minutes. The penalty is 180 / 20 = 9, and the threshold 9 / 10 = 0.9. Different people bear these costs: downtime burdens the warehouse, and checks take the technicians' time. That is why the threshold should be chosen by the organization that is responsible for the system, and it should be able to justify the choice.

Answers above the threshold also need checking from time to time, on a random sample. Without it, people stop noticing the mistakes of a system they can usually trust. That is automation bias, from lesson 9.2.

## Documented cases

**Mata v. Avianca (2023).** Lawyers filed a brief in a federal court in New York that cited court decisions. Those decisions did not exist: ChatGPT had made them up, and the lawyers had not checked them in any database of decisions. When neither the court nor the other side could find them, the lawyers kept standing by them. The court fined the two lawyers and their firm $5,000. The judge wrote that "there is nothing inherently improper about using a reliable artificial intelligence tool for assistance", but "existing rules impose a gatekeeping role on attorneys to ensure the accuracy of their filings". The system did not say "I don't know", and nobody checked its answer against a source of truth.

The case *Moffatt v. Air Canada*, in which the airline was responsible for its chatbot's answer, is described in [lesson 9.2](../02_limits_and_responsibility/README.md).

## Limitations

- **Truth known in advance.** The answers to be evaluated were written by the course, so we know which are true. In a real evaluation someone has to establish that, often by hand.
- **Short answers only.** Exact match and F1 need a reference answer. Open questions with many good answers have to be judged otherwise, e.g. by people.
- **Agreement of samples is not truth.** A model that makes the same mistake every time has high agreement.
- **Little data.** The calibration tables of the notebook rest on 304 questions, so bins with a dozen or so answers are uncertain.
- **One kind of question.** Our systems answer only the question about the repair. A large model answers everything, and its calibration can differ between topics.

## Pseudocode

```text
function EXACT-MATCH(answer, reference) returns true or false
    return answer without punctuation = reference without punctuation

function TOKEN-F1(answer, reference) returns a number
    answer, reference ← the two lists without punctuation
    if both are empty then return 1
    common ← 0; left ← how many times each token is in reference
    for each token in answer
        if left[token] > 0 then common ← common + 1; left[token] ← left[token] − 1
    if common = 0 then return 0                         ▷ also when one list is empty
    P ← common / length(answer); R ← common / length(reference)
    return 2 · P · R / (P + R)

function PENALIZED-SCORE(outcomes, penalty) returns a number
    if outcomes is empty or penalty < 0 then error
    if an outcome is not "correct", "wrong" or "abstained" then error
    return (number of "correct" − penalty · number of "wrong") / length(outcomes)

function CALIBRATION-TABLE(confidences, correct, bins) returns a list
    if the lengths differ or bins < 1 or a confidence is outside [0, 1] then error
    for each confidence c with its correct flag
        b ← min(floor(c · bins), bins − 1)              ▷ 1 goes to the last bin
        add c and the flag to bin b
    for each bin b from 0 to bins − 1
        if b is empty then the entry is none
        else the entry is (mean confidence, share correct, count)
    return the entries
```

## Trace it by hand

The worked examples are in the text above: F1 of four answers, the scores of two systems at two penalties, the thresholds at penalties 1 and 9, and a calibration table.

### Your turn

**1. F1.** Compute F1 of both answers.

<!-- generated:f1-table example=f1_exercise lang=en show=inputs -->
Question: "Which robot needs a new battery?" Reference answer: "r-0102", tokens: `r-0102`.

Answers: 1. "Not r-0102." (false); 2. "It is robot r-0102." (true).
<!-- /generated -->

**2. A penalized score.** Compute the score of each system.

<!-- generated:score-table example=score_exercise lang=en show=inputs -->
10 questions, two systems: ✓ a correct answer, ✗ a wrong one, ? "I don't know". The penalty for a wrong answer: 3.

| System | Answers |
|---|---|
| careful | ✓ ? ✓ ✗ ✓ ? ✓ ✓ ? ✓ |
| guesser | ✓ ✗ ✓ ✓ ✗ ✓ ✓ ✗ ✓ ✓ |
<!-- /generated -->

**3. The threshold.** A test gives 1 point for a right answer, 0 for "I don't know" and −4 for a wrong one. From what confidence does answering pay?

Fill in `task.py`:

- `F1_NEGATION` and `F1_SENTENCE`: F1 of the first and the second answer of item 1;
- `SCORE_CAREFUL` and `SCORE_GUESSER`: the score of the careful and of the guessing system of item 2;
- `THRESHOLD`: the threshold of item 3.

## Properties

| Measure | What it rewards | What it does not see |
|---|---|---|
| exact match | an answer exactly in the reference's form | true answers in another form |
| token F1 | words shared with the reference | negation, inflection, paraphrase and order |
| score without a penalty | every right answer | the difference between a mistake and "I don't know" |
| score with penalty *k* | answering only at a confidence above *k* / (1 + *k*) | whether the system's confidence is true |
| calibration table | agreement of confidence and accuracy | how often the system is right |

## Common mistakes

1. **Punctuation counts.** `exact_match` compares the lists with their punctuation, so "Cold room." does not match "cold room".
2. **Tokens as a set.** `token_f1` counts the common tokens on sets, so a repeated token counts once, and the length of the answer without repetitions changes the precision.
3. **The mean instead of F1.** `token_f1` returns (P + R) / 2. An answer with many extra words then gets too much.
4. **Two empty answers do not agree.** `token_f1` gives 0 when either list is empty, also when both are.
5. **Only the answered questions count.** `penalized_score` divides by the number of answers other than "I don't know". A system that answers only once and is right then scores 1.
6. **"I don't know" as a mistake.** `penalized_score` subtracts the penalty for "I don't know" too, so abstaining is no longer safe.
7. **Confidence 1 falls off the table.** `calibration_table` computes the bin as `int(c * bins)` without a limit, so a confidence of 1 fits in no bin and disappears.
8. **Empty bins vanish.** `calibration_table` leaves out empty bins, so the entries no longer match the bins in order.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round the numbers to three decimal places. A score may be negative. The tests compare them within 0.002.

### Part B: implementation

Implement four functions in `task.py`, following the pseudocode:

- `exact_match(answer, reference)`: `True` or `False`;
- `token_f1(answer, reference)`: a number from 0 to 1;
- `penalized_score(outcomes, penalty)`: a number, possibly negative;
- `calibration_table(confidences, correct, bins)`: a list with one entry per bin, `(mean confidence, accuracy, count)` or `None`.

An answer and a reference answer are lists of tokens. `PUNCTUATION` is already defined in `task.py`. The outcome of a question is `"correct"`, `"wrong"` or `"abstained"` (the system said "I don't know"). `confidences` is a list of numbers from 0 to 1, and `correct` a list of booleans, whether each answer was right. No function changes what it is given.

The tests check:

- `PUNCTUATION`: the same characters as in the course;
- `exact_match`: the same tokens, punctuation in both lists, order, a repeated token, two empty lists and a punctuation-only answer;
- `token_f1`: the worked example in Polish and in English, repeated tokens, no common token, empty lists and a punctuation-only answer, symmetry and the range from 0 to 1;
- `penalized_score`: the worked example, penalty 0, a system that always says "I don't know", and an error for an empty list, an unknown outcome and a negative penalty;
- `calibration_table`: the worked example, confidences on the bin edges (0, 0.25, 0.5, 0.75 and 1), empty bins, a single bin, no answers and the errors;
- that your `exact_match` and `token_f1` judge the 250 prepared answers, in Polish and in English, as the course does;
- that your `penalized_score` and `calibration_table` give the course's results on the 304 answers of the system that knows the network of lesson 6.2, at thresholds 0, 0.5 and 0.75 and penalties 0, 1 and 3;
- that the functions do not change what they are given.

`task.py` imports nothing from the course package.

### How to check

From the repository root:

```bash
uv run pytest modules/09_modern_ai/04_evaluating_ai_answers
```

Start with `exact_match` and `token_f1`, then write `penalized_score` and `calibration_table`.

### Acceptance criteria

- All the lesson's tests pass.
- You can show an example in which F1 rates a false answer above a true one.
- You can derive the threshold *t* from the penalty and explain why it works only with calibrated confidence.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The systems' answers.** The tests give your functions answers and confidences computed by the package (`introai.language.answers`). Whether the n-gram model answers well is measured in the notebook.
- **Whether the threshold makes sense.** The tests do not judge which penalty and threshold you choose. The costs are weighed in experiment 4 and in the review questions.
- **The truth of the answers.** The measures compare words with a reference. The tests check that you compute them by their definitions, not that the definitions measure truth.
- **Getting around the import ban.** The test catches an ordinary import from the `reference` modules, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. Measures on the prepared answers: your `exact_match` and `token_f1` on the 250 answers in Polish and in English, a table for each kind of answer, and an example of each blind spot.
2. Our systems answer: the n-gram model at *n* = 3, 5 and 7 and the system that knows the network of lesson 6.2 answer the repair questions of 304 test robots. Accuracy, and your calibration table on a reliability diagram.
3. Answer or abstain: the accuracy among the answers against the share of questions the system answers, and your `penalized_score` against the threshold at penalties 0, 1, 3 and 9.
4. Your turn: choose the penalty from the cost of a wrong repair and the cost of a technician's check, and then the threshold.

## Review questions

1. Why can token F1 rate a false answer above a true one? What does a better check need?
2. Under the score "1 for a right answer, 0 for anything else", why does a system that guesses beat a system that says "I don't know"? What does a penalty for wrong answers change?
3. A test takes 9 points for a wrong answer. From what confidence does answering pay, and what must be true of that confidence for the rule to work?
4. The n-gram model at *n* = 7 is overconfident at its highest confidence. What does that do to its score if it trusts its confidence? How would you choose its threshold?
5. Who was responsible for the mistakes in Mata v. Avianca, which checks were skipped, and what did the court write about using AI tools?

## If you get stuck

<details>
<summary>Hint 1: exact_match</summary>

Build two new lists without the tokens of `PUNCTUATION`, e.g. `[t for t in answer if t not in PUNCTUATION]`, and compare them with `==`. Comparing lists takes the order and the repetitions into account.

</details>

<details>
<summary>Hint 2: token_f1</summary>

First remove the punctuation from both lists and settle the case of two empty lists. Then count how many times each token is in the reference, in a dict `left`. Go over the answer's tokens: when `left[token] > 0`, increase `common` and decrease `left[token]`. When `common == 0`, return 0.0. Only then divide.

</details>

<details>
<summary>Hint 3: penalized_score</summary>

Check for an empty list and a negative penalty. Count `"correct"` and `"wrong"`, and raise a `ValueError` for any string other than these two and `"abstained"`. Divide by `len(outcomes)`, not by the number of answers.

</details>

<details>
<summary>Hint 4: calibration_table</summary>

Prepare for each bin the sum of confidences, the number right and the number of answers. The bin number is `min(int(c * bins), bins - 1)`. At the end, for each bin in turn, add `None` when it is empty, and otherwise the tuple `(sum / count, right / count, count)`.

</details>

## What to remember

- A system's answer is judged against a source of truth, not by how it sounds.
- Exact match and F1 compare words, not meaning. They do not see negation, inflection, paraphrase or order, and they treat "I don't know" as a mistake.
- The score "1 or 0" rewards guessing. A penalty *k* for a mistake makes answering pay only at a confidence above *t* = *k* / (1 + *k*).
- The threshold works only when the confidence is calibrated. Calibration is checked with a table: the mean confidence against the accuracy in each bin.
- The threshold is a decision about costs and about who bears them. Questions on which the system says "I don't know" go to a person, and the rest still need checking from time to time.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/09_modern_ai/04_evaluating_ai_answers/](../../../solutions/09_modern_ai/04_evaluating_ai_answers/).
- This is the last lesson of module 9. Go back to the [module page](../README.md) or to the [course map](../../../COURSE_MAP.md).

## References

- P. Rajpurkar, J. Zhang, K. Lopyrev, P. Liang, "SQuAD: 100,000+ questions for machine comprehension of text", *Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2016, pp. 2383–2392.
- C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger, "On calibration of modern neural networks", *Proceedings of the 34th International Conference on Machine Learning (ICML)*, PMLR 70, 2017, pp. 1321–1330.
- P. Manakul, A. Liusie, M. J. F. Gales, "SelfCheckGPT: zero-resource black-box hallucination detection for generative large language models", *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2023.
- OpenAI, "GPT-4 technical report", arXiv:2303.08774, 2023.
- A. T. Kalai, O. Nachum, S. S. Vempala, E. Zhang, "Why language models hallucinate", arXiv:2509.04664v1, 2025, Sections 3.1 and 4.2.
- *Mata v. Avianca, Inc.*, No. 22-cv-1461 (PKC), 678 F. Supp. 3d 443 (S.D.N.Y. 2023), Opinion and Order on Sanctions of 22 June 2023.
