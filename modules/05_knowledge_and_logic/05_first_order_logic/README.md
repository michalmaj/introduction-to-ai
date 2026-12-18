**English** | [Polski](README.pl.md)

# Lesson 5.5 — Introduction to first-order logic

**Optional** · Prerequisites: 5.3 Backward chaining and an expert system (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write knowledge about the warehouse in sentences of first-order logic, with objects, relations and quantifiers;
- avoid the two most common mistakes with quantifiers;
- find the most general unifier of two expressions by hand;
- implement unification with the occurs check;
- explain why one first-order rule replaces tens of thousands of propositional rules, and when forward chaining may not stop.

## The problem

In propositional logic every fact is a separate symbol. The robot of lesson 5.1 had the symbol W23 for water on cell (2, 3) and a separate moisture rule for each cell. In a 20 × 12 hall that is 240 rules and 480 symbols, and yet each of these rules says the same thing: a cell is damp if and only if water stands on a neighbouring cell.

The same goes for the warehouse. The rule "a chilled product in a zone without cooling is in the wrong place" needs, in propositional logic, a separate rule for each pair of product and zone. When a new product arrives, new rules have to be written.

What is missing are the words "every" and "some", and a way to talk about objects and the relations between them. That is what **first-order logic** gives.

## Intuition

Instead of a symbol for each cell, we write a relation with arguments: *Dry*(*c*) means "cell *c* is dry", and *Adjacent*(*c*, *n*) "cells *c* and *n* are neighbours". The safety rule of lesson 5.2 for the whole hall is one sentence:

> ∀*c* ∀*n* (*Dry*(*c*) ∧ *Adjacent*(*c*, *n*) ⇒ *Safe*(*n*))

To use it, a program must match the rule to the facts. The facts *Dry*(C1_1) and *Adjacent*(C1_1, C1_2) match the premises when *c* = C1_1 and *n* = C1_2. Then the conclusion is *Safe*(C1_2). Finding such values of variables is **unification**, the heart of this lesson.

## First-order logic

### Syntax

- **Constants** name objects: Milk, ColdRoom, Robot1. We write them with an upper-case letter.
- **Variables** stand for any object: *x*, *p*, *z*. We write them with a lower-case letter.
- **Function symbols** point to an object through others: *Zone*(Robot1) is the zone the robot is in, *Mother*(John) is John's mother.
- **Terms** are constants, variables and function symbols with terms as arguments, e.g. *Zone*(*x*).
- **Predicates** state relations between objects: *Stored*(Milk, ColdRoom) is true or false. A predicate with arguments is an **atom**.
- Sentences are built from atoms with the same connectives as in propositional logic (¬, ∧, ∨, ⇒, ⇔) and two **quantifiers**:
  - ∀*x* *α* (the universal quantifier): *α* is true for every object *x*;
  - ∃*x* *α* (the existential quantifier): *α* is true for at least one object *x*.

### Semantics

A model of first-order logic is a set of objects (the **domain**) and an **interpretation**: which constant denotes which object, which tuples of objects satisfy which predicate, and what each function returns. The sentence ∀*x* *α* is true in a model when *α* is true for every object of the domain put in place of *x*. For ∃*x* *α* one object is enough.

### Two common mistakes with quantifiers

- **∀ goes with ⇒.** "Every robot has a battery" is ∀*r* (*Robot*(*r*) ⇒ *HasBattery*(*r*)). The sentence ∀*r* (*Robot*(*r*) ∧ *HasBattery*(*r*)) says much more: that **every object** is a robot and has a battery, the milk and the shelf included.
- **∃ goes with ∧.** "Some shelf is empty" is ∃*s* (*Shelf*(*s*) ∧ *Empty*(*s*)). The sentence ∃*s* (*Shelf*(*s*) ⇒ *Empty*(*s*)) is true as soon as anything exists that is not a shelf, because an implication with a false premise is true.

The **order of quantifiers** matters too. ∀*r* ∃*s* *Assigned*(*r*, *s*) means "every robot is assigned some station", and ∃*s* ∀*r* *Assigned*(*r*, *s*) "there is a station to which all robots are assigned". Negation swaps the quantifiers: ¬∀*x* *α* is ∃*x* ¬*α*, and ¬∃*x* *α* is ∀*x* ¬*α*.

## The warehouse knowledge base

The file [`data/rules/warehouse_storage.txt`](../../../data/rules/warehouse_storage.txt) holds 7 rules and 40 facts about zones, shelves and products, for example:

```text
On(p, s) & ShelfIn(s, z) => Stored(p, z)
Chilled(p) & Stored(p, z) & Ambient(z) => Misplaced(p)
Reachable(a, b) & Door(b, c) => Reachable(a, c)
On(Milk, ColdRoom1)
```

A rule has an implicit universal quantifier in front of the whole: the first one means "for every product *p*, shelf *s* and zone *z*: if *p* stands on *s* and *s* is in zone *z*, then *p* is stored in *z*". These are definite clauses, as in lesson 5.2, only with variables. This base has no function symbols, and every variable of a conclusion also occurs in a premise. Such a base is called a Datalog base.

Choosing the predicates and constants is **knowledge engineering**: deciding what the base talks about and at what level of detail. For example, a zone without cooling is stated here directly by the fact *Ambient*, because rules of this form cannot say "a zone that is **not** the cold room".

## Inference

### Propositionalization

The simplest way: turn each rule into all its versions without variables, putting each constant in place of each variable. The result is a propositional base that the inference of lesson 5.2 can handle. The warehouse has 31 constants. A rule with three variables gives 31<sup>3</sup> = 29 791 rules without variables, and all 7 rules together 64 387. Almost all of them are useless, e.g. "if Milk stands on Dock and Dock is in the zone Yogurt, then …". With a function symbol there are infinitely many terms (Zero, *S*(Zero), *S*(*S*(Zero)), …), so infinitely many rules too.

### Generalized modus ponens

It is better to substitute only what the facts require. Given facts *p*<sub>1</sub>′, …, *p*<sub>n</sub>′ and a rule *p*<sub>1</sub> ∧ … ∧ *p*<sub>n</sub> ⇒ *q*, we look for a substitution *θ* that turns each premise into the matching fact. Then *q* follows with the substituted values. A **substitution** *θ* is a set of variable/term pairs, e.g. {*p*/Milk, *s*/ColdRoom1}. SUBST(*θ*, *α*) replaces each variable in *α* with its value.

### Unification

A **unifier** of two expressions *x* and *y* is a substitution *θ* with SUBST(*θ*, *x*) = SUBST(*θ*, *y*). The expressions can have variables on both sides:

| *x* | *y* | Unifier |
|---|---|---|
| Knows(John, *x*) | Knows(John, Jane) | {*x*/Jane} |
| Knows(John, *x*) | Knows(*y*, Bill) | {*y*/John, *x*/Bill} |
| Knows(John, *x*) | Knows(*y*, Mother(*y*)) | {*y*/John, *x*/Mother(John)} |
| Knows(John, *x*) | Knows(*x*, Elizabeth) | none |

A pair can have many unifiers. Knows(John, *x*) and Knows(*y*, *z*) are unified by {*y*/John, *x*/*z*}, but also by {*y*/John, *x*/John, *z*/John}. The first one binds only what is needed and is the **most general unifier** (MGU): every other one comes from it by a further substitution. The most general unifier is unique up to the names of variables.

Two details:

- **The occurs check.** A variable *x* cannot be unified with a term that contains it, e.g. with *F*(*x*): no finite term satisfies *x* = *F*(*x*). Before binding a variable to a term, check that the variable does not occur in it, also through the bindings already in *θ*.
- **Standardizing apart.** The last pair of the table has no unifier, because *x* would have to be John and Elizabeth at once. But "John knows everyone" and "everyone knows Elizabeth" are two separate sentences, and their variables only happen to have the same name. After renaming to *z*17, the pair Knows(John, *x*) and Knows(*z*17, Elizabeth) has the unifier {*z*17/John, *x*/Elizabeth}. That is why a rule's variables get new names before each use.

### Pseudocode

A substitution *θ* can be "chained": *x* bound to *y*, and *y* to AisleA. So a variable bound in *θ* is always checked through its value.

```text
function UNIFY(x, y, θ) returns a substitution that makes x and y identical, or failure
    if θ = failure then return failure
    if x = y then return θ
    if x is a variable then return UNIFY-VAR(x, y, θ)
    if y is a variable then return UNIFY-VAR(y, x, θ)
    if x and y are compounds then
        if their names differ or their numbers of arguments differ then return failure
        for each pair of arguments a, b, in order do
            θ ← UNIFY(a, b, θ)
        return θ
    return failure                                   ▷ e.g. two different constants

function UNIFY-VAR(var, x, θ) returns a substitution or failure
    if var is bound in θ to v then return UNIFY(v, x, θ)
    if x is a variable bound in θ to v then return UNIFY(var, v, θ)
    if OCCURS(var, x, θ) then return failure         ▷ the occurs check
    return θ extended with var/x                     ▷ a new θ; the given one stays as it was

function OCCURS(var, x, θ) returns true or false
    if x = var then return true
    if x is a variable bound in θ to v then return OCCURS(var, v, θ)
    if x is a compound then return true if var occurs in one of its arguments
    return false
```

UNIFY does not change the *θ* it is given; it returns a new one. This matters in forward chaining: the same *θ* is tried with many facts, and a failed try must not leave bindings behind.

### First-order forward chaining

Forward chaining from lesson 5.2 carries over to rules with variables. In each round every rule gets new names for its variables, and its premises are matched, one by one, to the known facts with UNIFY. Each match of all the premises gives the conclusion SUBST(*θ*, *q*). New facts are added after the round, and forward chaining stops after a round that added nothing.

```text
function FOL-FC(rules, facts) returns all the facts that follow
    repeat
        new ← { }
        for each rule p1 ∧ … ∧ pn ⇒ q in rules do
            give the rule's variables new names
            for each θ that unifies p1, …, pn with some known facts f1, …, fn do
                if SUBST(θ, q) is not a known fact then add it to new
        add new to facts
    until new is empty
    return facts
```

This function is ready in the package (`fol_forward_chain`), and in the notebook it uses your `unify`.

- **In a Datalog base forward chaining always stops.** New facts are made only of the base's constants, and there are finitely many such facts: the number of predicates times the number of constants to the power of the number of arguments.
- **With function symbols it may never stop.** The fact *Nat*(Zero) and the rule *Nat*(*x*) ⇒ *Nat*(*S*(*x*)) give a new fact in every round, forever. That is why the package accepts such a rule only with a limit on rounds.

This is not a flaw of this one method. Entailment in first-order logic is **semidecidable**: there is a procedure that confirms every conclusion that follows, but none that always answers "no" when a conclusion does not follow.

## Where this leads

- **Backward chaining with unification** is the basis of the Prolog language: a program is a set of definite clauses, and a query is proved from the goal, as in lesson 5.3.
- **Resolution with unification** (Robinson 1965) works for the whole of first-order logic, not only for definite clauses. Theorem provers are built on it.
- **The limits of module 5.** Logic says "yes", "no" or "I don't know". It does not say "probably", and the rules have to be written by hand. [Module 6](../../06_uncertainty/README.md) adds probability, and [module 7](../../07_machine_learning/README.md) shows rules learned from data.

## Trace it by hand

### Worked example: unification

The four pairs of the table, comparison by comparison:

<!-- generated:unify-trace example=unify_worked lang=en -->
**1. Knows(John, x) and Knows(John, Jane)**

| Comparison | What happens | θ after it |
|---|---|---|
| Knows(John, x) and Knows(John, Jane) | the same symbol Knows with as many arguments: compare them in turn | {} |
| John and John | identical | {} |
| x and Jane | a new binding x/Jane | {x/Jane} |

Most general unifier: {x/Jane}. Both expressions become Knows(John, Jane).

**2. Knows(John, x) and Knows(y, Bill)**

| Comparison | What happens | θ after it |
|---|---|---|
| Knows(John, x) and Knows(y, Bill) | the same symbol Knows with as many arguments: compare them in turn | {} |
| John and y | a new binding y/John | {y/John} |
| x and Bill | a new binding x/Bill | {y/John, x/Bill} |

Most general unifier: {y/John, x/Bill}. Both expressions become Knows(John, Bill).

**3. Knows(John, x) and Knows(y, Mother(y))**

| Comparison | What happens | θ after it |
|---|---|---|
| Knows(John, x) and Knows(y, Mother(y)) | the same symbol Knows with as many arguments: compare them in turn | {} |
| John and y | a new binding y/John | {y/John} |
| x and Mother(y) | a new binding x/Mother(y) | {y/John, x/Mother(y)} |

Most general unifier: {y/John, x/Mother(John)}. Both expressions become Knows(John, Mother(John)).

**4. Knows(John, x) and Knows(x, Elizabeth)**

| Comparison | What happens | θ after it |
|---|---|---|
| Knows(John, x) and Knows(x, Elizabeth) | the same symbol Knows with as many arguments: compare them in turn | {} |
| John and x | a new binding x/John | {x/John} |
| x and Elizabeth | x is already bound to John, so compare John and Elizabeth | {x/John} |
| John and Elizabeth | different symbols John and Elizabeth: failure | — |

No unifier.
<!-- /generated -->

In pair 2 a variable stands once on the left and once on the right: UNIFY binds a variable whichever side it is on. In pair 4 *x* already has the value John, so comparing *x* with Elizabeth comes down to comparing John with Elizabeth.

### Your turn

**Exercise 1.** For each statement choose the correct sentence:

1. "Every chilled product stands in the cold room."
   - a) ∀*p* (*Chilled*(*p*) ∧ *Stored*(*p*, ColdRoom))
   - b) ∀*p* (*Chilled*(*p*) ⇒ *Stored*(*p*, ColdRoom))
   - c) ∃*p* (*Chilled*(*p*) ⇒ *Stored*(*p*, ColdRoom))
