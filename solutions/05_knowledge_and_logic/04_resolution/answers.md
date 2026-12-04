**English** | [Polski](answers.pl.md)

# Lesson 5.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/05_knowledge_and_logic/04_resolution/README.md).

## Part A

### Exercise 1: conjunctive normal form

```python
CNF = [{"P", "R"}, {"~Q", "R"}, {"~P", "Q", "~R"}]
```

<!-- generated:cnf-steps example=cnf_exercise lang=en -->
The formula: (P ⇒ Q) ⇔ R.

| Step | The formula after the step |
|---|---|
| 1. remove ⇔ | ((P ⇒ Q) ⇒ R) ∧ (R ⇒ (P ⇒ Q)) |
| 2. remove ⇒ | (¬(¬P ∨ Q) ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |
| 3. move ¬ inwards | ((P ∧ ¬Q) ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |
| 4. distribute ∨ over ∧ | (P ∨ R) ∧ (¬Q ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |

The clauses (the order of literals in a clause does not matter):

1. P ∨ R
2. ¬Q ∨ R
3. ¬P ∨ Q ∨ ¬R
<!-- /generated -->

The key is step 4: (*P* ∧ ¬*Q*) ∨ *R* distributes into (*P* ∨ *R*) ∧ (¬*Q* ∨ *R*). The tests also accept another equivalent form, e.g. with extra clauses that follow from these three.

### Exercise 2: proof by contradiction

```python
PROOF = [
    (4, 13, {"~D12", "W11", "W22"}),
    (3, 14, {"W11", "W22"}),
    (2, 15, {"W11"}),
    (1, 16, set()),
]
```

<!-- generated:resolution-trace example=resolution_exercise lang=en -->
The knowledge base KB: ¬W11; ¬W22; D12; D12 ⇔ (W11 ∨ W13 ∨ W22); ¬D21; D21 ⇔ (W11 ∨ W22 ∨ W31). The query: W13.

The clauses of KB ∧ ¬W13 in CNF:

1. ¬W11
2. ¬W22
3. D12
4. ¬D12 ∨ W11 ∨ W13 ∨ W22
5. D12 ∨ ¬W11
6. D12 ∨ ¬W13
7. D12 ∨ ¬W22
8. ¬D21
9. ¬D21 ∨ W11 ∨ W22 ∨ W31
10. D21 ∨ ¬W11
11. D21 ∨ ¬W22
12. D21 ∨ ¬W31
13. ¬W13 (from the negated query)

| Clause | Resolvent of | Resolvent |
|---|---|---|
| 14 | 4 and 13 | ¬D12 ∨ W11 ∨ W22 |
| 15 | 3 and 14 | W11 ∨ W22 |
| 16 | 2 and 15 | W11 |
| 17 | 1 and 16 | □ |

The empty clause □ is a contradiction, so KB ⊨ W13.
<!-- /generated -->

This is the same proof as in the lesson's section "Intuition", only with the negated query: we assume ¬W13 and reach a contradiction. An order that starts with clauses 3 and 4 (W11 ∨ W13 ∨ W22) and then removes W11, W22 and W13 is just as good. Clauses 5–12 are not needed: resolution does not have to use the whole base.

## Part B

The reference solution follows the lesson's pseudocode: `resolve` goes over the literals of the first clause and leaves out tautologies, and `pl_resolution` resolves every pair of clauses round after round and stops when a round brings nothing new.

Alternatives:

- [resolve_keeps_tautologies.py](alternatives/resolve_keeps_tautologies.py) keeps resolvents with a pair *A* and ¬*A*. It is correct but slower: in the robot's small hall one question takes several times more work;
- [given_clause_loop.py](alternatives/given_clause_loop.py) takes the clauses one by one from a queue and resolves each only with the clauses taken before it, so no pair is resolved twice.

## Review questions

### 1. An indirect proof

Resolution is sound, but it does not derive every conclusion directly: from *A* it will not obtain *A* ∨ *B*, although that follows. It is, however, refutation complete: it derives □ from every contradictory set of clauses. KB ⊨ *α* exactly when KB ∧ ¬*α* is contradictory, so by looking for □ in the clauses of KB ∧ ¬*α*, resolution decides every question of entailment.

A good answer includes:

- the link KB ⊨ *α* ⇔ KB ∧ ¬*α* contradictory;
- the point that resolution is not complete for direct derivation, but is refutation complete.

### 2. A cheap proof, expensive ignorance

When the conclusion follows, resolution stops at the first empty clause. A proof of safety is short, because a dry neighbouring cell gives it in two steps, so □ appears already in the second round. When the conclusion does not follow, □ never appears, and resolution can only tell after producing all the clauses it can. With each visited cell the base gains symbols and clauses, and the number of possible resolvents grows exponentially: 145, 302, 1197, 2535 and more than 3000 clauses after successive moves.

A good answer includes:

- stopping at the first □ against the need to saturate for the answer "no";
- the growth of the number of clauses with the number of symbols.

### 3. Forward chaining as resolution

The rule *a* ∧ *b* ⇒ *c* is the Horn clause ¬*a* ∨ ¬*b* ∨ *c*, and the fact *a* is a unit clause. Resolving the fact with the rule removes one premise: ¬*b* ∨ *c*. When all are removed, the fact *c* remains. The premise count of lesson 5.2 is exactly the number of negated literals (premises) still left in such a clause. Forward chaining resolves only unit clauses (facts) with rules, and each fact fires each rule at most once. That is why its work is proportional to the size of the base. General resolution resolves any pairs of clauses and can build longer and longer clauses, of which there are exponentially many.

A good answer includes:

- a rule as a Horn clause and modus ponens as resolution with a fact;
- the restriction to resolution with facts as the reason for linear time.

### 4. DPLL or WalkSAT

DPLL. A cell is safe when KB ∧ W(cell) has no model, and DPLL is complete: it either finds a model or goes through the whole space and finds that there is none. WalkSAT can only find a model. When it does not find one, we cannot tell whether there is no model or it searched too briefly. For the robot that would be dangerous: "I found no model with water" does not prove there is no water.

A good answer includes:

- reducing the question of safety to unsatisfiability;
- the completeness of DPLL and the incompleteness of WalkSAT.

### 5. The hard middle

At a small *m*/*n* there are few constraints and many models, so DPLL quickly hits one. At a large *m*/*n* there are so many constraints that unit clauses and early termination cut branches after a few assignments, and the contradiction shows up quickly. Close to 4.26 clauses per symbol about half of the formulas are satisfiable: models are few, and a contradiction shows only deep in the tree, so DPLL has to go through many branches. In experiment 4 the median number of DPLL calls grew from 18 at *m*/*n* = 2 to 136 at 4.5 and fell to 44 at 7.

A good answer includes:

- an explanation of both easy ends;
- the link between difficulty and about half of the formulas being satisfiable;
- a reference to the measurement.

## Measurements from the notebook

The reference version, on the same computer as the earlier lessons:

| Measurement | Result |
|---|---|
| Experiment 1: example / exercise / a conclusion that does not follow | 9 clauses in 2 rounds / 165 in 4 / 18 in 4 |
| Experiment 2: the robot with resolution, at most 14 symbols | 6 cells, then a question would be too large; longest question 1.4 s |
| Experiment 2: the first undecided question after 3, 4, 5, 6 cells | 145, 302, 1197, 2535 clauses; from 7 cells more than 3000 |
| Experiment 2: the proof that the next cell is safe | 10 to 125 clauses, always 2 rounds |
| Experiment 3: the slowest question | model checking 0.14 s (17 symbols), resolution 1.5 s (14 symbols), DPLL 0.0004 s |
| Experiment 3: DPLL in the 5 × 5 hall | 12 of 21 dry cells, water on (2, 5) and (3, 3), questions of up to 29 symbols, about 0.01 s |
| Experiment 4: satisfiable formulas (40 symbols, 20 each) | 20/20 up to *m*/*n* = 3.5; 16/20 at 4 and 4.25; 8/20 at 4.5; 2/20 at 5; 0/20 at 6 and 7 |
| Experiment 4: median DPLL calls | 18, 20, 38, 80, 80, 136, 100, 65, 44 for *m*/*n* = 2, 3, 3.5, 4, 4.25, 4.5, 5, 6, 7 |
| Experiment 4: WalkSAT | found a model of every satisfiable formula; median flips 10, 30, 94, 86, 170, 296, 486 for *m*/*n* = 2, 3, 3.5, 4, 4.25, 4.5, 5 |
