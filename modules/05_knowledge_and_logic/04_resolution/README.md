**English** | [Polski](README.pl.md)

# Lesson 5.4 — Resolution

**Optional** · Prerequisites: 5.3 Backward chaining and an expert system (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- convert any sentence of propositional logic to conjunctive normal form (CNF);
- carry out a proof by contradiction with the resolution rule by hand;
- implement resolution and explain when it stops;
- compare resolution, model checking and DPLL on the questions of the robot from lesson 5.1;
- explain how WalkSAT differs from DPLL and what it cannot do.

## The problem

The robot of lesson 5.1 asked its knowledge base whether the next cell was dry, and checked every model. Each new symbol doubled the work: in a 5 × 5 hall one question would take minutes. Forward chaining in lesson 5.2 took a fraction of a millisecond, but only on Horn rules. It could not locate a puddle, because that takes reasoning by elimination: "water stands on one of three cells, it is not on two of them, so it is on the third".

A mathematician does not check every model. They derive the conclusion step by step from the sentences they already have. This lesson shows one rule of inference, **resolution**, that is enough to prove every conclusion of propositional logic. It also shows what that costs, and two methods that are faster in practice.

## Intuition

The robot stands on cell (1, 2) and feels damp. So it knows that water stands on (1, 1), (1, 3) or (2, 2):

> W11 ∨ W13 ∨ W22

The robot has already stood on (1, 1), so ¬W11. Together these two sentences give a shorter one:

> W13 ∨ W22

It has been on (2, 2) too, so ¬W22. What remains is:

> W13

In each step one sentence contains a literal and the other its negation, and both disappear. The rest of both sentences goes into the conclusion. That is the whole resolution rule. To apply it to any sentence, we first write sentences in one simple form.

## Conjunctive normal form

- A **literal** is a symbol or its negation: W13, ¬W11.
- A **clause** is a disjunction of literals: W11 ∨ W13 ∨ W22. A single literal is a clause too.
- A sentence is in **conjunctive normal form** (CNF) when it is a conjunction of clauses: (¬D11 ∨ W12 ∨ W21) ∧ (D11 ∨ ¬W12).

Every sentence of propositional logic has an equivalent CNF. The conversion takes four steps:

1. **Remove ⇔:** replace *α* ⇔ *β* with (*α* ⇒ *β*) ∧ (*β* ⇒ *α*).
2. **Remove ⇒:** replace *α* ⇒ *β* with ¬*α* ∨ *β*.
3. **Move ¬ inwards:** ¬(*α* ∧ *β*) is ¬*α* ∨ ¬*β*, and ¬(*α* ∨ *β*) is ¬*α* ∧ ¬*β* (De Morgan's laws); ¬¬*α* is *α*.
4. **Distribute ∨ over ∧:** replace (*α* ∧ *β*) ∨ *γ* with (*α* ∨ *γ*) ∧ (*β* ∨ *γ*).

At the end every conjunct is a clause. A clause with a pair *A* and ¬*A* can be left out: it is true in every model, so it says nothing.

In code a literal is a string, `"W13"` or `"~W11"`, and a clause is a `frozenset` of literals, because the order of literals in a disjunction does not matter. The function `to_cnf(formula)` from the module `introai.logic.cnf` does the whole conversion and returns a set of clauses.

## The resolution rule

From two clauses, one containing a literal *X* and the other ¬*X*, follows the clause made of all the other literals of both:

> (*A*<sub>1</sub> ∨ … ∨ *A*<sub>k</sub> ∨ *X*) and (¬*X* ∨ *B*<sub>1</sub> ∨ … ∨ *B*<sub>m</sub>) give (*A*<sub>1</sub> ∨ … ∨ *A*<sub>k</sub> ∨ *B*<sub>1</sub> ∨ … ∨ *B*<sub>m</sub>)

The new clause is the **resolvent**. The rule is **sound**: the resolvent follows from both clauses. Take any model in which both clauses are true. If *X* is true in it, ¬*X* is false, so some *B* must be true. If *X* is false, some *A* must be true. Either way the resolvent is true.

A few special cases:

- *P* and ¬*P* ∨ *Q* (that is, *P* ⇒ *Q*) give *Q*. This is modus ponens from lesson 5.2: forward chaining is resolution on Horn clauses;
- *X* and ¬*X* give the **empty clause** □. It has no literal, so it is true in no model. When □ appears, there is a contradiction;
- (*A* ∨ *B*) and (¬*A* ∨ ¬*B*) have two pairs of opposite literals. Resolution always removes **one** pair, so it gives *B* ∨ ¬*B* or *A* ∨ ¬*A*, two tautologies. Removing both pairs at once would give □, yet both clauses are true when *A* is true and *B* false.

## Proof by contradiction

Resolution does not derive every conclusion directly. From *A* alone, for example, it cannot obtain *A* ∨ *B*, although that follows. So we prove indirectly:

> KB ⊨ *α* if and only if KB ∧ ¬*α* has no model.

We write KB ∧ ¬*α* in CNF and resolve pairs of clauses until □ appears. Then KB ∧ ¬*α* is contradictory, so *α* follows from KB. If new clauses stop appearing and there is no □, *α* does not follow from KB.

Each resolvent is made of literals that already occurred, and *n* symbols give finitely many different clauses. So the new clauses run out at some point and the search always stops.

### Pseudocode

```text
function PL-RESOLUTION(KB, α) returns true or false
    clauses ← the clauses of KB ∧ ¬α in CNF
    loop do
        new ← { }
        for each pair of different clauses Ci, Cj in clauses do
            resolvents ← PL-RESOLVE(Ci, Cj)
            if □ ∈ resolvents then return true             ▷ a contradiction: α follows
            new ← new ∪ resolvents
        if new ⊆ clauses then return false                 ▷ nothing new: α does not follow
        clauses ← clauses ∪ new

function PL-RESOLVE(Ci, Cj) returns a set of clauses
    resolvents ← { }
    for each literal L in Ci whose negation ¬L is in Cj do
        R ← (Ci − {L}) ∪ (Cj − {¬L})
        if R has no pair A, ¬A then add R to resolvents    ▷ tautologies never help
    return resolvents
```

Note the stopping rule. When *α* does not follow, the last round still produces resolvents, only they are all in the set already. So we ask whether anything **new** appeared, not whether any resolvent was produced.

### Soundness and completeness

- **Soundness.** Each resolvent follows from the clauses it came from, so if resolution reaches □, KB ∧ ¬*α* really is contradictory.
- **Refutation completeness.** If a set of clauses is contradictory, resolution reaches □. This is the ground resolution theorem (AIMA). The idea of the proof: when □ does not appear, a model can be built from the saturated set of clauses by assigning the symbols one by one. So the set of clauses has a model and is not contradictory.

Together: PL-RESOLUTION answers "yes" exactly when *α* follows from KB.

### Cost

Resolution quickly finds a short proof when the conclusion follows. When it does not follow, it must produce **all** the clauses it can before it says "no". The robot in the 4 × 4 hall, after three visited cells, asks whether (1, 4) is safe. The answer is "unknown", and resolution produces 145 clauses. After four cells there are 302 of them, after five 1197, after six 2535, and later more than 3000. Meanwhile the proof that the next cell is safe costs between 10 and 125 clauses and always ends in two rounds.

## DPLL: smarter model checking

The question "does KB ∧ ¬*α* have a model?" can also be approached from the side of models, as in lesson 5.1, only more cleverly. The **DPLL** algorithm (Davis, Putnam, Logemann, Loveland) assigns the symbols one by one, like backtracking in lesson 3.5, and uses the CNF:

- **early termination:** a clause is true when one of its literals is true, and the whole formula is false when one clause is false. There is no need to wait for a full assignment;
- **unit clauses:** when one unassigned literal remains in a clause and the others are false, that literal must be true. The assignment is forced, with no guessing. This is the counterpart of forward checking in lesson 3.5;
- **splitting:** when nothing is forced, pick a symbol, try true, and if that fails, false.

AIMA adds **pure symbols** (those that occur with one sign only), which can also be assigned without guessing. The version in the course's package does not do that.

DPLL answers all the robot's questions in the 4 × 4 hall in 5 ms. In the 5 × 5 hall, where lesson 5.1 ran out of time, the robot visits 12 of 21 dry cells and locates water on (2, 5) and (3, 3) in 8 ms, with questions of up to 29 symbols. Still, it gets stuck: DPLL answers faster, but it knows no more than model checking.

## WalkSAT: local search

**WalkSAT** searches for a model like min-conflicts in lesson 4.1:

1. Start from a random assignment.
2. While some clause is false, pick one of them at random and flip one of its symbols: with probability *p* a random one, otherwise the one whose flip leaves the fewest false clauses.
3. After a fixed number of flips, give up.

WalkSAT often finds a model very quickly. When it does not find one, though, we cannot tell whether there is no model or it searched too briefly. So it cannot prove a contradiction, and proving that *α* follows from KB requires exactly that.

## SAT as a tool

The question "does a formula in CNF have a model?" is the **SAT** problem. Many tasks can be written as SAT, and programs that extend DPLL, called SAT solvers, solve formulas with very many variables.

The difficulty depends on the ratio of the number of clauses *m* to the number of symbols *n*. In random formulas with three literals per clause (3-SAT), at a small *m*/*n* there are plenty of models and one is easy to find. At a large *m*/*n* a contradiction shows up quickly. The hardest is in between, around *m*/*n* ≈ 4.26, where about half of the formulas are satisfiable (Mitchell, Selman and Levesque 1992; Crawford and Auton 1996). You will check this yourself in experiment 4.

## Trace it by hand

### Worked example: conjunctive normal form

The moisture rule of the corner cell (1, 1):

<!-- generated:cnf-steps example=cnf_worked lang=en -->
The formula: D11 ⇔ (W12 ∨ W21).

| Step | The formula after the step |
|---|---|
| 1. remove ⇔ | (D11 ⇒ (W12 ∨ W21)) ∧ ((W12 ∨ W21) ⇒ D11) |
| 2. remove ⇒ | (¬D11 ∨ W12 ∨ W21) ∧ (¬(W12 ∨ W21) ∨ D11) |
| 3. move ¬ inwards | (¬D11 ∨ W12 ∨ W21) ∧ ((¬W12 ∧ ¬W21) ∨ D11) |
| 4. distribute ∨ over ∧ | (¬D11 ∨ W12 ∨ W21) ∧ (¬W12 ∨ D11) ∧ (¬W21 ∨ D11) |

The clauses (the order of literals in a clause does not matter):

1. ¬D11 ∨ W12 ∨ W21
2. D11 ∨ ¬W12
3. D11 ∨ ¬W21
<!-- /generated -->

### Worked example: proof by contradiction

The robot stands on the dry cell (1, 1). Is there no water on (2, 1)?

<!-- generated:resolution-trace example=resolution_worked lang=en -->
The knowledge base KB: ¬D11; D11 ⇔ (W12 ∨ W21). The query: ¬W21.

The clauses of KB ∧ ¬(¬W21) in CNF:

1. ¬D11
2. ¬D11 ∨ W12 ∨ W21
3. D11 ∨ ¬W12
4. D11 ∨ ¬W21
5. W21 (from the negated query)

| Clause | Resolvent of | Resolvent |
|---|---|---|
| 6 | 4 and 5 | D11 |
| 7 | 1 and 6 | □ |

The empty clause □ is a contradiction, so KB ⊨ ¬W21.
<!-- /generated -->

Clause 6 is the resolvent of clauses 4 and 5: the pair ¬W21 and W21 disappears and D11 remains. Clauses 1 and 6 are D11 and ¬D11, so they give □. There are more such pairs: for example, clauses 1 and 4 give ¬W21, and that one with clause 5 also gives □. Any order that ends in the empty clause is a proof.

### Your turn

**Exercise 1.** Convert to conjunctive normal form:

<!-- generated:cnf-steps example=cnf_exercise lang=en show=inputs -->
The formula: (P ⇒ Q) ⇔ R.
<!-- /generated -->

Write in `task.py` the list `CNF`, in which each clause is a set of literals; for example, `{"P", "~Q"}` means *P* ∨ ¬*Q*. The tests accept any equivalent CNF.

**Exercise 2.** In lesson 5.1 you found by model checking that in the 3 × 4 hall water stands on (1, 3). Prove it by resolution. Part of the robot's base and the negated query in CNF:

<!-- generated:resolution-trace example=resolution_exercise lang=en show=inputs -->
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
<!-- /generated -->

Write in `task.py` the list `PROOF` with steps `(i, j, resolvent)`: the resolvent of clauses *i* and *j*, written as a set of literals. The first resolvent gets the number 14, the next one 15, and so on, so later steps can use them. The last resolvent is the empty clause `set()`. Four steps are enough, but the tests accept any correct proof.

## Properties

| | Resolution | DPLL | WalkSAT |
|---|---|---|---|
| Answers the question | is KB ∧ ¬*α* contradictory | does the formula have a model | where is a model |
| Sound | yes | yes | yes (a model found is a model) |
| Complete | yes (for refutation) | yes | no: it cannot show that there is no model |
| Worst-case time | exponential | exponential | bounded by the number of flips |
| Memory | all the clauses produced | one partial assignment | one assignment |

### Limitations

- **When the conclusion does not follow, resolution must generate all the clauses.** There can be exponentially many.
- **The conjunctive normal form can be much longer than the sentence.** Distributing a disjunction over a conjunction can multiply the number of clauses.
- **WalkSAT cannot show that there is no model.** A failed search proves nothing.
- **It is propositional logic only.** Every fact about every object is a separate symbol. First-order logic, in lesson 5.5, speaks of objects and relations.

## Common mistakes

1. **Two pairs at once.** When the clauses have two pairs of opposite literals, both disappear in one resolvent. (*A* ∨ *B*) and (¬*A* ∨ ¬*B*) then give □, although both clauses can be true.
2. **Half of the pair stays.** *L* is removed from one clause, but ¬*L* is not removed from the other. The resolvent then contains ¬*L* and is weaker than it should be. The proof does not reach □.
3. **Forgetting to negate the query.** *α* goes into the clauses of KB instead of ¬*α*. Resolution then checks whether KB ∧ *α* is contradictory, which is a different thing altogether.
4. **One round.** Resolvents are not resolved further with other clauses. That works only for one-step proofs.
5. **Waiting for an empty round.** The loop ends only when a round produces no resolvent at all. When the conclusion does not follow, after a while every round produces only old resolvents and the loop never ends.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants `CNF` and `PROOF` in `task.py` from both exercises of the section "Your turn".

### Part B: implementation

Implement two functions in `task.py`, following the pseudocode:

- `resolve(c1, c2)`: the set of all resolvents of two clauses;
- `pl_resolution(kb, query)`: whether the query follows from the base, by proof by contradiction.

A literal is a string `"W12"` or `"~W12"`, and the function `negate(literal)` turns one into the other. A clause is a `frozenset` of literals, and `frozenset()` is the empty clause. Collect clauses in a set (`set`), so each must be a `frozenset`: a plain `set` cannot be an element of a set. `kb` and `query` are formulas from lesson 5.1. The clauses of KB ∧ ¬*α* come from `to_cnf(And(kb, Not(query)))`.

The tests check:

- `resolve` on examples, including two pairs of opposite literals, and on random clauses, whether each resolvent follows from both clauses;
- `pl_resolution` on examples (proofs of several steps, an inconsistent base, a query about a symbol outside the base, a query true in every model) and on random bases, comparing the result with DPLL;
- whether `pl_resolution` stops when the query does not follow;
- whether the robot of lesson 5.1 with your resolution visits the same cells of a small hall as the course's robot.

`task.py` does not import `introai.logic.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/05_knowledge_and_logic/04_resolution
```

Start with `resolve`: the tests of `pl_resolution` first check that `resolve` works.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why resolution proves indirectly and why it always stops.
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **Leaving out tautologies.** The pseudocode leaves out resolvents with a pair *A* and ¬*A*, but the tests also accept a version that keeps them. It works correctly, only more slowly.
- **The order of pairs and the form of the CNF.** Any order of resolving pairs is fine. In Part A what counts is the meaning of the clauses, not how they are written.
- **Speed.** Slow code passes if it fits within the step limit. If a test reports that it runs too long while the stopping rule is right, take each pair of clauses only once (`itertools.combinations`) and leave out tautologies.
- **Understanding.** Passing tests do not prove that you can explain why resolution is complete.
- **Working around the import ban.** The test detects a plain import of `introai.logic.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How many clauses does resolution produce for a short proof, and how many when the conclusion does not follow?
2. How expensive are the robot's questions in the 4 × 4 hall when resolution answers them?
3. Model checking, resolution and DPLL on the same questions; DPLL in the 5 × 5 hall.
4. Random 3-SAT formulas: where does DPLL have the hardest time, and what can WalkSAT do?
5. Your turn: a knowledge base and a query of your own.

## Review questions

1. Why does resolution prove *α* indirectly, by looking for a contradiction in KB ∧ ¬*α*, instead of deriving *α* from KB?
2. Why is a proof that a cell is safe cheap, while the answer "unknown" gets more and more expensive?
3. Forward chaining from lesson 5.2 is a special case of resolution. What is it, and why does it run in linear time while general resolution does not?
4. The robot wants to know whether a cell is safe. Which algorithm can it use for that: DPLL or WalkSAT? Why?
5. Why are random 3-SAT formulas hardest for DPLL around 4.26 clauses per symbol, and easy at much smaller and much larger ratios?

## If you get stuck

<details>
<summary>Hint 1: resolve</summary>

Go over the literals of `c1`. For a literal `lit`, check whether `negate(lit) in c2`. If so, the resolvent is `(c1 - {lit}) | (c2 - {negate(lit)})`. Turn each resolvent into a `frozenset` and add it to the set of results.

</details>

<details>
<summary>Hint 2: pairs of clauses</summary>

`itertools.combinations(list(clauses), 2)` gives each pair of different clauses exactly once. Do not change the set `clauses` while going over the pairs: collect the new clauses in a separate set `new` and add them after the round.

</details>

<details>
<summary>Hint 3: when to stop</summary>

After a round, compare `new` with `clauses`. When `new <= clauses` (every new clause was already there), further rounds give nothing and the answer is `False`.

</details>

## Key takeaways

- Every sentence of propositional logic has a conjunctive normal form: a conjunction of clauses, that is, of disjunctions of literals.
- From clauses with a pair *X* and ¬*X*, resolution makes the clause of the remaining literals. It is sound and, used for proof by contradiction, also complete.
- KB ⊨ *α* if and only if □ can be derived from the clauses of KB ∧ ¬*α*.
- When the conclusion does not follow, resolution must produce all the clauses, and there can be exponentially many of them.
- DPLL is backtracking with early termination and unit clauses. WalkSAT is local search that finds models but cannot show that there are none.

## What next

- After your own attempt, compare with the solution and answers in [solutions/05_knowledge_and_logic/04_resolution/](../../../solutions/05_knowledge_and_logic/04_resolution/).
- Lesson 5.5 moves to first-order logic: one rule instead of a rule for every cell of the hall.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 7.5 (resolution, conjunctive normal form) and 7.6 (DPLL, WalkSAT, random SAT problems).
- J. A. Robinson, "A Machine-Oriented Logic Based on the Resolution Principle", *Journal of the ACM* 12(1), 1965, pp. 23–41.
- M. Davis, H. Putnam, "A Computing Procedure for Quantification Theory", *Journal of the ACM* 7(3), 1960, pp. 201–215.
- M. Davis, G. Logemann, D. Loveland, "A Machine Program for Theorem-Proving", *Communications of the ACM* 5(7), 1962, pp. 394–397.
- B. Selman, H. Kautz, B. Cohen, "Noise Strategies for Improving Local Search", *Proceedings of AAAI-94*, 1994.
- D. Mitchell, B. Selman, H. Levesque, "Hard and Easy Distributions of SAT Problems", *Proceedings of AAAI-92*, 1992.
- J. M. Crawford, L. D. Auton, "Experimental Results on the Crossover Point in Random 3-SAT", *Artificial Intelligence* 81, 1996, pp. 31–57.
