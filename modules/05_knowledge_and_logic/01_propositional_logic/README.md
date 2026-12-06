**English** | [Polski](README.pl.md)

# Lesson 5.1 — Knowledge representation and propositional logic

**Core** · Prerequisites: 1.3 Agent types and problem formulation (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write an agent's knowledge as sentences of propositional logic, and read such sentences;
- compute a truth table and tell a satisfiable sentence, a tautology and a contradiction apart;
- check whether a sentence follows from a knowledge base, and explain how entailment differs from being true in one model;
- implement inference by model checking and measure how fast its cost grows;
- explain why "I don't know" is a correct answer for an agent.

## The problem

After a leak, water stands on some cells of a warehouse hall. A robot that drives onto a wet cell short-circuits. It cannot see water from a distance, but it has a moisture sensor: on a cell next to which water stands (up, down, left or right), the sensor shows *damp*. Water on the cell the robot stands on does not count, because the robot never drives onto a wet cell.

The robot starts in the top-left corner of the hall. Before it moves, it wants to be **certain** that the next cell is dry. "Probably dry" is not enough. It must **follow** from what the robot already knows.

In lesson 1.3 an agent with a model remembered what it had seen. Here the robot remembers it in a form from which conclusions can be drawn: as sentences of logic.

## Intuition

The robot stands on cell (1, 1) and the sensor shows *dry*. The robot reasons: "If water stood on a neighbouring cell, the sensor would show damp. It does not, so both neighbouring cells are dry and I can drive onto them."

Later, on cell (1, 3), the sensor shows *damp*. Water stands on (1, 2), (1, 4) or (2, 3). The robot has been on (1, 2), so the water is not there. Two cells remain and the robot does not know which. To decide, it has to gather more information from other cells.

Such reasoning can be written down so precisely that a program can carry it out. That is what logic is for.

## A knowledge-based agent

A **knowledge-based agent** has a **knowledge base** (KB): a set of sentences in a formal language. It uses it through two operations:

- TELL: add a new sentence to the base, e.g. what the sensor showed;
- ASK: ask whether some sentence follows from the base, e.g. "there is no water on cell (2, 1)".

In each step the robot TELLs the base what it saw, ASKs it which cell is safe, and makes a move. The knowledge is separate from the inference mechanism: the same mechanism works for another hall, and even for a completely different problem.

## Propositional logic

### Syntax

The simplest sentences are **symbols**, e.g. *W*<sub>23</sub> ("water stands on cell (2, 3)") or *D*<sub>12</sub> ("cell (1, 2) is damp"). Each symbol is either true or false. Longer sentences are built from sentences with **connectives**:

| Connective | Written | In code | Read |
|---|---|---|---|
| negation | ¬*P* | `~P` | not *P* |
| conjunction | *P* ∧ *Q* | `P & Q` | *P* and *Q* |
| disjunction | *P* ∨ *Q* | `P \| Q` | *P* or *Q* (or both) |
| implication | *P* ⇒ *Q* | `P => Q` | if *P* then *Q* |
| biconditional | *P* ⇔ *Q* | `P <=> Q` | *P* if and only if *Q* |

The order of operations works as in arithmetic: first ¬, then ∧, ∨, ⇒ and finally ⇔. So ¬*P* ∧ *Q* ⇒ *R* reads ((¬*P*) ∧ *Q*) ⇒ *R*. Parentheses can always be added for readability.

### Semantics

A **model** assigns a truth value to every symbol, e.g. {*P* = 1, *Q* = 0} (1 is true, 0 is false). The value of a longer sentence in a model follows from the truth tables of the connectives:

| *P* | *Q* | ¬*P* | *P* ∧ *Q* | *P* ∨ *Q* | *P* ⇒ *Q* | *P* ⇔ *Q* |
|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 0 | 1 | 1 |
| 0 | 1 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1 | 1 | 0 | 1 | 1 | 1 | 1 |

The implication causes the most trouble. *P* ⇒ *Q* is false only when *P* is true and *Q* is false. When *P* is false, the implication is true whatever *Q* is. The promise "if it rains, I will take an umbrella" is not broken on a dry day.

A sentence with *n* symbols has 2<sup>*n*</sup> models, so as many rows in its truth table. A sentence is:

- **satisfiable** if it is true in at least one model;
- a **tautology** (valid) if it is true in every model, e.g. *P* ∨ ¬*P*;
- a **contradiction** if it is true in no model, e.g. *P* ∧ ¬*P*.

Two sentences are **equivalent** (≡) if they have the same value in every model. For example *P* ⇒ *Q* ≡ ¬*P* ∨ *Q*, and De Morgan's laws say that ¬(*P* ∧ *Q*) ≡ ¬*P* ∨ ¬*Q* and ¬(*P* ∨ *Q*) ≡ ¬*P* ∧ ¬*Q*.

### Entailment

A knowledge base is the conjunction of all its sentences: KB is true in a model when all its sentences are true there. The models in which KB is true are the **models of KB**. They are all the possible worlds consistent with what the agent knows.

A sentence α **follows** from KB, or KB **entails** α (KB ⊨ α), if α is true in every model of KB. In other words, there is no world consistent with the agent's knowledge in which α is false. Two remarks:

- Entailment is more than truth in some model. That α is true in one model of KB only means that α is possible.
- An inconsistent base (one with no models) entails every sentence, because the condition "in every model of KB" then holds automatically.

**Inference** is an algorithm that, given KB and α, answers whether α follows from KB. An algorithm is **sound** if it answers "yes" only when α really follows from KB. It is **complete** if it answers "yes" whenever α follows.

### Model checking

The simplest inference comes straight from the definition: go through all models and check that the query is true in every model of KB. This is the algorithm TT-ENTAILS from Russell and Norvig's textbook. It is sound and complete. One model of KB in which the query is false is enough to answer "no", so the search ends at the first such model.

It has one drawback, though: there are 2<sup>*n*</sup> models. In our implementation 20 symbols are a million models and almost a second; every 5 more symbols multiply the time by 32.

### The hall in logic

Every cell (*r*, *c*) has two symbols: *W*<sub>*rc*</sub> ("water stands on the cell") and *D*<sub>*rc*</sub> ("the sensor on this cell shows damp"). After visiting a cell the robot adds three sentences to its base. For cell (1, 2) in a hall with three columns and at least two rows they are:

- ¬*W*<sub>12</sub>: there is no water on the cell the robot stands on;
- *D*<sub>12</sub> ⇔ (*W*<sub>11</sub> ∨ *W*<sub>13</sub> ∨ *W*<sub>22</sub>): the moisture rule, with the neighbours that lie in the hall;
- *D*<sub>12</sub> or ¬*D*<sub>12</sub>, depending on what the sensor showed.

The moisture rule must work both ways (⇔). If the robot wrote only *D*<sub>12</sub> ⇒ (*W*<sub>11</sub> ∨ …), a dry floor would tell it nothing about the neighbours.

A cell is **safe** if ¬*W* for that cell follows from the base. The robot asks about the cells of the **frontier**, the unvisited cells next to visited ones, row by row. It drives onto the first one whose safety follows from the base. It stops when no frontier cell can be proved safe.

The idea comes from the wumpus world of Russell and Norvig's textbook, where an agent in a cave feels a breeze next to pits. Our hall keeps only what the logic needs: hidden hazards and a local sensor.

### Pseudocode

```text
function TT-ENTAILS(KB, α) returns true or false
    symbols ← the symbols of KB and of α
    for each assignment of true/false to symbols do          ▷ 2^n models
        if KB is true in the model and α is false in it then
            return false                                     ▷ a counter-model: stop
    return true

function EVALUATE(formula, model) returns true or false
    if formula is a symbol then return model[symbol]
    if formula is ¬A then return not EVALUATE(A)
    if formula is A ∧ B ∧ … then return true if every part is true
    if formula is A ∨ B ∨ … then return true if some part is true
    if formula is A ⇒ B then return (not EVALUATE(A)) or EVALUATE(B)
    if formula is A ⇔ B then return EVALUATE(A) = EVALUATE(B)

function DESCRIBE-CELL(hall, cell, damp) returns a list of sentences
    return [ ¬W(cell),
             D(cell) ⇔ (W(n1) ∨ W(n2) ∨ …) for the neighbours n of cell inside the hall,
             D(cell) if damp else ¬D(cell) ]
```

### Limitations

- **Exponential cost.** Every new cell adds symbols. The robot in a 4 × 4 hall reaches 22 symbols and a question that takes over 2 s; in a 5 × 5 hall a single question would need several minutes. Lesson 5.2 shows inference that runs in linear time, though only for simpler sentences.
- **"I don't know" is a correct answer.** If neither ¬*W* nor *W* follows from the base, the robot does not know. In the 4 × 4 hall it stops although safe cells remain: its knowledge cannot prove them safe. [Module 6](../../06_uncertainty/README.md) shows how to compute a probability in such a situation.
- **Only true and false.** Propositional logic cannot say "probably" or "the sensor is sometimes wrong".

## Trace it by hand

### Worked example: a truth table

<!-- generated:truth-table example=truth_table_worked lang=en -->
The knowledge base KB consists of the sentences: P ⇒ Q; Q ∨ R; ¬R. Queries: Q; P; Q ∧ ¬R.

| P | Q | R | P ⇒ Q | Q ∨ R | ¬R | KB |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| **0** | **1** | **0** | **1** | **1** | **1** | **1** |
| 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| **1** | **1** | **0** | **1** | **1** | **1** | **1** |
| 1 | 1 | 1 | 1 | 1 | 0 | 0 |

Models of KB (rows in bold, symbols in the order P Q R): 010, 110.

| Model of KB | Q | P | Q ∧ ¬R |
|---|---|---|---|
| 010 | 1 | 0 | 1 |
| 110 | 1 | 1 | 1 |
| Entailed by KB? | yes | no | yes |
<!-- /generated -->

Q follows from KB, because ¬*R* and *Q* ∨ *R* together force *Q*. P does not follow: there is a model of KB (010) in which *P* is false. The sentence *Q* ∧ ¬*R* is true in both models, so it follows.

### Worked example: what the robot knows

<!-- generated:hall-models example=hall_worked lang=en -->
A 3 × 3 hall. The robot visited (1, 1), (1, 2), (1, 3) and (2, 2), in this order.

| | 1 | 2 | 3 |
|---|---|---|---|
| 1 | dry | dry | damp |
| 2 | ? | damp | ? |
| 3 | | ? | |

The frontier cells (2, 1), (2, 3) and (3, 2) may each have water or not: 8 assignments.

| W21 | W23 | W32 | Agrees with the percepts? |
|---|---|---|---|
| 0 | 0 | 0 | no |
| 0 | 0 | 1 | no |
| **0** | **1** | **0** | **yes** |
| **0** | **1** | **1** | **yes** |
| 1 | 0 | 0 | no |
| 1 | 0 | 1 | no |
| 1 | 1 | 0 | no |
| 1 | 1 | 1 | no |

- safe (no water in any agreeing assignment): (2, 1)
- surely water: (2, 3)
- unknown: (3, 2)
<!-- /generated -->

We chose this route by hand to show all three cases. The robot of this lesson would go to (2, 1) after (1, 3), the first safe cell in row order, but here too each move was safe when it was made.

The frontier cells are enough for the table. The other symbols of the base have forced values: the visited cells have no water, because the robot stood on them, and the robot measured how damp they are. Cells further from the frontier do not appear in the base. The function `tt_entails` goes through all symbols, but only the assignments with these forced values are models of the base. Cell (1, 3) is damp and the robot has stood on its neighbour (1, 2), so water must stand on (2, 3). Cell (2, 2) is damp, but the water on (2, 3) already explains that, so nothing is known about (3, 2). Cell (2, 1) is next to the dry (1, 1), so it is safe.

### Your turn

**Exercise 1.** A truth table:

<!-- generated:truth-table example=truth_table_exercise lang=en show=inputs -->
The knowledge base KB consists of the sentences: P ∨ Q; P ⇒ R; ¬(Q ∧ R). Queries: Q ⇔ ¬P; R; ¬(P ∧ Q).
<!-- /generated -->

Write in `task.py`:

- `KB_TRUE`: whether KB is true in each of the 8 rows (in the order *P* *Q* *R* = 000, 001, …, 111);
- `ENTAILS`: whether KB entails each of the three queries.

**Exercise 2.** The robot in a 3 × 4 hall:

<!-- generated:hall-models example=hall_exercise lang=en show=inputs -->
A 3 × 4 hall. The robot visited (1, 1), (1, 2), (2, 1), (2, 2) and (2, 3), in this order.

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | dry | damp | ? | |
| 2 | dry | dry | damp | ? |
| 3 | ? | ? | ? | |
<!-- /generated -->

Write in `task.py`:

- `MODELS`: how many assignments of water to the frontier cells agree with all the sensor readings;
- `SAFE`: the frontier cells that surely have no water;
- `WATER`: the frontier cells that surely have water.

## Properties

| | Model checking |
|---|---|
| Sound | yes |
| Complete | yes |
| Time | O(2<sup>*n*</sup>) evaluations of the base for *n* symbols |
| Memory | one model at a time |
| Answer "no" | when it finds a model of KB in which the query is false |

## Common mistakes

1. **An implication read backwards.** *P* ⇒ *Q* computed as *Q* ⇒ *P*. Then *P* would "follow" from *P* ⇒ *Q* and *Q*.
2. **An equivalence that works one way.** *P* ⇔ *Q* computed as *P* ⇒ *Q*. The sentence is then also true when *P* = 0 and *Q* = 1.
3. **Some model instead of every model.** `tt_entails` returns true when the query is true in some model of KB. That checks whether the query is possible, not whether it follows.
4. **Forgetting the query's symbols.** Models are enumerated only for the symbols of KB, so a model lacks a symbol that appears only in the query.
5. **A moisture rule that works one way.** *D* ⇒ (*W* ∨ …) instead of *D* ⇔ (*W* ∨ …). A dry floor then tells nothing about the neighbours and the robot does not move.
6. **Diagonal neighbours.** The moisture rule includes the cells on the diagonals, although the sensor feels water only up, down, left and right.
7. **Forgetting the robot's own cell.** The robot does not tell the base that there is no water on the cell it stands on. The base then allows models in which the robot stands in water.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants of both exercises of "Your turn" in `task.py`. Write cells as (row, column) pairs, numbered from 1 at the top left.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `evaluate(formula, model)`: the value of the formula in the model, recursively over the formula's tree;
- `describe_cell(hall, cell, is_damp)`: the list of three sentences the robot adds to its base after visiting the cell;
- `tt_entails(kb, query)`: whether the query follows from the base, by checking all models. The search ends at the first model of KB in which the query is false.

Formulas are trees from the module `introai.logic.formula`: `Symbol(name)`, `Not(operand)`, `And(*operands)`, `Or(*operands)`, `Implies(antecedent, consequent)` and `Iff(left, right)`. A model is a dict {symbol name: True or False}. Useful helpers:

- `symbols(formula)`, the set of symbol names;
- `water(cell)` and `damp(cell)`, the symbols of a cell;
- `hall.neighbours(cell)`, the cell's neighbours that lie in the hall.

You may write the sentences of `describe_cell` in any equivalent form, e.g. a disjunction in another order, or the biconditional as two implications: the tests compare their meaning, not their spelling.

The tests check:

- `evaluate` for every connective and for random formulas;
- `describe_cell` for cells in a corner, on an edge and in the middle of a hall;
- `tt_entails` on examples and on random bases, comparing the answer with a second method (DPLL), and that the search ends at the first counter-model;
- whether the robot with your functions visits the same cells of a small hall as the course's robot.

`task.py` does not import `introai.logic.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/05_knowledge_and_logic/01_propositional_logic
```

Start with `evaluate`, then `tt_entails`, and `describe_cell` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain the difference between "the sentence is true in some model of KB" and "the sentence follows from KB".
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **The form of the sentences in `describe_cell`.** Their meaning counts; any correct spelling passes.
- **The order in which models are visited.** Any order is fine if the search ends at the first counter-model.
- **The speed of your code**, apart from stopping at a counter-model: slow code passes if it fits within the step limit.
- **Understanding.** Passing tests do not prove that you can explain why the robot got stuck.
- **Ways around the import ban.** The test detects a plain import of `introai.logic.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. How does the time of model checking grow with the number of symbols?
2. How far does the robot get in the 4 × 4 hall, and how long do its questions take?
3. Where does the robot stop in the 5 × 5 hall if a question may have at most 20 symbols?
4. Your turn: your own hall map.

## Review questions

1. Why does an inconsistent knowledge base entail every sentence? What would that mean for the robot if its sensor were wrong once?
2. The robot in the 4 × 4 hall stops although safe cells remain. Is that a bug in the algorithm? What does it lack?
3. Why must the moisture rule be a biconditional? What exactly does the robot lose when it writes only an implication?
4. Model checking goes through 2<sup>*n*</sup> models. How long would a single question with 40 symbols take, if 20 symbols take a second?
5. How does the robot's knowledge base differ from the world model of the agent in lesson 1.3? What do we gain by writing knowledge as sentences?

## If you get stuck

<details>
<summary>Hint 1: evaluate</summary>

Check the formula's type with `isinstance(formula, Symbol)` and so on. For a `Symbol` return `model[formula.name]`. For the others call `evaluate` on the parts and combine the results: `all(...)` for a conjunction, `any(...)` for a disjunction.

</details>

<details>
<summary>Hint 2: enumerating models</summary>

`itertools.product([False, True], repeat=n)` gives all sequences of *n* values. With a list of symbol names `names`, a model is `dict(zip(names, values))`. Take the names from `symbols(kb) | symbols(query)`.

</details>

<details>
<summary>Hint 3: the moisture rule</summary>

Collect `[water(n) for n in hall.neighbours(cell)]`. If there are several neighbours, join them with `Or(*list)`; if one, use it without `Or`. The rule is `Iff(damp(cell), disjunction)`.

</details>

## Key takeaways

- A knowledge base is a set of sentences; the agent TELLs it observations and ASKs it for conclusions.
- A model assigns values to symbols; a truth table lists all models.
- KB ⊨ α when α is true in every model of KB. Truth in one model only means that α is possible.
- Model checking is sound and complete, but costs 2<sup>*n*</sup>.
- An agent based on logic can answer "I don't know", and that is an honest answer.

## What next

- After your own attempt, compare with the solution and answers in [solutions/05_knowledge_and_logic/01_propositional_logic/](../../../solutions/05_knowledge_and_logic/01_propositional_logic/).
- Lesson 5.2 shows rules and forward chaining: fast, but only for simpler sentences.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 7.1–7.4 (knowledge-based agents, propositional logic, model checking, the wumpus world).
