**English** | [Polski](answers.pl.md)

# Lesson 5.2 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/05_knowledge_and_logic/02_forward_chaining/README.md).

## Part A

```python
ORDER = ["a", "b", "d", "c", "e", "f", "g"]
COUNTS = [0, 0, 0, 0, 1, 0, 0]
```

<!-- generated:fc-trace example=fc_exercise lang=en -->
Rules:

1. a ⇒ d
2. b ∧ d ⇒ e
3. c ∧ e ⇒ f
4. a ∧ f ⇒ g
5. d ∧ h ⇒ g
6. b ⇒ c
7. e ∧ g ⇒ b

Facts at the start: a, b.

| Step | Fact from the agenda | Counts that change | Rules fired | Agenda after the step |
|---|---|---|---|---|
| 1 | a | rule 1: 0, rule 4: 1 | 1 | b, d |
| 2 | b | rule 2: 1, rule 6: 0 | 6 | d, c |
| 3 | d | rule 2: 0, rule 5: 1 | 2 | c, e |
| 4 | c | rule 3: 1 | — | e |
| 5 | e | rule 3: 0, rule 7: 1 | 3 | f |
| 6 | f | rule 4: 0 | 4 | g |
| 7 | g | rule 7: 0 | 7 | b |
| 8 | b | already known, skipped | — | — |

Known facts, in order: a, b, d, c, e, f, g. Counts at the end: 0, 0, 0, 0, 1, 0, 0.
<!-- /generated -->

Two places are easy to miss. After *b* the agenda holds *d*, *c* in this order, because *d* got onto it earlier (from rule 1, with fact *a*), and *c* only with fact *b*. At the end rule 7 derives *b* a second time; *b* is already known, so it is skipped and the counts do not change. Rule 5 never fires, because *h* is not known: its count stays at 1.

## Part B

The reference solution follows the lesson's pseudocode. The known facts are kept in a list, because the result must keep the order.

Alternatives:

- [saturation_loop.py](alternatives/saturation_loop.py) goes over all rules again and again until nothing new is added. It is slower and gives the facts in another order, but the same set;
- [fc_entails_via_forward_chain.py](alternatives/fc_entails_via_forward_chain.py) checks whether the query is in the result of `forward_chain`.

## Review questions

### 1. A rule as a Horn clause

*a* ∧ *b* ⇒ *c* ≡ ¬(*a* ∧ *b*) ∨ *c* ≡ ¬*a* ∨ ¬*b* ∨ *c*. The clause has exactly one literal without a negation (*c*), so it is a definite clause, and hence a Horn clause.

A good answer includes the transformation through the equivalence for implication and De Morgan's law, and the count of literals without a negation.

### 2. What Horn rules buy

Speed. Model checking costs 2<sup>*n*</sup>, while forward chaining with an index grows linearly with the size of the base. We pay with expressive power: no disjunction and no negation in a conclusion. In many applications (diagnostics, business rules, configuration) knowledge has the form "if … then …" anyway, so the price is low.

A good answer includes the comparison of costs and what we lose.

### 3. A loop without end

The smallest example is the rules *a* ⇒ *b* and *b* ⇒ *a* with the fact *a*. If every fact taken from the agenda triggers the rules whose premises are all known, *a* adds *b*, *b* adds *a*, *a* adds *b* again and so on: the agenda never empties. The version with counts ends even without skipping known facts: each count passes 0 only once, so each rule fires at most once. In it, though, a fact counted twice gives wrong conclusions (mistake 3), and facts repeat in the result.

A good answer includes an example with a cycle, the mechanism that breaks it (the set of known facts), and the reason why the counts end the loop on their own (each passes 0 only once).

### 4. The robot on Horn rules

It is not a coincidence. In this hall a cell is safe exactly when that follows from a dry neighbour: a damp cell only says that water stands somewhere next to it, and water may stand on several cells, so pointing at one puddle does not prove another cell dry. The Horn rule "a dry cell ⇒ its neighbours are safe" therefore expresses all the knowledge about safety. What the robot lacks is the ability to point at water: that takes reasoning with a disjunction ("water on *W*<sub>1</sub> or *W*<sub>2</sub>, and *W*<sub>1</sub> is ruled out"), which Horn rules cannot express.

A good answer includes:

- why safety follows only from dry neighbours;
- what is missing: locating the water, and why that needs a disjunction.

### 5. Monotonicity

Adding a sentence to a base can only shrink the set of its models. If α was true in all models of the old base, it is true in all models of the new one too, so no conclusion disappears. The exception "the robot works, unless…" would require withdrawing a conclusion after new information arrives. Classical logic cannot do that; it takes non-monotonic logics, negation as failure (as in Prolog), or probability.

A good answer includes the argument about models and an example of an exception.

## Measurements from the notebook

The reference version, on the same computer as the earlier lessons:

| Measurement | Result |
|---|---|
| Observations: the light, slow charging, the LED off | power_fault, charger_fault, repair_charger |
| Observations: slow and hot motor, normal load, Wi-Fi near the access point | motor_overload, radio_fault, motor_worn, replace_radio, repair_motor |
| The robot on Horn rules: 3 × 4 / 4 × 4 / 5 × 5 hall | 8 / 9 / 12 cells, under 0.001 s |
| The robot with model checking, 3 × 4 hall | 8 cells in 1.2 s, water at (2, 3) |
| A chain of 1000 / 2000 / 4000 / 8000 rules: without an index | 0.034 / 0.090 / 0.37 / 1.55 s |
| The same with an index | 0.0002 / 0.0004 / 0.0008 / 0.0017 s |
