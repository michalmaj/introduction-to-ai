**English** | [Polski](README.pl.md)

# Lesson 5.2 — Rules and forward chaining

**Core** · Prerequisites: 5.1 Knowledge representation and propositional logic (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write an expert's knowledge as "if … then …" rules and recognise Horn clauses;
- trace forward chaining with premise counts and an agenda by hand;
- implement forward chaining and explain why it is sound and complete for Horn rules;
- measure how the cost of inference depends on the size of the rule base and on an index;
- point out what Horn rules cannot express.

## The problem

A warehouse robot reports symptoms: the battery light is red, charging takes too long, the charger's LED is off. An experienced technician knows at once what to do: "it's the charger, it needs repair". Their knowledge can be written in rules:

```text
battery_light_red & charging_slow => power_fault
power_fault & charger_led_off => charger_fault
charger_fault => repair_charger
```

The file [`data/rules/robot_diagnostics.txt`](../../../data/rules/robot_diagnostics.txt) holds 22 such rules about power, the motor, the wheels, the lidar and the radio. A program that derives all the conclusions of these rules from observations is the simplest **rule-based system**.

In lesson 5.1 model checking was sound and complete, but exponential. Here the sentences are simpler, and that makes inference fast.

## Intuition

The technician starts from what they see and adds one conclusion after another. The light and the slow charging give a power fault; the power fault and the LED that is off give a charger fault; the charger fault gives the recommendation to repair it. Every new conclusion can trigger further rules. They stop when nothing new follows.

This is **forward chaining**: from facts to conclusions, driven by the data.

## Formal model and pseudocode

### Horn clauses

A **literal** is a symbol or its negation. A **clause** is a disjunction of literals. A **Horn clause** has at most one literal without a negation, and a **definite clause** exactly one. The definite clause ¬*a* ∨ ¬*b* ∨ *c* is equivalent to the implication *a* ∧ *b* ⇒ *c*, that is, to a rule. A fact *a* is a definite clause without premises.

The rules of this lesson are definite clauses: a conjunction of symbols ⇒ one symbol. The symbols that no rule concludes (e.g. `battery_light_red`) are **observations**: the system can only be told them.

### Modus ponens

From *a*<sub>1</sub>, …, *a*<sub>*k*</sub> and the rule *a*<sub>1</sub> ∧ … ∧ *a*<sub>*k*</sub> ⇒ *c* follows *c*. This inference rule is called **modus ponens**. It is sound: if the premises and the rule are true in a model, so is *c*.

### Forward chaining with counts

The algorithm PL-FC-ENTAILS from Russell and Norvig's textbook:

- every rule has a **count**: how many of its premises are not known yet (at the start, the number of premises);
- the **agenda** is a queue of facts to process: first in, first out; at the start it holds the initial facts;
- the algorithm takes a fact from the front of the agenda. A known fact is skipped. A new fact is recorded as known, and the count of every rule that has it among its premises drops by 1, going through the rules in file order. When a count reaches 0, the rule's conclusion goes to the end of the agenda;
- it ends when the agenda is empty.

A fact appears on the agenda a second time when two rules conclude it, or when it was given twice. It must then be skipped: otherwise it would lower the counts a second time and a rule would fire without all its premises. Skipping known facts also protects against cycles of rules, e.g. *a* ⇒ *b* and *b* ⇒ *a*, in the version without counts, where a rule fires every time all its premises are known. The version with counts ends even without skipping, because each count passes 0 only once.

### Pseudocode

```text
function FORWARD-CHAIN(rules, facts) returns the known facts, in order
    count[r] ← number of premises of r, for every rule r
    known ← empty list;  agenda ← a queue with facts, in the given order
    while agenda is not empty do
        p ← take from the front of agenda
        if p is in known then continue                  ▷ a fact is processed once
        append p to known
        for each rule r, in order, with p among its premises do
            count[r] ← count[r] − 1
            if count[r] = 0 then put the conclusion of r at the end of agenda
    return known

function FC-ENTAILS(rules, facts, q) returns true or false
    the same loop, returning true as soon as q is taken from the agenda
    return false
```

### Properties

- **Soundness.** Every step is modus ponens, so every derived fact follows from the base.
- **Completeness for definite clauses.** When the algorithm ends, the known facts form a model of the base: every rule whose premises are known has a known conclusion. It is the smallest model in which all the facts are true; every fact that follows from the base is true in it, and so it has been derived.
- **Time.** Every fact is processed once, and every premise of every rule is "counted off" once. With an **index** (for each symbol, the list of rules in which it is a premise) the time is linear in the size of the base. The lesson's version, which goes through all rules for every fact, costs about *f* · *m* steps for *f* facts and *m* rules. You will measure the difference in experiment 3.

### What Horn rules cannot express

Horn rules cannot have a disjunction in the conclusion. The sentence "a damp cell ⇒ water on one of the neighbours" of lesson 5.1 is *D* ⇒ *W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …, not a rule with a single conclusion. The safety of cells, however, can be written as Horn rules: "a visited dry cell ⇒ each of its neighbours is safe". In experiment 2 the robot on such rules gets as far as the robot with model checking, in a fraction of a millisecond, but it does not know where the water is.

Like all of classical logic, Horn rules are **monotonic**: a new fact or a new rule can only add conclusions. Exceptions such as "the robot works, unless…" cannot be written in them directly.

### Limitations

- Only rules with a conjunction of premises and a single conclusion; no disjunctions and no negations in conclusions.
- Inference derives everything it can, including facts nobody asked about.
- No uncertainty: a single wrong observation gives a certain, wrong conclusion.

## Trace it by hand

### Worked example

<!-- generated:fc-trace example=fc_worked lang=en -->
Rules:

1. a ⇒ c
2. b ∧ c ⇒ d
3. c ∧ e ⇒ f
4. d ⇒ f

Facts at the start: a, b.

| Step | Fact from the agenda | Counts that change | Rules fired | Agenda after the step |
|---|---|---|---|---|
| 1 | a | rule 1: 0 | 1 | b, c |
| 2 | b | rule 2: 1 | — | c |
| 3 | c | rule 2: 0, rule 3: 1 | 2 | d |
| 4 | d | rule 4: 0 | 4 | f |
| 5 | f | — | — | — |

Known facts, in order: a, b, c, d, f. Counts at the end: 0, 0, 1, 0.
<!-- /generated -->

Fact *f* is derived by rule 4, although rule 3 concludes it too: its premise *e* never became known, so the count of rule 3 stays at 1.

### Your turn

<!-- generated:fc-trace example=fc_exercise lang=en show=inputs -->
Rules:

1. a ⇒ d
2. b ∧ d ⇒ e
3. c ∧ e ⇒ f
4. a ∧ f ⇒ g
5. d ∧ h ⇒ g
6. b ⇒ c
7. e ∧ g ⇒ b

Facts at the start: a, b.
<!-- /generated -->

Write in `task.py`:

- `ORDER`: the facts in the order they are taken from the agenda for the first time;
- `COUNTS`: the count of each of the 7 rules at the end.

## Properties

| | Forward chaining |
|---|---|
| Sound | yes |
| Complete | yes, for definite clauses (Horn rules) |
| Time | linear with an index; about *f* · *m* when every fact goes through all rules |
| Direction | from facts to conclusions (data-driven) |
| Result | every conclusion, including those nobody asked about |

## Common mistakes

1. **One premise is enough.** A rule fires when any of its premises is known, not all of them.
2. **No memory of known facts.** A fact taken from the agenda a second time is processed again and goes into the result a second time. If, in addition, a rule fires every time all its premises are known, a cycle of rules refills the agenda for ever.
3. **A fact counted twice.** A fact that comes back to the agenda lowers the counts a second time. A rule with the premises *c* ∧ *d* then fires after *c* twice, without *d*.
4. **Conclusions that fire nothing.** A fired rule's conclusion is recorded as known but not put on the agenda, so it does not fire further rules. Chains longer than one step break off.
5. **Forgetting the initial facts.** The result holds only the derived facts, without the ones we started from.

The lesson's tests catch each of these mistakes, in `forward_chain` and in `fc_entails` alike.

## Task

### Part A: by hand

Fill in `ORDER` and `COUNTS` in `task.py`, following "Your turn".

### Part B: implementation

Implement in `task.py`, following the pseudocode:

- `forward_chain(rules, facts)`: every known fact, in the order in which the facts are first taken from the agenda;
- `fc_entails(rules, facts, query)`: whether forward chaining reaches `query`.

A rule has `rule.premises` (a tuple of names) and `rule.conclusion` (a name), and facts are names. The agenda can be a `collections.deque`.

The tests compare the **set** of derived facts with the course's version, so the order in Part B need not match fact by fact. They check:

- diagnostics bases with various observations, and random rule bases;
- rules that must not fire without all their premises;
- a fact reached twice, and initial facts given twice;
- a cycle of rules, which must end;
- `fc_entails` on examples, and the hall robot driving on your `fc_entails`.

`task.py` does not import `introai.logic.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/05_knowledge_and_logic/02_forward_chaining
```

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why a fact taken from the agenda a second time must be skipped.
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **The order of facts in Part B.** Only Part A checks it.
- **The speed of your code.** A version without an index passes; experiment 3 shows the difference.
- **Understanding.** Passing tests do not prove that you can explain why forward chaining is complete.
- **Ways around the import ban.** The test detects a plain import of `introai.logic.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. What does forward chaining derive from two sets of the robot's symptoms?
2. How far does the hall robot get on Horn rules, and what can it not do?
3. How does the time of inference grow with the size of the rule base, without an index and with one?
4. Your turn: your own rules.

## Review questions

1. Why is the rule *a* ∧ *b* ⇒ *c* a Horn clause? Write it as a disjunction of literals.
2. Forward chaining is complete for Horn rules, and model checking for all sentences. What do we gain, then, by restricting ourselves to Horn rules?
3. Suppose a rule fires every time all its premises are known, and known facts are not skipped. Why can inference then fail to end? Give the smallest example. Why does the version with counts from the pseudocode end even without skipping?
4. The robot on Horn rules gets as far in the hall as the robot with model checking. Is that a coincidence? What does it lack?
5. Adding a rule never takes a conclusion away. Why? How does that make exceptions hard to write?

## If you get stuck

<details>
<summary>Hint 1: counts</summary>

Make a list `count = [len(rule.premises) for rule in rules]`. When you take a new fact, go over `enumerate(rules)` and lower `count[k]` where `fact in rule.premises`.

</details>

<details>
<summary>Hint 2: the agenda</summary>

`agenda = deque(facts)`, and in the loop `fact = agenda.popleft()`. Add a rule's conclusion with `agenda.append(rule.conclusion)`. Keep the known facts in a list (for the order), or in a set and a list.

</details>

<details>
<summary>Hint 3: fc_entails</summary>

It is the same loop, returning `True` when the fact taken is `query` and `False` when the agenda runs out. It can also simply check whether `query` is in the result of `forward_chain`.

</details>

## Key takeaways

- A rule *a* ∧ *b* ⇒ *c* is a definite clause; a rule-based system derives every conclusion of the rules from the observations.
- Forward chaining with counts and an agenda is sound and complete for Horn rules.
- A fact is processed once: that protects the counts and ends cycles.
- With an index of rules inference runs in linear time; without it the cost grows faster.
- Horn rules cannot express a disjunction in a conclusion, nor exceptions.

## What next

- After your own attempt, compare with the solution and answers in [solutions/05_knowledge_and_logic/02_forward_chaining/](../../../solutions/05_knowledge_and_logic/02_forward_chaining/).
- Lesson 5.3 reverses the direction: backward chaining starts from a question and asks the user only about the observations it needs.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 7.5.4 (forward and backward chaining).
