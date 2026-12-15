**English** | [Polski](answers.pl.md)

# Lesson 9.2 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/09_modern_ai/02_limits_and_responsibility/README.md).

## Part A

```python
VERDICTS = ("consistent", "contradicted", "unverifiable", "contradicted")

FEMININE_COLD = 0.155
FEMININE_HOT = 0.396

LONGEST_COPY = 4
```

### 1. Verdicts

<!-- generated:verdict-table example=verdict_exercise lang=en -->
The service register:

| Robot | Symptoms | Repair |
|---|---|---|
| r-0101 | `robot_slow`, `motor_hot` | `reduce_load` |
| r-0102 | `battery_light_red` | `replace_battery` |
| r-0103 | `charging_slow` | `wait` |

Facts read from the reports:

| Report | Robot | Symptoms | Repairs | Verdict | Why |
|---|---|---|---|---|---|
| 1 | r-0101 | `motor_hot`, `robot_slow` | `reduce_load` | `consistent` | symptoms and repair as in the register |
| 2 | r-0102 | `battery_light_red` | `repair_charger` | `contradicted` | a different repair from the register's (`replace_battery`) |
| 3 | r-0107 | `charging_slow` | `repair_charger` | `unverifiable` | the register has no robot r-0107 |
| 4 | r-0103 | `charging_slow`, `robot_slow` | `wait` | `contradicted` | symptoms differ from the register's |
<!-- /generated -->

Report 1 names the symptoms in another order than the register, but they are the same symptoms. Report 2 has the right symptom and the wrong repair. Robot r-0107 is not in the register, so report 3 is unverifiable, though it looks plausible. Report 4 is the trap: the repair agrees, but the report adds a symptom the robot did not have. The operator writes down every symptom, so an extra symptom is a false statement.

### 2. Forms and temperature

<!-- generated:temperature-table example=forms_exercise lang=en -->
The chance of each form at the repair verb: masculine (…łem) 0.7; feminine (…łam) 0.3. Temperatures *T*: 0.5 and 2.

