**English** | [Polski](answers.pl.md)

# Lesson 5.1 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/05_knowledge_and_logic/01_propositional_logic/README.md).

## Part A

### Exercise 1: a truth table

```python
KB_TRUE = [False, False, True, False, False, True, False, False]
ENTAILS = {"Q <=> ~P": True, "R": False, "~(P & Q)": True}
```

<!-- generated:truth-table example=truth_table_exercise lang=en -->
The knowledge base KB consists of the sentences: P ∨ Q; P ⇒ R; ¬(Q ∧ R). Queries: Q ⇔ ¬P; R; ¬(P ∧ Q).

| P | Q | R | P ∨ Q | P ⇒ R | ¬(Q ∧ R) | KB |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| 0 | 0 | 1 | 0 | 1 | 1 | 0 |
| **0** | **1** | **0** | **1** | **1** | **1** | **1** |
| 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 0 | 1 | 0 |
| **1** | **0** | **1** | **1** | **1** | **1** | **1** |
| 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 1 | 0 | 0 |

Models of KB (rows in bold, symbols in the order P Q R): 010, 101.

| Model of KB | Q ⇔ ¬P | R | ¬(P ∧ Q) |
|---|---|---|---|
| 010 | 1 | 0 | 1 |
| 101 | 1 | 1 | 1 |
| Entailed by KB? | yes | no | yes |
<!-- /generated -->

KB has two models: 010 and 101. In the first only *Q* is true, in the second *P* and *R*. The sentence *Q* ⇔ ¬*P* is true in both, so it follows from KB. *R* is false in the model 010, so it does not follow from KB, although it is possible. ¬(*P* ∧ *Q*) is true in both models.

### Exercise 2: the robot in the 3 × 4 hall

```python
MODELS = 4
SAFE = [(3, 1), (3, 2)]
WATER = [(1, 3)]
```

<!-- generated:hall-models example=hall_exercise lang=en -->
A 3 × 4 hall. The robot visited (1, 1), (1, 2), (2, 1), (2, 2) and (2, 3), in this order.

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | dry | damp | ? | |
| 2 | dry | dry | damp | ? |
| 3 | ? | ? | ? | |

The frontier cells (1, 3), (2, 4), (3, 1), (3, 2) and (3, 3) may each have water or not: 32 assignments.

| W13 | W24 | W31 | W32 | W33 | Agrees with the percepts? |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | no |
| 0 | 0 | 0 | 0 | 1 | no |
| 0 | 0 | 0 | 1 | 0 | no |
| 0 | 0 | 0 | 1 | 1 | no |
| 0 | 0 | 1 | 0 | 0 | no |
| 0 | 0 | 1 | 0 | 1 | no |
| 0 | 0 | 1 | 1 | 0 | no |
| 0 | 0 | 1 | 1 | 1 | no |
| 0 | 1 | 0 | 0 | 0 | no |
| 0 | 1 | 0 | 0 | 1 | no |
| 0 | 1 | 0 | 1 | 0 | no |
| 0 | 1 | 0 | 1 | 1 | no |
| 0 | 1 | 1 | 0 | 0 | no |
| 0 | 1 | 1 | 0 | 1 | no |
| 0 | 1 | 1 | 1 | 0 | no |
| 0 | 1 | 1 | 1 | 1 | no |
| **1** | **0** | **0** | **0** | **0** | **yes** |
| **1** | **0** | **0** | **0** | **1** | **yes** |
| 1 | 0 | 0 | 1 | 0 | no |
| 1 | 0 | 0 | 1 | 1 | no |
| 1 | 0 | 1 | 0 | 0 | no |
| 1 | 0 | 1 | 0 | 1 | no |
| 1 | 0 | 1 | 1 | 0 | no |
| 1 | 0 | 1 | 1 | 1 | no |
| **1** | **1** | **0** | **0** | **0** | **yes** |
| **1** | **1** | **0** | **0** | **1** | **yes** |
| 1 | 1 | 0 | 1 | 0 | no |
| 1 | 1 | 0 | 1 | 1 | no |
| 1 | 1 | 1 | 0 | 0 | no |
| 1 | 1 | 1 | 0 | 1 | no |
| 1 | 1 | 1 | 1 | 0 | no |
| 1 | 1 | 1 | 1 | 1 | no |

- safe (no water in any agreeing assignment): (3, 1), (3, 2)
- surely water: (1, 3)
- unknown: (2, 4), (3, 3)
<!-- /generated -->