2. "Some robot is charging."
   - a) ∃*r* (*Robot*(*r*) ⇒ *Charging*(*r*))
   - b) ∀*r* (*Robot*(*r*) ∧ *Charging*(*r*))
   - c) ∃*r* (*Robot*(*r*) ∧ *Charging*(*r*))
3. "Every shelf stands in some zone."
   - a) ∀*s* (*Shelf*(*s*) ⇒ ∃*z* *ShelfIn*(*s*, *z*))
   - b) ∃*z* ∀*s* (*Shelf*(*s*) ⇒ *ShelfIn*(*s*, *z*))
   - c) ∀*s* ∀*z* (*Shelf*(*s*) ⇒ *ShelfIn*(*s*, *z*))
4. "No flammable product stands by the chargers."
   - a) ∃*p* (*Flammable*(*p*) ∧ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))
   - b) ∀*p* (*Flammable*(*p*) ⇒ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))
   - c) ∀*p* (¬*Flammable*(*p*) ⇒ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))

Write in `task.py`, in the dict `SENTENCES`, the letter of the correct sentence for each statement.

**Exercise 2.** Find the most general unifier of each pair:

<!-- generated:unify-trace example=mgu_exercise lang=en show=inputs -->
1. Stored(x, ColdRoom) and Stored(Milk, z)
2. Near(x, Zone(x)) and Near(Robot1, y)
3. Near(x, Zone(x)) and Near(y, y)
4. Route(x, x) and Route(Dock, AisleA)
5. Path(x, y, x) and Path(y, z, AisleA)
6. Stored(x, y) and Stored(z, z)
<!-- /generated -->