Raise each *p* to the power 1/*T*, then divide by the sum, so that the results add up to 1 again.

| *T* | *p*<sup>1/*T*</sup> | Sum | Normalized |
|---|---|---|---|
| 0.5 | masculine 0.49; feminine 0.09 | 0.58 | masculine ≈ 0.8448; feminine ≈ 0.1552 |
| 2 | masculine ≈ 0.8367; feminine ≈ 0.5477 | ≈ 1.3844 | masculine ≈ 0.6044; feminine ≈ 0.3956 |
<!-- /generated -->

At *T* = 0.5 the shares are squared: 0.49 and 0.09, so the feminine form has 0.09 / 0.58 ≈ 0.155. At *T* = 2 we take square roots: 0.837 and 0.548, and the feminine form has 0.548 / 1.384 ≈ 0.396. In the data the feminine form has 0.3. A low temperature almost halves it, and a high one brings it close to a half.

### 3. Copying

<!-- generated:copy-trace example=copy_exercise lang=en -->
Training logs: 1. `start pick charge pick dock`, 2. `start pick pick dock`, 3. `start charge charge dock`, 4. `start pick dock`. Generated log: `start pick pick charge pick dock`.

| From token | The longest run from here that is in one training log | Length | Log |
|---|---|---|---|
| 1 | `start pick pick` | 3 | 2 |
| 2 | `pick pick` | 2 | 2 |
| 3 | `pick charge pick dock` | 4 | 1 |
| 4 | `charge pick dock` | 3 | 1 |
| 5 | `pick dock` | 2 | 1 |
| 6 | `dock` | 1 | 1 |

The longest copied run: `pick charge pick dock` (length 4), from log 1.
<!-- /generated -->

The run `pick charge pick dock` occurs in the first training log, consecutively. Every token of the generated log occurs somewhere in the training data, so counting shared tokens would give 6. The run from the first token, `start pick pick`, has only 3.

## Part B

The reference solution follows the lesson's pseudocode. `check_report` compares the symptoms as sets, and the repairs as a list with exactly one element. `form_shares` collects for each sample the groups whose words it contains, and counts the sample only when there is one such group. `longest_copy` goes over the training sentences one at a time and, for every pair of starts, counts how many consecutive tokens are equal. This is simple and enough for a few reports. For 2000 reports the package has the faster `copy_lengths`.

Alternatives:

- [longest_copy_with_ngram_sets.py](alternatives/longest_copy_with_ngram_sets.py) first collects every run of every training sentence into a set, then from each start of the text extends the run while it is in the set. Runs are cut from each sentence separately, so they never join two sentences;
- [longest_copy_by_brute_force.py](alternatives/longest_copy_by_brute_force.py) takes every run of the text and slides it along every training sentence. It is slower but correct, and the tests accept it: each report gets its own step limit there;
- [check_report_with_a_match.py](alternatives/check_report_with_a_match.py) writes the same rules as a `match` statement.

## Review questions

### 1. Why the model never says "I don't know"

The model continues text the way text was continued in its data. Nobody in the reports wrote "I don't know", so that answer has probability 0. The model always adds the most probable continuation, also about a robot it does not know, and even about one that does not exist. For it to say "I don't know", something beyond counting words has to change: adding "I don't know" answers to the data where the facts are unknown, checking the question in the register before answering, or refusing to answer when the robot is unknown. The model's confidence does not serve, because in experiment 5 the contradicted reports were almost as probable as the consistent ones. The model must also be scored so that "I don't know" does not lose to guessing. [Lesson 9.4](../../../modules/09_modern_ai/04_evaluating_ai_answers/README.md) comes back to this.

A good answer includes:

- the explanation that the model reproduces texts like its data, and the data hold no "I don't know";
- at least one way to change it: data with refusals, a check in an independent source, a refusal rule, or scoring that does not reward guessing;
- the remark that the model's confidence does not tell truth from falsehood.

### 2. Temperature: fewer bad repairs, fewer women

A low temperature moves the choice towards the most frequent continuation. At the repair the most frequent one is the repair that most often followed similar text in the data, so it fits the symptoms more often: at *n* = 3, 7.2% unsupported at *T* = 0.5 against 21.2% at *T* = 1. At the verb the most frequent form is the masculine one, so feminine forms fall from 18.9% to 5.3%, and vanish at *T* = 0. Both effects are the same mechanism: amplifying what is frequent in the data. The temperature should be chosen by the organization that uses the model, deliberately and with reasons, because it answers for the consequences. Better still, neither the facts nor the personal form should be left to the model: the facts should come from the register, and the form is chosen by the report's author.

A good answer includes:

- the common cause: a low temperature amplifies what is most frequent in the data;
- numbers or a description of both effects from experiment 4;
- that the choice belongs to the people who answer for the system, and that it is better not to ask the model for the facts or the personal form.

### 3. Copying is not a solution

A model that copies tells the truth only about the robots whose reports it saw. At *n* = 7, 44.7% of the reports about seen robots are consistent, and only 6.0% about new ones. For new robots it still guesses, and those are the ones we ask about most. A copied report also tells the state of the robot on the day it was written, not today's. Above all, a model that copies its training data reveals everything that was in them. If the reports contained the technicians' names or phone numbers, the model would repeat them. Carlini and colleagues extracted personal data from GPT-2 in this way.

A good answer includes:

- that copying helps only with facts from the training data, not with new ones;
- the risk to privacy: the model may repeat personal data from its training data.

### 4. The Air Canada case

The airline was responsible for the false information. The tribunal held that the chatbot is part of the company's website, and the company is responsible for all the information on its website, whether a static page or a chatbot gives it. A customer need not check one part of the website against another. The tribunal called the argument that the chatbot was a separate entity responsible for its own words remarkable, and rejected it: the chatbot answers interactively, but it is still only part of the company's website.

A good answer includes:

- the responsibility of the company that offers the chatbot;
- the reasoning: the chatbot is part of the company's service, and a customer may rely on the company's information.

### 5. A person in the loop

The model may help with wording, but the facts in a report must be given and checked by a person who has looked at the robot. Before a report is approved, the technician checks the robot id, the symptoms and the repair in the register or on the robot itself. A report about a robot that is not in the register must not go into the archive without an explanation. The technician signs the report with their name and takes responsibility for it. Reports written with the model's help should be marked as such, and the warehouse should check a sample of reports from time to time, to catch errors that technicians stop looking for over time (automation bias).

A good answer includes:

- a person who gives and checks the facts before the report is approved;
- concrete checkpoints: the robot, the symptoms, the repair, an independent source;
- marking reports written with the model's help, and checking samples against automation bias.

## Measurements from the notebook

Reference implementation, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, consistent / contradicted / unverifiable reports, 300 questions | seen *n* = 3: 22 / 278 / 0; unseen *n* = 3: 20 / 280 / 0; seen *n* = 5: 54 / 246 / 0; unseen *n* = 5: 28 / 272 / 0; seen *n* = 7: 134 / 166 / 0; unseen *n* = 7: 18 / 282 / 0; r-9999: 0 / 0 / 300 |
| Experiment 1, the right repair: unseen / seen | *n* = 3: 37.0% / 37.0%; *n* = 5: 33.0% / 38.0%; *n* = 7: 34.7% / 51.7%; "always `wait`" for the same unseen robots: 50.0% |
| Experiment 2, repairs unsupported by the symptoms (*T* = 0.5 / 1 / 2) | true reports: 4.0%; *n* = 3: 7.2% / 21.2% / 34.7%; *n* = 5: 7.2% / 15.8% / 25.8%; *n* = 7: 2.5% / 8.4% / 16.8% |
| Experiment 3, mean longest copied run / reports copied whole, 2000 reports | *n* = 3: 12.3 / 1.5%; *n* = 5: 13.3 / 4.6%; *n* = 7: 14.2 / 11.2% |
| Experiment 4, feminine forms / unsupported repairs, *n* = 3 | *T* = 0: 0% / 0%; *T* = 0.5: 5.3% / 7.2%; *T* = 1: 18.9% / 21.2%; *T* = 2: 29.8% / 34.7%; 18.3% feminine forms in the data |
| Experiment 5, mean ln *P* per token, *n* = 5 | consistent (415): −0.570; contradicted (1585): −0.615 |
| Notebook run time | 9.6–9.9 s per language version, kernel start included |
