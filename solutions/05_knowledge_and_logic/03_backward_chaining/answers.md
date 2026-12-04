**English** | [Polski](answers.pl.md)

# Lesson 5.3 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/05_knowledge_and_logic/03_backward_chaining/README.md).

## Part A

```python
QUESTIONS = ["a", "b", "c"]
WHY = ["g", "d"]
HOW = ["g: from f", "  f: from c", "    c: observed"]
```

<!-- generated:bc-trace example=bc_exercise lang=en -->
Rules:

1. d ∧ e ⇒ g
2. f ⇒ g
3. a ∧ b ⇒ d
4. c ⇒ d
5. b ∧ h ⇒ e
6. c ⇒ f

Goal: g. The user's answers: a yes, b no, c yes, h yes.

| Question | Observation | Chain of goals ("why?") | Answer |
|---|---|---|---|
| 1 | a | g → d | yes |
| 2 | b | g → d | no |
| 3 | c | g → d | yes |

Goal g is proved by rule 2. The proof ("how?"):

```text
g: from f
  f: from c
    c: observed
```
<!-- /generated -->

Rule 1 needs *d* and *e*. *d* first tries rule 3: *a* yes, *b* no, so rule 3 fails; then rule 4: *c* yes, so *d* is proved. The question about *c* comes while proving *d* for the goal *g*, hence the chain [*g*, *d*]. Then *e* needs rule 5, that is *b* and *h*. The answer about *b* is already known (no), so the system does not ask again and drops the rule before *h*. It never asks about *h*. Rule 1 fails, and rule 2 needs *f*; *f* follows from *c*, whose answer is known too. Hence the proof of *g* by rule 2.

## Part B

The reference solution follows the lesson's pseudocode: an inner function `prove(fact, chain)` with a dict of answers and a `for … else` loop over the premises; `explain` is recursive and adds two spaces per level.

Alternatives:

- [explain_with_a_stack.py](alternatives/explain_with_a_stack.py) walks the proof with a stack instead of recursion;
- [memo_in_a_closure.py](alternatives/memo_in_a_closure.py) remembers the answers in a small function wrapped around `ask`.

## Review questions

### 1. Fewer questions

Backward chaining starts from a specific goal and asks only about the observations on the paths it explores. Forward chaining does not know which observations will be needed, so it must know them all. In experiment 1 the system asked 3 to 7 questions, while forward chaining would need 17 observations. Forward chaining is better when the data arrives by itself anyway (sensors, logs), when we want all conclusions at once (e.g. all alarms), or when many goals share the same paths.

A good answer includes:

- goal-driven against data-driven;
- the numbers of the experiment or an example;
- at least one situation in which forward chaining is better.

### 2. Why remember the answers

A question costs: the operator has to check something, sometimes walk to the robot or run a test. Asking the same thing twice wastes their time and undermines trust in the system. If the user answered differently the second time, the base would hold conflicting observations. Remembering answers also saves computation: an observation needed by many rules is settled once.

A good answer includes the cost of a question for a person and the problem of inconsistent answers.

### 3. Cycles and completeness

If a goal has a proof, it also has a proof in which no goal repeats on a path from the root to a leaf. When *a* appears again lower in the proof of *a*, the whole subtree of the upper *a* can be replaced by the subtree of the lower one, which proves the same thing in fewer steps. Cutting the paths with a repeated goal therefore loses no proof. The tests check this on random bases: backward chaining proves exactly what forward chaining derives.

A good answer includes the argument about shortening a proof (or its intuition) and the conclusion that protecting against cycles does not cost completeness.

### 4. Certain of a wrong diagnosis

The system would have to express uncertainty: how far it trusts each sensor, and how often each fault happens. With these numbers it could compute the probability of each diagnosis, notice that one observation changes everything, and ask for the key reading to be checked again. That leads to module 6 (Bayes' theorem and Bayesian networks).

A good answer includes uncertain observations, probabilities of diagnoses, and the possibility to check again.

### 5. Why MYCIN was not used

MYCIN's authors name, among other things, ethical and legal issues (who is responsible for a wrong decision of the system) and the difficulty of fitting the system into daily work with the technology of the time. Add the time needed to enter data and hold the dialog, the trust of physicians, and the need to keep the rules in line with new medical knowledge. The quality of the answers is only one of the conditions for deployment.

A good answer includes at least two reasons other than the quality of the answers, including responsibility.

## Measurements from the notebook

The reference version, with the recommendations in the order of `DIAGNOSES`:

| The robot's state | Diagnosis | Questions |
|---|---|---|
| broken charger | repair_charger | 4 |
| worn battery | replace_battery | 3 |
| overload | reduce_load | 4 |
| dirty lidar | clean_lidar | 5 |
| radio fault | replace_radio | 7 |
| healthy robot | none | 5 |
| forward chaining | — | all 17 observations |

One wrong observation (the charger's LED "on" although the charger is broken) changes the diagnosis from repair_charger to replace_battery, with an equally convincing explanation.
