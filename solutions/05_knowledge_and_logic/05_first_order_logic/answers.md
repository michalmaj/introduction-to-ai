**English** | [Polski](answers.pl.md)

# Lesson 5.5 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/05_knowledge_and_logic/05_first_order_logic/README.md).

## Part A

### Exercise 1: writing sentences

```python
SENTENCES = {1: "b", 2: "c", 3: "a", 4: "b"}
```

1. "Every chilled product stands in the cold room" is ∀ with ⇒ (b). Sentence a) claims that every object is a chilled product in the cold room. Sentence c) is true as soon as there is one object that is not chilled.
2. "Some robot is charging" is ∃ with ∧ (c). Sentence a) is true as soon as anything exists that is not a robot. Sentence b) claims that every object is a charging robot.
3. "Every shelf stands in some zone" is ∀*s* … ∃*z* (a). In b) one zone holds all the shelves, and in c) every shelf stands in every zone.
4. "No flammable product stands by the chargers" is b): for every product, if it is flammable, there is no zone by the chargers where it is stored. Sentence a) talks about one product only, and c) about products that are **not** flammable.

### Exercise 2: most general unifiers

```python
MGU = [
    {"x": "Milk", "z": "ColdRoom"},
    {"x": "Robot1", "y": "Zone(Robot1)"},
    "failure",
    "failure",
    {"x": "AisleA", "y": "AisleA", "z": "AisleA"},
    {"x": "z", "y": "z"},
]
```

<!-- generated:unify-trace example=mgu_exercise lang=en -->
**1. Stored(x, ColdRoom) and Stored(Milk, z)**

| Comparison | What happens | θ after it |
|---|---|---|
| Stored(x, ColdRoom) and Stored(Milk, z) | the same symbol Stored with as many arguments: compare them in turn | {} |
| x and Milk | a new binding x/Milk | {x/Milk} |
| ColdRoom and z | a new binding z/ColdRoom | {x/Milk, z/ColdRoom} |

Most general unifier: {x/Milk, z/ColdRoom}. Both expressions become Stored(Milk, ColdRoom).

**2. Near(x, Zone(x)) and Near(Robot1, y)**

| Comparison | What happens | θ after it |
|---|---|---|
| Near(x, Zone(x)) and Near(Robot1, y) | the same symbol Near with as many arguments: compare them in turn | {} |
| x and Robot1 | a new binding x/Robot1 | {x/Robot1} |
| Zone(x) and y | a new binding y/Zone(x) | {x/Robot1, y/Zone(x)} |

Most general unifier: {x/Robot1, y/Zone(Robot1)}. Both expressions become Near(Robot1, Zone(Robot1)).

**3. Near(x, Zone(x)) and Near(y, y)**

| Comparison | What happens | θ after it |
|---|---|---|
| Near(x, Zone(x)) and Near(y, y) | the same symbol Near with as many arguments: compare them in turn | {} |
| x and y | a new binding x/y | {x/y} |
| Zone(x) and y | y occurs in Zone(x), that is in Zone(y): failure (the occurs check) | — |

No unifier.

**4. Route(x, x) and Route(Dock, AisleA)**

| Comparison | What happens | θ after it |
|---|---|---|
| Route(x, x) and Route(Dock, AisleA) | the same symbol Route with as many arguments: compare them in turn | {} |
| x and Dock | a new binding x/Dock | {x/Dock} |
| x and AisleA | x is already bound to Dock, so compare Dock and AisleA | {x/Dock} |
| Dock and AisleA | different symbols Dock and AisleA: failure | — |

No unifier.

**5. Path(x, y, x) and Path(y, z, AisleA)**

| Comparison | What happens | θ after it |
|---|---|---|
| Path(x, y, x) and Path(y, z, AisleA) | the same symbol Path with as many arguments: compare them in turn | {} |
| x and y | a new binding x/y | {x/y} |
| y and z | a new binding y/z | {x/y, y/z} |
| x and AisleA | x is already bound to y, so compare y and AisleA | {x/y, y/z} |
| y and AisleA | y is already bound to z, so compare z and AisleA | {x/y, y/z} |
| z and AisleA | a new binding z/AisleA | {x/y, y/z, z/AisleA} |

Most general unifier: {x/AisleA, y/AisleA, z/AisleA}. Both expressions become Path(AisleA, AisleA, AisleA).

**6. Stored(x, y) and Stored(z, z)**

| Comparison | What happens | θ after it |
|---|---|---|
| Stored(x, y) and Stored(z, z) | the same symbol Stored with as many arguments: compare them in turn | {} |
| x and z | a new binding x/z | {x/z} |
| y and z | a new binding y/z | {x/z, y/z} |

Most general unifier: {x/z, y/z}. Both expressions become Stored(z, z).
<!-- /generated -->

