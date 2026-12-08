**English** | [Polski](README.pl.md)

# Lesson 6.6 — Naive Bayes classifier

**Optional** · Prerequisites: 6.3 Decisions under uncertainty (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe classification as inference: choosing a label from P(label | symptoms);
- explain the assumption of the naive Bayes classifier and what it leaves out;
- learn a classifier from data by counting, with Laplace smoothing;
- compute the distribution of labels with logarithms, so that hundreds of symptoms do not give zeros;
- compare the classifier with a rule that always chooses the most common label, and tell the most likely label from the best decision;
- implement learning and classification with naive Bayes.

## The problem

In lesson 6.2 the diagnostics network was ready: someone had drawn the dependencies and filled in all the tables. In a real warehouse it is more often different. The service keeps a repair log: for each robot it recorded the symptoms and which repair turned out to be the right one. Nobody knows the network's tables, but there are thousands of robots in the log. Can such data teach us to suggest a repair?

In this lesson the log has 2000 robots for learning and 1000 others for checking. Each robot has four symptoms (a red light, slow charging, slow driving, a hot motor) and a label: the right repair of lesson 6.3. The label is `wait` when the robot is healthy, the repair of its only fault when it has one, or `full_service` when it has two or more. The data were drawn once from the diagnostics network and saved in `data/robots/`. This lets us compare the classifier with the true network.

## Intuition

Count how often each repair was the right one: `wait` in 84% of cases, `reduce_load` in 9%, `replace_battery` in 4.5%, and so on. These are the prior probabilities of the labels. Then count how often the red light was on for each label. With `replace_battery` this happens often, with `wait` rarely. A new robot has a red light? Bayes' rule from lesson 6.1 says how to combine how common a label is with how well it fits the symptom.

With several symptoms, the naive classifier multiplies these fits as if the symptoms were independent of each other. They usually are not, and yet the classifier often chooses a good label.

## Classification as inference

The label *L* is unknown and the symptoms *s*<sub>1</sub>, …, *s*<sub>*k*</sub> are known. The classifier chooses the label with the highest probability given the symptoms. By Bayes' rule

$$P(L \mid s_1, \dots, s_k) \propto P(L) \cdot P(s_1, \dots, s_k \mid L).$$

The sign ∝ means "proportional to": at the end we normalize, as in lesson 6.1.

## The naive Bayes assumption

The full table P(*s*<sub>1</sub>, …, *s*<sub>*k*</sub> | *L*) has 2<sup>*k*</sup> rows for each label. With four symptoms that is 16 rows, with 40 symptoms over a trillion, and each row would need data. The **naive Bayes classifier** assumes that the symptoms are independent given the label:

$$P(s_1, \dots, s_k \mid L) = \prod_{i=1}^{k} P(s_i \mid L).$$

Then *k* numbers per label are enough. As a Bayesian network it is the label with an edge to each symptom and no edges between the symptoms:

```mermaid
flowchart TD
    L["label (repair)"] --> A["battery_light_red"]
    L --> B["charging_slow"]
    L --> C["robot_slow"]
    L --> D["motor_hot"]
```

In the diagnostics network of lesson 6.2 this assumption is false. A power fault causes both the red light and the slow driving, and it does not always occur, even with a worn battery. With the label `replace_battery` the light and the slow driving are therefore not independent: both depend on whether a power fault occurred. On top of that, the label `full_service` lumps different pairs of faults together. Experiment 3 checks what this simplification costs, and separates it from the effects of too few examples.

## Learning by counting

From *n* robots, of which *n*<sub>*L*</sub> have the label *L*:

$$P(L) = \frac{n_L}{n}, \qquad P(s \mid L) = \frac{n_{L,s} + \alpha}{n_L + 2\alpha},$$

where *n*<sub>*L*,*s*</sub> is the number of robots with the label *L* that had the symptom *s*. A symptom has two values, so the denominator has 2α. P(no symptom | *L*) = 1 − P(*s* | *L*).

Without α (that is with α = 0), a symptom that never occurred with the label *L* has P(*s* | *L*) = 0. One such symptom in a new robot then rules out the label *L* completely, whatever the other symptoms, although it is only chance in a small sample. **Laplace smoothing** with α = 1 adds to each count one imaginary robot with the symptom and one without it. A probability is then never 0 or 1, and with many robots α changes almost nothing.

## Logarithms

With many symptoms the product of probabilities quickly gets very small. The product of 600 factors of 0.2 is about 10<sup>−420</sup>, and the smallest positive number a `float` can hold is about 5 · 10<sup>−324</sup>, so the result becomes zero. When that happens for every label, normalizing divides 0 by 0. So instead of multiplying we add logarithms:

$$\text{score}(L) = \log P(L) + \sum_i \log P(s_i \mid L),$$

where for an absent symptom we take log(1 − P(*s*<sub>*i*</sub> | *L*)). To get back to probabilities we subtract the largest score, take exp and normalize. Subtracting a constant does not change the proportions, and the largest score becomes zero, so exp does not give zero for every label. A factor of 0 (possible with α = 0) has no logarithm: that label is impossible and gets probability 0. When every label is impossible, the classifier has no answer.

### Pseudocode

```
function TRAIN(examples, α):
    for each label L in the order of first appearance:
        P(L) ← (number of examples with L) / (number of examples)
        for each symptom s:
            P(s | L) ← (number of examples with L and s = T + α) / (number of examples with L + 2α)
    return P(·), P(· | ·)

function CLASS-POSTERIOR(P(·), P(· | ·), symptoms):
    for each label L:
        factors ← [P(L)] + [P(s | L) when s = T, or 1 − P(s | L) when s = F]
        score[L] ← −∞ if some factor is 0, otherwise the sum of the logarithms of the factors
    m ← the largest score
    if m = −∞: raise an error (every label is impossible)
    return exp(score[L] − m) normalized over the labels

function CLASSIFY(P(·), P(· | ·), symptoms):
    return the label with the highest probability from CLASS-POSTERIOR (the first one on a tie)
```

Learning is one pass over the data. Classifying one robot costs O(*c* · *k*) operations for *c* labels and *k* symptoms.

## Accuracy and the base rate

**Accuracy** is the share of test robots the classifier gives the right label. On our data naive Bayes is right for 90.6% of the robots. That sounds good, but the rule "always wait", which computes nothing, is right for 84.5%, because that many robots are healthy. So accuracy has to be compared with the most common label, and the rare labels checked separately. Of the 155 broken robots the classifier recognizes 46.5%. Most often it mistakes an overloaded motor for no fault. An overload often shows only one of its two symptoms, slow driving or a hot motor, and one symptom does not outweigh the fact that healthy robots are far more common (experiment 1).

## The label and the decision

The classifier answers the question "what is wrong with this robot?". The service needs an answer to another question: "what should we do with it?". As in lesson 6.3, the best repair is the one with the highest expected utility, not the repair of the most likely fault. The distribution P(label | symptoms) from the classifier is enough to compute it. On the test robots, repairing by the most likely label loses 18.4 minutes per robot on average, and the repair with the highest expected utility only 9.2 minutes, the same as with the true distribution from the network (experiment 4). The cheap repair, reducing the load, pays off even when an overload is not the most likely.

## Limitations

- **The independence assumption.** When symptoms depend on each other, the classifier counts the same evidence several times, and its probabilities can be overconfident. The choice of label breaks down less often than the probabilities themselves: in experiment 3 the classifier with exact numbers from the network chooses a different label than the network for only 1.3% of the test robots.
- **The data.** Our robots were drawn from a model, so the data are clean. In a real log symptoms are sometimes recorded wrongly or not known, and the label "the right repair" is itself someone's judgement.
- **Rare labels.** `repair_charger` and `full_service` have only 33 and 11 robots in the training data, so their probabilities are estimated from few examples. On the test robots the classifier never chooses `repair_charger`, and chooses `full_service` 7 times in 1000 (experiment 1). Too few examples also cause most of the differences from the true network in experiment 3: with exact numbers 15 of those 24 differences disappear.
- **The same distribution.** The classifier assumes that new robots are like those in the log. When the fleet or the way of working changes, it has to be trained again.

If you work with text: naive Bayes is the classic spam filter. The symptoms are the words of a message, and the labels "spam" and "not spam". There are thousands of words, so logarithms and smoothing are essential there.

## Trace it by hand

### Worked example: eight robots

Eight robots with two symptoms: `light` (a red light) and `slow` (slow driving). We classify two new robots:

<!-- generated:nb-table example=nb_worked lang=en -->
Training robots:

| Robot | `light` | `slow` | Label |
|---|---|---|---|
| 1 | T | T | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | F | `wait` |
| 6 | F | T | `reduce_load` |
| 7 | F | F | `wait` |
| 8 | F | F | `wait` |

New robots: (`light` = T, `slow` = T) and (`light` = T, `slow` = F).

Laplace smoothing with α = 1: P(symptom | label) = (robots with the symptom + 1) / (robots with the label + 2).

| Label | Robots | P(label) | with `light` | P(`light` \| label) | with `slow` | P(`slow` \| label) |
|---|---|---|---|---|---|---|
| `replace_battery` | 2 | 0.25 | 2 | (2 + 1) / (2 + 2) = 0.75 | 1 | (1 + 1) / (2 + 2) = 0.5 |
| `reduce_load` | 2 | 0.25 | 0 | (0 + 1) / (2 + 2) = 0.25 | 2 | (2 + 1) / (2 + 2) = 0.75 |
| `wait` | 4 | 0.5 | 0 | (0 + 1) / (4 + 2) ≈ 0.1667 | 0 | (0 + 1) / (4 + 2) ≈ 0.1667 |

**New robot 1:** `light` = T, `slow` = T.

| Label | P(label) · symptom factors | Product | P(label \| symptoms) |
|---|---|---|---|
| `replace_battery` | 0.25 · 0.75 · 0.5 | ≈ 0.0938 | ≈ 0.607 |
| `reduce_load` | 0.25 · 0.25 · 0.75 | ≈ 0.0469 | ≈ 0.303 |
| `wait` | 0.5 · 0.1667 · 0.1667 | ≈ 0.0139 | ≈ 0.09 |
| Sum | | ≈ 0.1545 | 1 |

The most likely label: `replace_battery`, P ≈ 0.607.

**New robot 2:** `light` = T, `slow` = F. An absent symptom contributes 1 − P(symptom | label).

| Label | P(label) · symptom factors | Product | P(label \| symptoms) |
|---|---|---|---|
| `replace_battery` | 0.25 · 0.75 · (1 − 0.5) | ≈ 0.0938 | ≈ 0.524 |
| `reduce_load` | 0.25 · 0.25 · (1 − 0.75) | ≈ 0.0156 | ≈ 0.087 |
| `wait` | 0.5 · 0.1667 · (1 − 0.1667) | ≈ 0.0694 | ≈ 0.388 |
| Sum | | ≈ 0.1788 | 1 |

The most likely label: `replace_battery`, P ≈ 0.524.
<!-- /generated -->

The first new robot has both symptoms. Replacing the battery wins, because the light is common with it and rare with the other labels. The second robot has the light but drives normally. The absence of slow driving strongly raises the chance of `wait`, because healthy robots rarely drive slowly, and lowers the chance of `reduce_load`. With a battery replacement slow driving happens in half of the cases, so its absence changes nothing there. Replacing the battery still wins, but now with probability 0.524 instead of 0.607.

### Your turn

Ten robots with the symptoms `light` (a red light) and `hot` (a hot motor). Train the classifier with smoothing α = 1:

<!-- generated:nb-table example=nb_exercise lang=en show=inputs -->
Training robots:

| Robot | `light` | `hot` | Label |
|---|---|---|---|
| 1 | T | F | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | T | `reduce_load` |
| 6 | F | F | `wait` |
| 7 | T | T | `replace_battery` |
| 8 | F | F | `wait` |
| 9 | F | T | `reduce_load` |
| 10 | F | T | `wait` |

New robots: (`light` = T, `hot` = T) and (`light` = F, `hot` = T).
<!-- /generated -->

Fill in `task.py`:

- `PRIOR_WAIT`: P(`wait`);
- `P_LIGHT_GIVEN_BATTERY`: P(`light` | `replace_battery`);
- `P_HOT_GIVEN_WAIT`: P(`hot` | `wait`);
- `FIRST` and `SECOND`: the most likely labels of the first and the second new robot.

## Properties

| | Naive Bayes classifier |
|---|---|
| Model | P(*L*) and P(*s* \| *L*) for each label and symptom: *c* · (*k* + 1) numbers |
| Learning | counting, one pass over the data |
| Classification | O(*c* · *k*) operations per robot |
| Smoothing | α > 0: no probability is 0 or 1 |
| Logarithms | necessary with many symptoms, they do not change the result |
| Tie | the label that comes first in the order of first appearance wins |
| Assumption | symptoms independent given the label; usually false, and the choice of label often good anyway |

## Common mistakes

1. **No smoothing.** `train` computes plain shares and leaves out α. A symptom that never occurred with a label then rules it out completely.
2. **Smoothing only on top.** `train` adds α on top and only α below. A symptom has two values, so the denominator needs 2α, otherwise P(*s* | *L*) and P(no *s* | *L*) do not sum to 1.
3. **Absent symptoms ignored.** `class_posterior` multiplies only the factors of the symptoms that are present. An absent symptom says something too: it contributes 1 − P(*s* | *L*).
4. **Forgetting the prior.** `class_posterior` leaves out P(*L*). Rare labels are then chosen as readily as common ones.
5. **Plain products.** `class_posterior` multiplies the probabilities without logarithms. With hundreds of symptoms every product becomes zero.
6. **The last of equal labels.** `classify` compares with `>=`, so on a tie the last of the equal labels wins instead of the first.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round the probabilities to three decimal places, and write the labels as strings, e.g. `"wait"`. The tests accept an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `train(examples, alpha=1.0)`: the pair (`priors`, `likelihoods`). `priors` is a dict {label: P(label)} with the labels in the order of first appearance, and `likelihoods` a dict {label: {symptom: P(symptom = T | label)}} with smoothing. With no examples the function raises a `ValueError`;
- `class_posterior(priors, likelihoods, symptoms)`: a dict {label: P(label | symptoms)}, computed with logarithms. A label with a factor of 0 has probability 0, and when every label is impossible the function raises a `ValueError`;
- `classify(priors, likelihoods, symptoms)`: the label with the highest probability, on a tie the first in `priors`.

An example is a pair (symptoms, label): the symptoms are a dict {symptom: `True` or `False`}, and the label is a string. All examples have the same symptoms. No function changes its arguments.

The tests check:

- `train` on thirteen robots with α = 1, 2 and 0, on nine of them and on data with one label, including the order of the labels;
- that smoothing gives a symptom that never or always occurred a probability other than 0 and 1, and that `train` with no examples raises an error;
- `class_posterior` on examples, including only absent symptoms and a symptom equally likely for every label;
- `class_posterior` with 600 symptoms, where plain products give zeros;
- `class_posterior` with α = 0: labels ruled out by one symptom, and an error when all are ruled out;
- `classify` on examples, and a tie in both orders of the labels;
- the whole classifier on the robot data: your `train` on 2000 robots and your `classify` on 1000 test robots, robot by robot, compared with the reference;
- that the functions do not change their arguments.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/06_naive_bayes
```

Start with `train`, then write `class_posterior`, and finally `classify`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why an accuracy of 90% does not have to mean a good classifier.
- You can explain why the repair with the highest expected utility loses fewer minutes than the repair of the most likely fault.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How you count.** Counts in dicts, `collections.Counter` and normalizing by log-sum-exp give the same result. The tests accept them all.
- **"Almost equal" ties.** The tie tests use labels with identical numbers. On the robot data no combination of symptoms gives two labels almost equally likely, so every correct version chooses the same.
- **Whether the data are good.** The data come from a model. Whether a classifier trained on a real repair log would be as good, the tests cannot tell.
- **Understanding.** Passing tests do not prove that you can explain how a label differs from a decision.
- **Getting around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. Accuracy against the rule "always wait", accuracy on broken robots, and the confusion table.
2. A learning curve with and without smoothing.
3. Naive Bayes and the true network: what the independence assumption costs.
4. The most likely label and the repair with the highest expected utility: minutes lost per robot.
5. Your turn: fewer symptoms or another α.

## Review questions

1. Classifier A has an accuracy of 90%, and the rule "always wait" 84.5%. Classifier B has an accuracy of 86%, but recognizes 80% of the broken robots. Which is better for the service? What does it depend on?
2. Why, with α = 0 and few robots, does the classifier often have no answer? What happens to this problem as more robots come in?
3. The symptoms `light` and `slow` have a common cause: a power fault. What does the naive classifier do with these two symptoms, and what does the true network do? When does that lead to a different label?
4. Why does subtracting the largest score before exp not change the distribution of labels? What would happen without it with 600 symptoms?
5. A classifier trained on the log of one warehouse is moved to another, where the robots carry heavier loads. What can go wrong? Who should check that before it is put to use?

## If you get stuck

<details>
<summary>Hint 1: train</summary>

Go once over the examples. In a dict `counts` count the robots with each label, and in a dict `true_counts[label][symptom]` the robots with that label whose symptom is `True`. Add a new label at its first appearance, and a plain dict keeps the order. At the end compute `counts[label] / len(examples)` and `(true_counts[label][s] + alpha) / (counts[label] + 2 * alpha)`.

</details>

<details>
<summary>Hint 2: class_posterior</summary>

For each label collect the factors: `prior`, and `p` or `1 - p` for each symptom. If a factor is 0, the label's score is `-math.inf`, otherwise the sum of `math.log` of the factors. Take `top = max(scores)`. If `top == -math.inf`, raise a `ValueError`. Compute `math.exp(score - top)` for each label and divide by the sum.

</details>

<details>
<summary>Hint 3: classify</summary>

Compute the distribution with `class_posterior`. Go over the labels in the order of `priors` and change your choice only when a probability is strictly larger.

</details>

## Key takeaways

- Classification is inference: P(*L* | symptoms) ∝ P(*L*) · P(symptoms | *L*).
- Naive Bayes assumes the symptoms independent given the label. The assumption is often false, but the choice of label is often good anyway.
- Learning is counting. Laplace smoothing protects against zeros from a small sample, and logarithms against underflow with many symptoms.
- Accuracy must be compared with the most common label and checked separately on the rare labels.
- The most likely label is not the same as the best decision. The classifier's distribution is enough to compute the best decision.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/06_uncertainty/06_naive_bayes/](../../../solutions/06_uncertainty/06_naive_bayes/).
- This is the last lesson of module 6. [Module 7](../../07_machine_learning/README.md) starts with learning from data and the kNN method. It comes back to robots drawn from the same network, but described by four measurements instead of yes-or-no symptoms.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 12.6 (naive Bayes models, text classification) and 20.2.2 (learning naive Bayes models).
- T. M. Mitchell, *Machine Learning*, McGraw-Hill, 1997, chapter 6 (Bayesian learning, the naive Bayes classifier).
- P. Domingos, M. Pazzani, "On the optimality of the simple Bayesian classifier under zero-one loss", *Machine Learning* 29, 1997, pp. 103–130.