Cells (3, 1) and (3, 2) are next to the dry (2, 1) and (2, 2), so there is no water on them. Cell (1, 2) is damp, and the robot has stood on its neighbours (1, 1) and (2, 2), so water must stand on (1, 3). Cell (2, 3) is damp, but the water on (1, 3) already explains that, so nothing is known about (2, 4) and (3, 3): each of the four combinations of "water / no water" on these two cells agrees with the readings.

## Part B

The reference solution follows the lesson's pseudocode. `evaluate` checks the formula's type and calls itself recursively on its parts; `tt_entails` goes through the models from `itertools.product` and stops at the first counter-model.

Alternatives:

- [evaluate_with_match.py](alternatives/evaluate_with_match.py) picks the case with a `match` statement;
- [tt_entails_recursive.py](alternatives/tt_entails_recursive.py) is the textbook's TT-CHECK-ALL: it fixes the value of one symbol and calls itself for the rest; the `and` operator ends the search at the first counter-model;
- [iff_as_two_implications.py](alternatives/iff_as_two_implications.py) writes the moisture rule as two implications, which together mean the same as the biconditional.

## Review questions

### 1. An inconsistent knowledge base

KB entails α if α is true in every model of KB. An inconsistent base has no models, so the condition holds for every α: there is no model that could be a counter-example. If the robot's sensor were wrong once (e.g. showed *dry* next to water that other readings had already pointed to), the base would become inconsistent. Then it would "follow" from the base that every cell is safe, and the robot could drive straight into water. Propositional logic has no way to take into account that an observation may be wrong. Module 6 deals with that.

A good answer includes:

- that an inconsistent base has no models, so there is no counter-example;
- the consequence for the robot: every cell "safe";
- the remark that logic cannot express uncertain observations.

### 2. The robot that got stuck

It is not a bug. Model checking is sound and complete: it answers "yes" exactly when the sentence follows from the base. For cells (2, 4) and (3, 3) of the 4 × 4 hall there are models of the base with water and without it, so their safety does not follow from the robot's knowledge. To move on, the robot would need more observations, and it could only get them on cells whose safety it does not know. A person would estimate the risk: which cell is most likely dry. Propositional logic cannot do that; it takes probability (module 6).

A good answer includes:

- that inference is sound and complete, so the answer "I don't know" is true;
- that both variants (with water and without) agree with the knowledge;
- what could help: more observations or probability.

### 3. Why a biconditional

The robot relies mostly on dry cells: the reading ¬*D* should tell it that the neighbouring cells are dry. From the biconditional *D* ⇔ (*W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …) and ¬*D* follows ¬(*W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …), that is no water at any neighbour. From the implication *D* ⇒ (…) alone with ¬*D* nothing follows, because an implication with a false antecedent is true whatever the rest. A robot with such a rule cannot prove any cell safe and never leaves the start.

A good answer includes:

- what follows from ¬*D* with the biconditional;
- why an implication with a false antecedent says nothing;
- the consequence: the robot stays where it is.

### 4. A question with 40 symbols

40 symbols mean 2<sup>20</sup> times as many models as 20 symbols. If 20 symbols take a second, 40 symbols take about a million seconds, almost 12 days for a single question.

A good answer includes the calculation 2<sup>40</sup> / 2<sup>20</sup> = 2<sup>20</sup> ≈ 10<sup>6</sup> and the result in days.

### 5. A knowledge base and a world model

The agent with a model in lesson 1.3 kept an internal state, e.g. the visited cells, and its rules of action were written by a programmer with one task in mind. A knowledge base keeps knowledge as sentences, and a general inference mechanism gives the answers. We gain:

- knowledge separate from inference: new facts are new sentences, not new code;
- the ability to ask any question (ASK), including one the programmer did not think of;
- an answer that is a proof, so it can be checked.

We pay with the cost of inference.

A good answer includes at least two of these gains and the cost.

## Measurements from the notebook

The reference version, on the same computer as the earlier lessons:

| Measurement | Result |
|---|---|
| Model checking, a chain of implications: 10 / 14 / 16 / 18 / 20 symbols | 0.001 / 0.013 / 0.052 / 0.22 / 0.90 s |
| 4 × 4 hall: cells visited | 9 of 13 dry, then the robot is stuck |
| 4 × 4 hall: questions | 22 questions; up to 22 symbols; the longest 2.2 s; about 18 s in all including the search for water |
| 4 × 4 hall: water | located at (1, 4) and (4, 2); (2, 4) and (3, 3) undecided |
| 5 × 5 hall, at most 20 symbols per question | the robot stops after 8 cells; it did not ask about 5 frontier cells |
