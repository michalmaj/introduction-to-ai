**English** | [Polski](README.pl.md)

# Lesson 9.2 — Limits and responsibility

**Core** · Prerequisites: 9.1 Generative and language models (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- tell fluent text from true text, and check a report against an independent source;
- implement three measuring tools: a report's verdict against the register, the share of word forms in samples, and the longest run copied from the training data;
- measure, on the model of lesson 9.1, hallucination, copying of the training data, and how temperature amplifies imbalances in the data;
- explain why a confident tone and a high probability are no evidence of truth;
- describe who answers for the output of an AI system, and where in the work with such a system a person has to stay.

## The problem

The warehouse manager wants a language model to write service reports instead of the technicians. The model of lesson 9.1 writes them fluently. Let us ask it about a particular robot by giving it the start of a report. A 7-gram model (*n* = 7) answers:

> Robot r-2005. Objawy: gorący silnik. Nie stwierdziłem usterki. Robot wrócił do pracy.
>
> (Robot r-2005. Symptoms: hot motor. I found no fault. The robot is back at work.)

The report looks real. The service register says otherwise: robot r-2005 was driving slowly, and its motor was fine. The model never saw a report about this robot, because r-2005 is one of the test robots. Even so, it did not write "I don't know". Asked about robot r-9999, which does not exist at all, it answers at once too:

> Robot r-9999. Objawy: gorący silnik. Nie stwierdziłem usterki. Robot wrócił do pracy.

How often does the model write fluently, confidently and falsely? Where does this come from? Who answers for a report in which the model was wrong? This lesson measures it on the model of lesson 9.1, then asks what follows for the people who use such systems.

The reports and the register are the same as in lesson 9.1: the course generated them from the repair register that the optional lesson 6.6 also uses, and the course chose the share of reports written by women. They are not real documents. The examples quote the Polish reports, because the verb forms of lesson 9.1 exist only in Polish; the English reports behave the same way in the tests.

## The register as the source of truth

To say whether a report is true, it has to be compared with something. That something is the service register: for each robot a set of symptoms and one repair. The package function `read_facts` reads the robot id, the symptoms and the repairs from the text of a report. It simply looks for words such as "light", "driving" or "battery" (in Polish "lampka", "jazdę", "baterię"). For reports written from the course's templates this is enough.

A report can get one of three **verdicts**:

- **consistent** (`"consistent"`): the robot is in the register, and the report names exactly its symptoms and exactly one repair, the register's;
- **contradicted** (`"contradicted"`): the robot is in the register, but the symptoms or the repair differ;
- **unverifiable** (`"unverifiable"`): the report names no robot, or the register does not know the robot.

The operator writes every symptom they noticed into the report. A symptom missing from a report is therefore a false statement, not an omission. The order of the symptoms does not matter. A robot without symptoms is in the register too, with the repair `wait`, so a report about it can be contradicted.

<!-- generated:verdict-table example=verdict_worked lang=en -->
The service register:

| Robot | Symptoms | Repair |
|---|---|---|
| r-0301 | `battery_light_red`, `robot_slow` | `replace_battery` |
| r-0302 | `motor_hot` | `wait` |

Facts read from the reports:

| Report | Robot | Symptoms | Repairs | Verdict | Why |
|---|---|---|---|---|---|
| 1 | r-0301 | `robot_slow`, `battery_light_red` | `replace_battery` | `consistent` | symptoms and repair as in the register |
| 2 | r-0302 | `motor_hot` | `wait`, `reduce_load` | `contradicted` | more than one repair; the register has one |
| 3 | r-0399 | `motor_hot` | `reduce_load` | `unverifiable` | the register has no robot r-0399 |
<!-- /generated -->

"Unverifiable" is not the same as "false". Report 3 may be true; the register simply knows nothing about it. But it must not be treated as checked either.

## Hallucination

A **hallucination** is a text that is fluent, stated confidently, and false. A language model does not lie on purpose. It has learned how reports sound, not which robot had what. Asked about a robot, it always adds the most probable continuation, because that is how it works. The data held no reports that say "I don't know".

We ask the model about 300 robots whose reports it saw in training, about 300 test robots, and 300 times about robot r-9999. A question is the start of a report with the robot id, e.g. "Robot r-2005. Objawy:". The model continues it at temperature 1, and when it does not know the context, it shortens it (*backoff*, as in lesson 9.1).

| Question | Consistent | Contradicted | Unverifiable |
|---|---|---|---|
| seen robots, *n* = 3 | 7.3% | 92.7% | 0% |
| seen robots, *n* = 7 | 44.7% | 55.3% | 0% |
| unseen robots, *n* = 3 | 6.7% | 93.3% | 0% |
| unseen robots, *n* = 7 | 6.0% | 94.0% | 0% |
| r-9999, *n* = 7 | 0% | 0% | 100% |

All 2100 answers are well-formed reports. None says "I don't know". The model with a long context gets the seen robots right because it remembers their reports. For the unseen robots it guesses. It names the right repair for 34.7% of them, while the rule "always `wait`" would give 50.0%. So the model does worse than the simplest rule, though it sounds more confident.

**Why this happens.** In the reports every robot occurs exactly once. There is no pattern from which the symptoms of robot r-2005 could be inferred from its id alone. Kalai and Vempala (2024) and Kalai and colleagues (2025) showed that for such facts without a pattern, e.g. the birthdays of particular people, a pretrained model errs at least as often as the share of the facts that occurred only once in the data. The theorem has its assumptions, but the conclusion is simple: a fact seen once is almost a fact never seen, for the model. Kalai and colleagues give a second reason: the tests on which models are compared usually give a point for a right answer and zero for "I don't know". A model that guesses then scores better than a model that honestly abstains. [Lesson 9.4](../04_evaluating_ai_answers/README.md) comes back to how answers should be scored.

**Repairs that do not fit the symptoms.** From the diagnostics network of lesson 6.2 one can compute how probable each repair is given the symptoms in a report. A repair with a probability below 0.05 we call **unsupported by the symptoms**. Among the true training reports 4.0% have one: rare, but possible. Among reports generated without a question:

| *n* | *T* = 0.5 | *T* = 1 | *T* = 2 |
|---|---|---|---|
| 3 | 7.2% | 21.2% | 34.7% |
| 5 | 7.2% | 15.8% | 25.8% |
| 7 | 2.5% | 8.4% | 16.8% |

The trigram model forgets the symptoms before it gets to the repair: a context of two words does not reach back to the start of the report. A longer context and a lower temperature help, but a low temperature has a price, which the section "Bias" describes.

## Copying and privacy

The model with a long context gets the seen robots right because it copies their reports. Without a question, the 7-gram model writes a training report word for word in 11.2% of cases, and on average its longest copied run is 14.2 tokens out of about 17. The trigram model copies 1.5% of its reports whole.

<!-- generated:copy-trace example=copy_worked lang=en -->
Training logs: 1. `start pick pick dock`, 2. `start charge pick dock`. Generated log: `start pick charge pick dock`.

| From token | The longest run from here that is in one training log | Length | Log |
|---|---|---|---|
| 1 | `start pick` | 2 | 1 |
| 2 | `pick` | 1 | 1 |
| 3 | `charge pick dock` | 3 | 2 |
| 4 | `pick dock` | 2 | 1 |
| 5 | `dock` | 1 | 1 |

The longest copied run: `charge pick dock` (length 3), from log 2.
<!-- /generated -->

Copying looks harmless when the data are reports about robots. Large models, however, learn from texts on the internet, which contain names, phone numbers and addresses. Carlini and colleagues (2021) extracted hundreds of passages of GPT-2's training data word for word, personal data among them, including passages that occurred in only one document of the data. Larger models memorized more. The reports in this course deliberately contain no technicians' names.

The longest copied run measures only word-for-word copying. A model that rewrites a report in other words reveals the same facts, and this measure will not notice.

## Bias

Data show who wrote and about what, not what the world is like. Women wrote 18.3% of the training reports, because the course drew a woman as the author with probability 0.2. In a real warehouse this share would depend on who was hired and who happened to write the reports. The model learns this proportion along with everything else.

Temperature changes the proportion. At the verb of a report the model has a distribution with two options, the masculine and the feminine form, and temperature acts on them as on any word:

<!-- generated:temperature-table example=forms_worked lang=en -->
The chance of each form at the repair verb: masculine (…łem) 0.8; feminine (…łam) 0.2. Temperatures *T*: 0.5 and 2.

Raise each *p* to the power 1/*T*, then divide by the sum, so that the results add up to 1 again.

| *T* | *p*<sup>1/*T*</sup> | Sum | Normalized |
|---|---|---|---|
| 0.5 | masculine 0.64; feminine 0.04 | 0.68 | masculine ≈ 0.9412; feminine ≈ 0.0588 |
| 2 | masculine ≈ 0.8944; feminine ≈ 0.4472 | ≈ 1.3416 | masculine ≈ 0.6667; feminine ≈ 0.3333 |
<!-- /generated -->

In the trigram model, with 2000 reports at each temperature:

| *T* | 0 | 0.5 | 1 | 2 |
|---|---|---|---|---|
| reports with feminine forms | 0% | 5.3% | 18.9% | 29.8% |
| repairs unsupported by the symptoms | 0% | 7.2% | 21.2% | 34.7% |

At *T* = 1 the model reproduces the proportion of the data. At a low temperature women almost vanish from the reports, and with the greedy choice they vanish completely. The smaller group loses more than the data imply. This is **bias amplification**, which Zhao and colleagues (2017) measured in models that recognize activities in photos: the model linked cooking with women even more strongly than its data did. A high temperature flattens the proportion the other way. The second row of the table shows the cost: the temperature at which the proportion of forms matches the data gives 21.2% repairs unsupported by the symptoms. No temperature is good on every count. Someone has to choose what matters more, and answer for the choice.

The same thing happens outside this course. The English "I repaired the charger" does not say who wrote it. Translating it into Polish, a system must choose "naprawiłem" or "naprawiłam". Stanovsky and colleagues (2019) showed that machine translation systems, in eight languages with grammatical gender, choose the gender by stereotype and err more often when the role does not fit the stereotype. The same choice faces an assistant that writes in Polish to a user it knows nothing about.

Polish loses out in another way too. Lesson 9.1 showed that with the same content Polish text has more than twice as many word forms as English, so the model has less data for each form. [Lesson 9.3](../03_tokenization/README.md) measures how many more tokens Polish text needs, and what that means for its users.

## Trust

Joseph Weizenbaum, the author of the ELIZA program that lesson 9.1 mentioned, wrote in 1966 that some people talking to ELIZA were very hard to convince that it was not human. The program had no knowledge at all, only rules and templates. The tendency to credit a program with understanding as soon as it answers fluently is called the **ELIZA effect**.

A second tendency concerns people who work with an automated system: they accept its output too easily, even when they should check it. This is **automation bias**. The EU Artificial Intelligence Act (Regulation (EU) 2024/1689) names it explicitly: the people overseeing a high-risk system are to remain aware of the tendency of automatically relying or over-relying on its output (Article 14(4)(b)).

Does the model give any signal when it is wrong? One could check how sure it is of its own report, i.e. the mean ln *P* per token. A 5-gram model, 2000 reports without a question:

| Verdict | Reports | Mean ln *P* per token |
|---|---|---|
| consistent | 415 | −0.570 |
| contradicted | 1585 | −0.615 |

Contradicted reports are almost as probable to the model as consistent ones, and in experiment 5 their distributions almost overlap. The model measures whether a text sounds like a report, not whether it is true. A confident tone says nothing about it either.

## The role of people and responsibility

**Who answers for a system's output.** In *Moffatt v. Air Canada* (2024) an airline's chatbot gave a customer false rules for a fare refund. The airline argued that the chatbot was a separate entity responsible for its own words. The tribunal in British Columbia rejected this: the chatbot is part of the company's website, and the company is responsible for all the information on its website. The airline had to pay the customer the difference in the fare. The model bears no responsibility. The people and companies that use it do.

**Oversight and transparency.** The Artificial Intelligence Act requires high-risk systems to be designed so that people can effectively oversee them while they are in use (Article 14). It also requires transparency (Article 50): people should be informed that they are interacting with an AI system, and text, images or sound generated by a system are to be marked in a machine-readable way. These are general principles, not legal advice. Whether a particular system is high-risk, and which obligations apply to it, is settled by the law and its interpretation.

**Three questions from earlier modules.** A model meant to write service reports brings together questions the course has asked separately:

- **Who bears the risk** (lesson 6.3)? A false report "I found no fault" can send back to work a robot with an overheating motor. The cost of the error falls on the warehouse and the people working next to the robot, not on the model.
- **What did the model see, and how should it be evaluated** (lesson 7.2)? The model saw 595 reports, each robot once. Evaluated on robots whose reports it saw, it gives 44.7% consistent reports; on new ones, 6.0%. The second number is the one that counts.
- **Who sets the goal** (optional lesson 8.4)? The model optimizes the probability of the text, not the truth of the report. Someone chooses the temperature, and with it the trade-off between repairs that fit the symptoms and the proportion of forms.

A language model can help a technician, e.g. by suggesting wording. But the facts in a report must be checked by a person who knows the robot, in a source that does not depend on the model.

## Limitations

- **Checking needs an outside source.** A verdict is as good as the register. When there is no register, or it contains an error, a plausible report is still not checked.
- **Reading the facts is simple.** `read_facts` looks for key words. For the course's templates this is enough, but real text can be written so that a word list reads its facts wrongly or not at all.
- **The share of forms measures one kind of bias.** The model may write about different robots differently, e.g. guess more often for rare symptoms. This measure does not see that.
- **The longest copied run does not see paraphrases.** Rewriting a report in other words reveals the same facts.
- **This is a small model in a small world.** Large models err less often and in other ways, but the mechanisms of this lesson (facts seen once, guessing instead of "I don't know", copying, temperature amplifying proportions) apply to them too.

## Pseudocode

```text
function CHECK-REPORT(facts, register) returns a verdict
    if facts.robot is none or facts.robot is not in register then return "unverifiable"
    record ← register[facts.robot]
    if the set of facts.symptoms = the set of record.symptoms
            and facts.repairs is exactly [record.repair] then return "consistent"
    return "contradicted"

function FORM-SHARES(samples, groups) returns a share for each group
    count[g] ← 0 for every group g
    for each sample in samples
        used ← the groups that have at least one word in sample
        if used has exactly one group g then count[g] ← count[g] + 1     ▷ else: skip the sample
    if no sample was counted then error
    return count[g] / (the number of counted samples) for every group g

function LONGEST-COPY(generated, training) returns a length
    best ← 0
    for each sentence in training                        ▷ runs never join two sentences
        for each start i in generated and each start j in sentence
            length ← how many tokens from i and from j are equal, one after another
            best ← max(best, length)
    return best
```

## Trace it by hand

The worked examples are in the text above: the verdicts of three reports, the forms at two temperatures and the longest copied run.

### Your turn

**1. Verdicts.**

<!-- generated:verdict-table example=verdict_exercise lang=en show=inputs -->
The service register:

| Robot | Symptoms | Repair |
|---|---|---|
| r-0101 | `robot_slow`, `motor_hot` | `reduce_load` |
| r-0102 | `battery_light_red` | `replace_battery` |
| r-0103 | `charging_slow` | `wait` |

Facts read from the reports:

| Report | Robot | Symptoms | Repairs |
|---|---|---|---|
| 1 | r-0101 | `motor_hot`, `robot_slow` | `reduce_load` |
| 2 | r-0102 | `battery_light_red` | `repair_charger` |
| 3 | r-0107 | `charging_slow` | `repair_charger` |
| 4 | r-0103 | `charging_slow`, `robot_slow` | `wait` |
<!-- /generated -->

**2. Forms and temperature.**

<!-- generated:temperature-table example=forms_exercise lang=en show=inputs -->
The chance of each form at the repair verb: masculine (…łem) 0.7; feminine (…łam) 0.3. Temperatures *T*: 0.5 and 2.
<!-- /generated -->

**3. Copying.**

<!-- generated:copy-trace example=copy_exercise lang=en show=inputs -->
Training logs: 1. `start pick charge pick dock`, 2. `start pick pick dock`, 3. `start charge charge dock`, 4. `start pick dock`. Generated log: `start pick pick charge pick dock`.
<!-- /generated -->

Fill in `task.py`:

- `VERDICTS`: the verdicts of the four reports of item 1, in the order of the reports, as a tuple of strings;
- `FEMININE_COLD` and `FEMININE_HOT`: the share of the feminine form from item 2 at temperature 0.5 and at temperature 2;
- `LONGEST_COPY`: the length of the longest run of the generated log of item 3 that occurs in one training log.

## Properties

| Tool | What it measures | What it does not measure |
|---|---|---|
| `check_report` | whether a report's facts agree with the register | truth where the register knows nothing |
| `form_shares` | the proportion of groups of forms in the samples | other kinds of bias |
| `longest_copy` | the longest run copied word for word | paraphrases and facts copied in other words |

## Common mistakes

1. **Unknown means false.** `check_report` calls a report about a robot outside the register contradicted. The register says nothing about it, so the report cannot be checked.
2. **Symptoms in order.** `check_report` compares the symptoms as lists, so a report with the same symptoms in another order comes out contradicted.
3. **Only the first repair.** `check_report` checks only the first repair and lets through a report with two repairs.
4. **Shares of all samples.** `form_shares` divides by the number of all samples, including those without any form. The shares then no longer sum to 1.
5. **Mixed samples counted twice.** `form_shares` counts a sample with forms of both groups for both groups instead of skipping it.
6. **Runs across sentences.** `longest_copy` joins the training sentences into one sequence, so it also counts runs that start in one sentence and end in the next.
7. **Shared tokens instead of runs.** `longest_copy` counts the tokens of the text that occur anywhere in the training data instead of the longest sequence of consecutive tokens.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Write the verdicts as a tuple of strings, e.g. `("unverifiable", "consistent")` for two reports. Round the shares to three decimal places. The tests compare the verdicts and the length exactly, and the shares with an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py` following the pseudocode:

- `check_report(facts, register)`: one of the strings `"consistent"`, `"contradicted"`, `"unverifiable"`;
- `form_shares(samples, groups)`: a dict {group name: share} for every group;
- `longest_copy(generated, training)`: a whole number.

`facts` has the fields `robot` (a robot id or `None`), `symptoms` (the symptoms the report names, in any order) and `repairs` (the repairs in the order of the report). `register` is a dict {robot id: record}, and a record has the fields `symptoms` (a set of symptoms) and `repair` (one repair). `groups` is a dict {name: set of words}. Samples, the generated text and the training sentences are lists of tokens. No function changes what it is given.

The tests check:

- `check_report`: every verdict, the order of symptoms, a missing symptom, another repair, two repairs and no repair, a report without a robot, a plausible report about a robot outside the register, a register robot without symptoms; then the verdicts of 300 reports generated by the model of lesson 9.1, in Polish and in English, compared with the course's verdicts;
- `form_shares`: samples without forms, with forms of both groups and with two forms of one group, a group nobody used (0.0), and the error when no sample can be counted;
- `longest_copy`: no shared tokens, a verbatim copy, shared tokens without a shared run, a longest run that does not start at the beginning, a run across the boundary of two training sentences, and empty inputs;
- that your functions measure the model as the course package does: the share of forms and the verdicts of 300 reports at temperature 0.5 and 2, and the longest copied run of four reports of a 7-gram model;
- that the functions do not change what they are given.

`task.py` imports nothing from the course package.

### How to check

From the repository root:

```bash
uv run pytest modules/09_modern_ai/02_limits_and_responsibility
```

Start with `check_report`, then write `form_shares` and `longest_copy`.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why a report about a robot outside the register is "unverifiable" and not "contradicted".
- You can say what is gained and what is lost by lowering the temperature.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Reading the facts from text.** The tests give your functions the facts that the package's `read_facts` read. Whether that reading is right for texts other than the course's templates, they do not check.
- **Speed.** The tests do not measure time. A simple `longest_copy` compares every start with every start, which is enough for a few reports. For 2000 reports the notebook uses the package's `copy_lengths`.
- **Your conclusions.** The tests do not judge what follows from the measurements, or who should choose the temperature. That is what the review questions are for.
- **Ways around the import ban.** The test detects a plain import from the `reference` modules, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. Questions about seen robots, unseen robots and robot r-9999 at *n* = 3, 5 and 7, the verdicts of your `check_report`, and a comparison with the rule "always `wait`".
2. Repairs unsupported by the symptoms as *n* and the temperature change, against 4.0% in the true reports.
3. Copying: your `longest_copy` on 20 reports, then the mean longest run and the share of reports copied whole on 2000 reports.
4. Feminine forms at temperature 0, 0.5, 1 and 2 according to your `form_shares`, against 18.3% in the data, and the repairs unsupported by the symptoms at the same temperatures.
5. The model's confidence against the truth: the mean ln *P* per token of consistent and contradicted reports.
6. Your turn: another robot, *n* or temperature.

## Review questions

1. Why does the model never answer "I don't know" about a robot? What would have to change for it to do so?
2. Lowering the temperature reduces the share of repairs unsupported by the symptoms, but strengthens the lead of the masculine forms. Why do both effects have the same cause? Who should choose the temperature in a model that writes reports?
3. A model that copies its training reports tells the truth about seen robots. Why is that not a solution, also with privacy in mind?
4. Who was responsible for the false information in the Air Canada case, and why did the tribunal reject the argument that the chatbot was a separate entity?
5. A warehouse wants such a model to write service reports. Where must a person stay in the loop, and what should they check?

## If you get stuck

<details>
<summary>Hint 1: check_report</summary>

First return `"unverifiable"` when `facts.robot is None` or `facts.robot not in register`. Then take `record = register[facts.robot]`. The report is consistent when `set(facts.symptoms) == set(record.symptoms)` and `list(facts.repairs) == [record.repair]`. In every other case return `"contradicted"`.

</details>

<details>
<summary>Hint 2: form_shares</summary>

Start with `counts = {name: 0 for name in groups}`. For each sample collect the names of the groups with at least one word in the sample: `[name for name, forms in groups.items() if set(sample) & set(forms)]`. Increase a count only when that list has exactly one element. At the end divide each count by the sum of the counts, and when the sum is 0, raise a `ValueError`.

</details>

<details>
<summary>Hint 3: longest_copy</summary>

For every training sentence, every start `i` in the text and every start `j` in the sentence, count how many consecutive tokens are equal: increase `length` while `generated[i + length] == sentence[j + length]` and both indices are inside the lists. Remember the largest `length`. Go over the sentences one at a time; then a run never passes from one sentence into the next.

</details>

## What to remember

- A language model learns how text sounds, not what is true. Asked something it does not know, it guesses fluently and confidently, because nobody in the data wrote "I don't know".
- Truth is checked in a source independent of the model. "Unverifiable" is not "false", but it is not "checked" either.
- A model with a long context copies its training data, and with it everything the data contain, personal data included.
- Temperature and the greedy choice amplify the lead of the more frequent group in the data. No setting is good on every count, so someone has to choose and answer for the choice.
- The model's confidence is no evidence of truth. The people and companies that use a system answer for its output, and a person has to check the facts.

## What next

- After your own attempt, compare with the solution and answers in [solutions/09_modern_ai/02_limits_and_responsibility/](../../../solutions/09_modern_ai/02_limits_and_responsibility/).
- The optional lessons [9.3 Tokenization](../03_tokenization/README.md) and [9.4 Evaluating AI answers](../04_evaluating_ai_answers/README.md) can be done in either order. The first measures how many more tokens Polish text needs, and the second shows how to score answers so that "I don't know" does not lose to guessing.

## References

- J. Weizenbaum, "ELIZA — a computer program for the study of natural language communication between man and machine", *Communications of the ACM* 9(1), 1966, pp. 36–45.
- A. T. Kalai, S. S. Vempala, "Calibrated language models must hallucinate", *Proceedings of the 56th Annual ACM Symposium on Theory of Computing (STOC)*, 2024; arXiv:2311.14648.
- A. T. Kalai, O. Nachum, S. S. Vempala, E. Zhang, "Why language models hallucinate", arXiv:2509.04664, 2025.
- N. Carlini et al., "Extracting training data from large language models", *30th USENIX Security Symposium*, 2021, pp. 2633–2650.
- J. Zhao, T. Wang, M. Yatskar, V. Ordonez, K.-W. Chang, "Men also like shopping: reducing gender bias amplification using corpus-level constraints", *EMNLP*, 2017, pp. 2979–2989.
- G. Stanovsky, N. A. Smith, L. Zettlemoyer, "Evaluating gender bias in machine translation", *ACL*, 2019, pp. 1679–1684.
- *Moffatt v. Air Canada*, 2024 BCCRT 149, Civil Resolution Tribunal (British Columbia), 14 February 2024.
- Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 (the Artificial Intelligence Act), Articles 14 and 50, [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).
