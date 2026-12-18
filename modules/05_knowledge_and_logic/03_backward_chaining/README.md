**English** | [Polski](README.pl.md)

# Lesson 5.3 — Backward chaining and an expert system

**Core** · Prerequisites: 5.2 Rules and forward chaining (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- trace backward chaining from a goal down to observations and draw it as an AND-OR tree;
- implement backward chaining that asks the user only about the observations it needs and does not loop on cycles of rules;
- build the explanations "why are you asking?" and "how did you get there?";
- talk to your own expert system about a broken robot;
- explain where the symbolic approach reaches its limits.

## The problem

An operator calls the service desk: a robot in the hall is not working right. The technician does not ask them to describe all 17 things that could be checked. They start from a suspicion and ask only what they need: "Is the battery light red? Does charging take longer than usual?". When the operator asks "why do you need that?", the technician explains what they are checking. At the end they say what to fix and why.

That is how an **expert system** works: a rule base (the technician's knowledge from lesson 5.2), an inference mechanism and a dialog with the user. In lesson 5.2 forward chaining needed all observations up front. Here we reverse the direction.

## Intuition

The technician supposes: "maybe the battery needs replacing?". To confirm that, they need a worn battery. To confirm a worn battery, they need a power fault and the charger's LED on. A power fault requires the red light and slow charging. About the things that the rules cannot derive, they ask the operator.

If some premise cannot be confirmed, the technician drops that path and tries the next hypothesis. Answers they already know, they remember and do not ask again.

This is **backward chaining**: from a goal to facts, driven by a question.

## Formal model and pseudocode

### An AND-OR tree

To prove a goal, **one** rule that concludes it is enough: a goal is an OR node, with one branch for each of its rules. A rule needs **all** its premises: a rule is an AND node, with one branch for each premise. Proving a goal is a depth-first search, as in module 2, but over an AND-OR tree whose nodes are goals and rules rather than states.

The figure shows the tree for the rules of the worked example below. Rectangles are goals (OR nodes), rounded nodes are rules (AND nodes). Goal *g* has two rules, so it is enough that one of them succeeds; the rule *c* ∧ *d* ⇒ *g* needs both *c* and *d*.

```mermaid
flowchart TD
    G["g"] --> R1(["c ∧ d ⇒ g"])
    G --> R2(["e ⇒ g"])
    R1 --> C["c"]
    R1 --> D["d"]
    R2 --> E["e"]
    C --> R3(["a ⇒ c"])
    D --> R4(["b ⇒ d"])
    E --> R5(["f ⇒ e"])
    R3 --> A["a ?"]
    R4 --> B["b ?"]
    R5 --> F["f ?"]
```

The question mark marks an observation: a symbol that no rule concludes. That is what the system asks the user about.

### The strategy

The rules followed by the system of this lesson:

- **An observation:** ask `ask(observation, chain)` at most once and remember the answer. `chain` lists the goals from the top goal down to the goal whose rule needs the observation.
- **A derived goal:** try the rules that conclude it, in file order. Prove premises from left to right. At the first premise that cannot be proved, drop the rule and take the next one.
- **A cycle:** a goal that is already being proved higher up in the chain fails. Without this, the rules *a* ⇒ *b* and *b* ⇒ *a* would prove each other for ever.

With these rules backward chaining proves a goal exactly when forward chaining from the observations that would be answered "yes" would derive that goal. The difference is in what has to be asked: only the observations on the paths explored.

### A proof and explanations

A successful proof is a tree: for a goal, a rule and the proofs of its premises; for an observation, the answer "yes". From it we take the **"how?"** explanation, the proof written from the top:

```text
replace_battery: from battery_worn
  battery_worn: from power_fault and charger_led_on
    power_fault: from battery_light_red and charging_slow
      battery_light_red: observed
      charging_slow: observed
    charger_led_on: observed
```

The **"why are you asking?"** explanation is the chain of goals at the moment of the question: "I am trying to establish *power_fault*, which is needed for *battery_worn*, which is needed for *replace_battery*".

### Pseudocode

```text
function BACKWARD-CHAIN(rules, goal, ask) returns a proof or failure
    answers ← empty map                                      ▷ remembered answers
    return PROVE(goal, chain = [])

function PROVE(fact, chain) returns a proof or failure
    if fact is in chain then return failure                  ▷ a cycle
    if no rule concludes fact then                           ▷ an observation
        if fact is not in answers then answers[fact] ← ask(fact, chain)
        return OBSERVED(fact) if answers[fact] else failure
    for each rule r concluding fact, in order do
        proofs ← empty list
        for each premise p of r, from left to right do
            q ← PROVE(p, chain + [fact])
            if q is failure then stop trying r
            append q to proofs
        if every premise was proved then return PROOF(fact, r, proofs)
    return failure

function EXPLAIN(proof, depth = 0) returns lines
    if proof is an observation then return [indent(depth) + fact + ": observed"]
    lines ← [indent(depth) + fact + ": from " + the premises of its rule, joined by " and "]
    for each premise proof q do append EXPLAIN(q, depth + 1) to lines
    return lines
```

### Expert systems

An **expert system** is a program that solves problems in a narrow domain from knowledge written down by experts. It has three parts: a knowledge base (rules), an inference mechanism and a dialog with the user. The best-known example is MYCIN, built in the 1970s at Stanford University. With a few hundred rules and backward chaining it identified the bacteria behind severe infections and chose antibiotics. It answered "why?" and "how?" questions, and expressed uncertainty with certainty factors. Although it worked, it was never used routinely with patients.

### Limitations of the symbolic approach

- **Brittleness.** The system knows only what is in its rules. Outside them it is silent, or wrong with full certainty: in experiment 3 a single wrong observation gives a certain, wrong diagnosis with a convincing explanation.
- **The knowledge-acquisition bottleneck.** Someone has to invent, write and check every rule. For real devices that means thousands of rules that are hard to keep consistent.
- **No uncertainty.** In pure logic an observation is true or false. There is no way to say "the sensor is usually right". MYCIN added certainty factors to its rules, and [module 6](../../06_uncertainty/README.md) adds probability.
- **No common sense.** The system does not know things obvious to a person unless someone wrote them down.
- **Monotonicity.** New information does not take conclusions away, so exceptions must be foreseen in the rules.

[Module 7](../../07_machine_learning/README.md) shows the other approach: rules and models learned from data.

## Trace it by hand

### Worked example

<!-- generated:bc-trace example=bc_worked lang=en -->
Rules:

1. c ∧ d ⇒ g
2. e ⇒ g
3. a ⇒ c
4. b ⇒ d
5. f ⇒ e

Goal: g. The user's answers: a yes, b no, f yes.

| Question | Observation | Chain of goals ("why?") | Answer |
|---|---|---|---|
| 1 | a | g → c | yes |
| 2 | b | g → d | no |
| 3 | f | g → e | yes |

Goal g is proved by rule 2. The proof ("how?"):

```text
g: from e
  e: from f
    f: observed
```
<!-- /generated -->

Rule 1 fails, because *d* needs *b* and the answer is "no". The system drops it and tries rule 2. Look at the chains: when asking about *a* the system is proving *c* for the goal *g*; when asking about *f*, it is proving *e*.

### Your turn

<!-- generated:bc-trace example=bc_exercise lang=en show=inputs -->
Rules:

1. d ∧ e ⇒ g
2. f ⇒ g
3. a ∧ b ⇒ d
4. c ⇒ d
5. b ∧ h ⇒ e
6. c ⇒ f

Goal: g. The user's answers: a yes, b no, c yes, h yes.
<!-- /generated -->

Write in `task.py`:

- `QUESTIONS`: the observations the system asks about, in order;
- `WHY`: the chain of goals passed to `ask` when the system asks about *c*;
- `HOW`: the lines of `explain` for the proof of *g*.

### Talking to the system

After writing Part B, talk to your system in the terminal:

```bash
uv run python modules/05_knowledge_and_logic/03_backward_chaining/consult.py
```

Think of a robot with some fault and answer `yes` or `no`; `why` shows what the system is trying to establish. With the flag `--reference` you talk to the course's version. With the option `--rules FILE` the system uses the rules of your file instead of `data/rules/robot_diagnostics.txt`; the goals are then the conclusions that no rule uses as a premise, in file order.

## Properties

| | Backward chaining | Forward chaining (5.2) |
|---|---|---|
| Direction | from a goal to observations | from observations to conclusions |
| What it asks | only the observations on the paths explored | needs all observations up front |
| Result | a proof of one goal | every conclusion |
| Sound and complete for Horn rules | yes (with protection against cycles) | yes |
| Cost | depends on the number of paths to the goal; paths shared by several goals may be repeated | linear with an index |

## Common mistakes

1. **No protection against cycles.** A goal that is already being proved higher up is proved anew. The rules *a* ⇒ *b* and *b* ⇒ *a* give endless recursion.
2. **Asking what the rules can prove.** The system asks the user about goals that rules conclude too, instead of proving them.
3. **Asking the same question twice.** Answers are not remembered, so an observation needed by two rules is asked twice.
4. **One premise is enough.** A rule counts as proved when one of its premises has been proved.
5. **A chain without its top.** The chain passed to `ask` lacks the first goal, so "why?" does not say why the system started at all.
6. **A proof without its premises.** The proof of a goal keeps the rule but not the proofs of its premises, so the "how?" explanation stops after one step.
7. **A flat explanation.** `explain` writes the premises' lines without indenting them, so it is not clear what follows from what.
8. **Remembered failures.** The system remembers not only the answers but also the goals it failed to prove. A goal that failed only because its proof led back to a goal higher on the chain is never tried again, although later, by another path, it could be proved.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in `QUESTIONS`, `WHY` and `HOW` in `task.py`, following "Your turn".

### Part B: implementation

Implement in `task.py`, following the pseudocode:

- `backward_chain(rules, goal, ask)`: a proof of the goal (`Proof`) or `None`;
- `explain(proof)`: the lines of the "how?" explanation.

`ask(observation, chain)` returns `True` or `False`. `Proof(fact, rule, premises)` comes from `introai.logic.proof`; for an observation `rule` is `None` and `premises` is empty.

The order of questions and the chains are part of the task, because "why?" depends on them. The tests therefore compare them with the course's version. They also check that:

- the system does not ask about facts that can be derived, and does not ask twice;
- a cycle of rules ends;
- every step of a proof uses a rule of the base;
- on random bases the system proves exactly what forward chaining derives;
- `explain` gives lines in the stated format.

`task.py` does not import `introai.logic.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/05_knowledge_and_logic/03_backward_chaining
```

Start with `backward_chain`, then `explain`, and finally talk to the system with `consult.py`.

### Acceptance criteria

- All the lesson's tests pass.
- You have held a conversation with `consult.py` and understood the answer to "why".
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **The conversation in the terminal itself.** The package's tests check the dialog's logic; you run `consult.py` yourself.
- **The speed of your code.** Slow code passes if it fits within the step limit.
- **Understanding.** Passing tests do not prove that you can explain why an expert system is brittle.
- **Ways around the import ban.** The test detects a plain import of `introai.logic.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. How many questions does the system ask for various faults, and how many observations does forward chaining need?
2. How do the diagnoses and explanations differ for the same symptoms with other answers?
3. What happens when one sensor is wrong?
4. Your turn: a new fault, and a conversation with the system in the terminal.

## Review questions

1. Why does backward chaining ask fewer questions than forward chaining needs observations? When is forward chaining better?
2. Why remember the answers, when the user would answer the same anyway?
3. A goal that is already being proved higher up in the chain fails. Why does that not break completeness for Horn rules?
4. The system of experiment 3 is as certain of the wrong diagnosis as of the right one. What would it need to be able to do for that to change?
5. MYCIN was fully operational, and still it was not used routinely with patients. What reasons, besides the quality of its answers, can decide that?

## If you get stuck

<details>
<summary>Hint 1: an inner function</summary>

The easiest way is an inner function `prove(fact, chain)` inside `backward_chain`, which sees `rules`, `ask` and a dict `answers` of answers. `backward_chain` then returns `prove(goal, [])`.

</details>

<details>
<summary>Hint 2: observations</summary>

The set `concluded = {rule.conclusion for rule in rules}`. A fact outside that set is an observation: if it is not in `answers`, store `answers[fact] = ask(fact, chain)`; then return `Proof(fact)` or `None`.

</details>

<details>
<summary>Hint 3: a rule with several premises</summary>

A loop `for premise in rule.premises:` with `break` when `prove(premise, chain + [fact])` returns `None`. A `for … else` runs the `else` only when the loop was not broken, that is when all premises succeeded.

</details>

## Key takeaways

- Backward chaining starts from a goal and works down to observations; it is a depth-first search of an AND-OR tree.
- The system asks only about the observations needed on the path explored, remembers the answers and breaks cycles.
- The proof gives the "how?" explanation, and the chain of goals the "why?" explanation.
- An expert system is rules, inference and a dialog; MYCIN showed the strength of this approach in the 1970s.
- The symbolic approach is brittle, costly to build and cannot express uncertainty. Modules 6 and 7 answer these limits.

## What next

- After your own attempt, compare with the solution and answers in [solutions/05_knowledge_and_logic/03_backward_chaining/](../../../solutions/05_knowledge_and_logic/03_backward_chaining/).
- This is the last core lesson of module 5. The optional lessons are [5.4 Resolution](../04_resolution/README.md) and [5.5 Introduction to first-order logic](../05_first_order_logic/README.md).
- [Module 6](../../06_uncertainty/README.md) returns to the same faults of the robot, this time with probabilities instead of certainty.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 7.5.4 (forward and backward chaining).
- E. H. Shortliffe, *Computer-Based Medical Consultations: MYCIN*, Elsevier, 1976.
- B. G. Buchanan, E. H. Shortliffe (eds.), *Rule-Based Expert Systems: The MYCIN Experiments of the Stanford Heuristic Programming Project*, Addison-Wesley, 1984.