- In pair 3, *x* is bound to *y*, and then *y* would have to be *Zone*(*x*), that is *Zone*(*y*). The occurs check catches it.
- In pair 5 the chain *x*/*y*, *y*/*z*, *z*/AisleA is as good as three bindings to AisleA: the tests accept both.
- In pair 6, {*z*/*x*, *y*/*x*} or {*x*/*y*, *z*/*y*} are just as good. The answer {*x*/Milk, *y*/Milk, *z*/Milk} unifies the pair but is not the most general.

## Part B

The reference solution follows the lesson's pseudocode: `occurs` is recursive, and `unify` uses the helper `unify_var` and returns `{**theta, var: x}`, so it never changes the given `theta`.

Alternatives:

- [unify_with_a_stack.py](alternatives/unify_with_a_stack.py) keeps the pairs still to unify on a stack instead of recursion, and checks variables bound in `theta` through their values;
- [unify_idempotent.py](alternatives/unify_idempotent.py) substitutes each new binding into the other values, so `theta` has no chains.

## Review questions

### 1. ∀ with ⇒, ∃ with ∧

∀*r* (*Robot*(*r*) ⇒ *HasBattery*(*r*)) restricts the claim to robots: for an object that is not a robot, the implication is true and says nothing about it. With ∧ the sentence would say that every object is a robot with a battery, which is false in a warehouse with milk and shelves. ∃*s* (*Shelf*(*s*) ∧ *Empty*(*s*)) requires an object that is a shelf and is empty. With ⇒ any object that is not a shelf would do, because an implication with a false premise is true, so the sentence would be true almost always.

A good answer includes:

- the meaning of both sentences with the other connective;
- the role of a false premise of an implication.

### 2. Propositionalization against unification

The rule has three variables, so 31<sup>3</sup> = 29 791 versions without variables, almost all of them useless. Unification substitutes only values that match existing facts: the premise *Reachable*(*a*, *b*) binds *a* and *b* to the arguments of a known fact, and *Door*(*b*, *c*) matches only doors that start at the same *b*. In experiment 2 the whole inference in the warehouse called `unify` 18 175 times, while propositionalization would give 64 387 rules to check in every round.

A good answer includes:

- the number 29 791 with an explanation;
- the point that unification is driven by the facts.

### 3. The occurs check

P(*x*, *F*(*x*)) and P(*y*, *y*): first *x*/*y*, then *F*(*x*) with *y*. Without the occurs check this gives *y*/*F*(*x*), that is *y* = *F*(*y*). No finite term satisfies that, and substituting the variable's value never ends: *F*(*F*(*F*(…))). A program that uses such a result loops forever or derives a conclusion that does not follow from the base. With the occurs check, UNIFY correctly answers "none".

A good answer includes the result without the occurs check and its effect: an infinite term or unsound inference.

### 4. Standardizing apart

The variables of each rule are bound by its own quantifier, so *x* in one sentence and *x* in another are different variables. Without renaming, unification treats them as one and forces the same value on them. An example: the base has "everyone knows Elizabeth", Knows(*x*, Elizabeth), and we ask "whom does John know?", Knows(John, *x*). Without renaming the pair has no unifier and we lose the answer Elizabeth. After renaming to Knows(*z*17, Elizabeth), the unifier {*z*17/John, *x*/Elizabeth} gives Knows(John, Elizabeth). The same happens when one proof uses the same rule twice.

A good answer includes:

- the point that variables of different sentences are independent;
- an example of a lost conclusion.

### 5. When forward chaining stops

In the warehouse base the rules have no function symbols, so new facts are made only of the base's constants. With 31 constants and finitely many predicates there are finitely many facts, and each round adds at least one new one, so the rounds must come to an end. The rule *Nat*(*x*) ⇒ *Nat*(*S*(*x*)) makes new terms, *S*(Zero), *S*(*S*(Zero)), …, so there are infinitely many facts and each round brings a new one. Entailment in first-order logic is semidecidable: inference finds every conclusion that follows, but cannot always establish that a conclusion does not follow.

A good answer includes:

- finitely many facts without function symbols;
- infinitely many terms with a function symbol;
- the notion of semidecidability or a description of it.

## Measurements from the notebook

The reference version:

| Measurement | Result |
|---|---|
| Experiment 1 | the first three Knows pairs unify, the fourth only after renaming; three pairs have no unifier because of the occurs check |
| Experiment 2: the warehouse | 40 facts, 50 new ones in 4 rounds (18, 14, 13, 5); `unify` called 18 175 times |
| Experiment 2: conclusions | Cheese and Paint in the wrong place; Boxes cannot be picked (the mezzanine has no door) |
| Experiment 3: the warehouse | 31 constants; 64 387 rules without variables instead of 7 (two rules with 29 791 each, five with 961) |
| Experiment 3: the 20 × 12 hall | 57 600 rules without variables, 896 of them about neighbouring cells; 6 safe cells from three dry ones |
| Experiment 4: *Nat* | without a limit the package refuses; with a limit of 5 rounds each round gives one new fact |
| Experiment 5 (the notebook's example) | 51 new facts in 4 rounds; Boxes, Cheese and Paint in the wrong place |