Write in `task.py` the list `MGU`: for each pair a dict {variable: term} written as text, e.g. `{"p": "Cable", "s": "AisleA1"}`, or the string `"failure"` when there is no unifier. The tests accept any most general unifier, also a chained one or one with differently named variables.

## Properties

| | Unification | Forward chaining (Datalog) | Forward chaining with function symbols |
|---|---|---|---|
| Result | the most general unifier or "none" | all the facts that follow | more and more facts |
| Sound | yes | yes | yes |
| Complete | yes | yes, for definite clauses | every conclusion appears within finitely many rounds |
| Stops | always | always | not always |

### Limitations

- **Entailment is semi-decidable.** With function symbols forward chaining can go on forever, and when the conclusion does not follow, no method is guaranteed to stop.
- **Definite clauses only.** The forward chaining of this lesson is complete for rules of the form "conjunction ⇒ atom". It cannot express a disjunction in the conclusion, or negation.
- **Logic does not express uncertainty.** A fact is true or false. "Usually" and "probably" are the topic of module 6.
- **A person writes the knowledge base.** A missing or wrong fact gives wrong conclusions, and inference will not notice.

## Common mistakes

1. **No occurs check.** The variable *x* gets bound to *F*(*x*). Then *x* and *F*(*x*) have a "unifier", and substituting its value never ends.
2. **The occurs check without *θ*.** OCCURS does not look into the values of variables bound in *θ*. With *θ* = {*y*/*G*(*x*)} it does not notice that *x* occurs in *F*(*y*).
3. **Forgetting a binding.** A variable already bound in *θ* gets a new binding instead of a comparison through its value. Then P(*x*, *x*) and P(A, B) unify.
4. **Changing *θ* in place.** UNIFY adds bindings to the dict it was given. A failed try leaves bindings behind, and forward chaining, which tries the same *θ* with further facts, loses conclusions.
5. **`zip` without counting arguments.** `zip` stops at the shorter list, so P(*x*) unifies with P(*x*, *y*).
6. **Only the arguments.** The names of predicates or functions are not compared, so P(*x*) unifies with Q(*x*).
7. **A variable only on the left.** UNIFY binds a variable only from the first expression. Then John does not unify with *y*.
8. **The other side's binding.** UNIFY-VAR checks whether *var* is bound, but not whether *x* is bound when it is a variable too. In the pair P(*x*, *y*) and P(*y*, *x*), first *x*/*y* is made, then *y* meets *x*, and the occurs check finds *y* in *x* through *θ*. Unification fails, although {*x*/*y*} is enough.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants `SENTENCES` and `MGU` in `task.py` from both exercises of the section "Your turn".

### Part B: implementation

Implement two functions in `task.py`, following the pseudocode:

- `occurs(var, term, theta)`: whether the variable occurs in the term, also through the bindings in `theta`;
- `unify(x, y, theta)`: the most general unifier of `x` and `y` that extends `theta`, or `None`.

Terms and atoms come from the module `introai.logic.fol`: `Var(name)` is a variable, `Const(name)` a constant, and `Compound(op, args)` an atom or a function term (`op` is the name, `args` a tuple of arguments). `parse_term("Knows(John, x)")` builds an expression from text. A substitution is a dict {`Var`: term}. The helper function `unify_var` is in the pseudocode; you can write it or fit its body into `unify`.

The tests check:

- `occurs`, also through the bindings in `theta`;
- `unify` on the textbook's examples, with a variable on either side, with different names and numbers of arguments, with a bound variable and with a chain of bindings;
- whether the result is a most general unifier, on examples and on random pairs;
- the occurs check;
- whether `unify` leaves the given `theta` unchanged;
- whether the package's forward chaining with your `unify` derives in the warehouse the same facts as with the course's unification.

`task.py` does not import `introai.logic.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/05_knowledge_and_logic/05_first_order_logic
```

Start with `occurs`, then write `unify`.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain how a most general unifier differs from any unifier.
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **The form of the substitution.** A binding may lead to another bound variable (*x*/*y*, *y*/AisleA), and the variables of the result may have other names. What counts is whether the unifier is most general.
- **The function `unify_var`.** The tests call only `occurs` and `unify`.
- **Speed.** Slow code passes if it fits within the step limit.
- **Understanding.** Passing tests do not prove that you can write a sentence with quantifiers.
- **Working around the import ban.** The test detects a plain import of `introai.logic.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. Your unification on the textbook's pairs, standardizing apart and the occurs check.
2. The warehouse: which facts follow, and in how many rounds?
3. How many propositional rules does one first-order rule replace?
4. A function symbol: forward chaining that never ends.
5. Your turn: warehouse rules of your own.

## Review questions

1. Why do we write "every robot has a battery" with ⇒, and "some shelf is empty" with ∧? What would both sentences mean with the other connective?
2. How many rules without variables would propositionalization give for the rule *Reachable*(*a*, *b*) ∧ *Door*(*b*, *c*) ⇒ *Reachable*(*a*, *c*) with 31 constants? Why does inference with unification not need to build them?
3. What is the occurs check for? What would the unification of P(*x*, *F*(*x*)) and P(*y*, *y*) return without it, and what would happen next?
4. Why do rules get new variable names before each use? Give an example where without it inference would lose a conclusion.
5. Why does forward chaining in the warehouse base always stop, but not with the rule *Nat*(*x*) ⇒ *Nat*(*S*(*x*))? What does that tell about first-order logic?

## If you get stuck

<details>
<summary>Hint 1: occurs</summary>

There are four cases: `term == var`; `term` is a variable bound in `theta` (check its value); `term` is a `Compound` (check the arguments, e.g. with `any(...)`); otherwise `False`.

</details>

<details>
<summary>Hint 2: a new θ</summary>

`{**theta, var: x}` makes a new dict with one more binding and leaves `theta` unchanged. Do not write `theta[var] = x`.

</details>

<details>
<summary>Hint 3: arguments</summary>

First compare `x.op` with `y.op`, and `len(x.args)` with `len(y.args)`. Only then go over the pairs `zip(x.args, y.args)`, passing on the `theta` returned by the previous call and stopping at the first `None`.

</details>

## Key takeaways

- First-order logic talks about objects, relations and functions; quantifiers let us say "every" and "some".
- ∀ usually goes with ⇒, and ∃ with ∧; the order of quantifiers changes the meaning.
- Unification finds the most general substitution that makes two expressions identical. It needs the occurs check and standardizing apart.
- Generalized modus ponens with unification does not build rules without variables, of which propositionalization gives tens of thousands.
- In a Datalog base forward chaining always stops; with function symbols it can go on forever: entailment in first-order logic is semidecidable.

## What next

- After your own attempt, compare with the solution and answers in [solutions/05_knowledge_and_logic/05_first_order_logic/](../../../solutions/05_knowledge_and_logic/05_first_order_logic/).
- This is the last lesson of module 5. Next comes [module 6](../../06_uncertainty/README.md): uncertainty and probability.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 8 (first-order logic) and 9.1–9.3 (propositionalization, unification, forward chaining).
- J. A. Robinson, "A Machine-Oriented Logic Based on the Resolution Principle", *Journal of the ACM* 12(1), 1965, pp. 23–41.
