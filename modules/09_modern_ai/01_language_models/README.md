**English** | [Polski](README.pl.md)

# Lesson 9.1 — Generative and language models

**Core** · Prerequisites: 6.3 Decisions under uncertainty and 7.3 The perceptron and a small neural network (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- explain how a generative model differs from a classifier;
- compute bigram probabilities by hand, with and without smoothing, the effect of temperature and the perplexity of a short text;
- implement an n-gram model: counts, the next-word distribution, temperature, generation and perplexity;
- measure how the length of the context changes the generated text and the perplexity on text the model has not seen, in Polish and in English;
- describe what a large language model has beyond an n-gram model, and what it shares with it.

## The problem

The warehouse service keeps a repair register. For each robot it records the symptoms the operator reported and the repair the technician made. The technician also writes a short report, for example:

> Robot r-0005. Symptoms: slow driving and hot motor. I reduced the robot's load. To be watched.
>
> Robot r-0006. The operator reported slow charging. I found no fault. To be watched.

The archive holds 595 such reports. Can a program that has read them write another one? What would it have to know to do so?

**Where the reports come from.** The reports in this course are not real documents. The course generated them itself from the repair register that the optional lesson 6.6 also uses. The register holds 3000 robots drawn from the diagnostics network of lesson 6.2: each has symptoms (a red battery light, slow charging, slow driving, a hot motor) and the right repair from lesson 6.3. Every robot with at least one symptom got a report built from templates: one of three ways to describe the symptoms, a sentence about the repair and one of three closings. The first 2000 robots give 595 training reports, and the next 1000 give 304 test reports. The reports name no people. The technician writes in the first person, so in Polish the verb form shows whether a woman ("wymieniłam", I replaced) or a man ("wymieniłem") wrote the report. The course chose the share of reports written by women: for each report it drew the author's gender, a woman with probability 0.2 and a man with probability 0.8. Women wrote 18.3% of the training reports. Lesson 9.2 comes back to this choice. Every report also has a Polish version with the same content.

So that the experiments do not depend on the course's templates alone, their second part uses real text: a frozen copy of the course's own lesson texts of modules 0–8, in Polish and in English.

## Intuition

The classifier of lesson 7.1 answers the question "which label?". It gets a robot and returns one repair. A **generative model** answers a different question: "what may come next, and how likely is it?". It returns a probability distribution, and a distribution can be sampled. Sampling again and again gives new text.

A **language model** is a generative model of text. It gets the beginning of a text and returns the distribution of the next word. This is how word suggestions on a phone keyboard work. After "I found no" the most likely word is "fault", and after "I replaced the" it is "battery". To write a whole report, the model draws the first word, appends it, draws the next one and so on, until it draws the end of the text.

Where do the probabilities come from? The simplest way is to count them: look up in the archive what was written after the given words, and how often.

## A language model

A text is a sequence of words *w*<sub>1</sub>, *w*<sub>2</sub>, …, *w*<sub>*m*</sub>. Its probability factors into a product of the probabilities of the successive words, just as the joint distribution of the Bayesian network of lesson 6.2 does. This is the **chain rule**:

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1}).$$

Each factor depends on all the earlier words, and beginnings that long occur in the archive at most once. The **Markov assumption** shortens them: the next word depends only on the *n* − 1 words before it. This is an **n-gram model**. With *n* = 1 (**unigrams**) words depend on nothing, with *n* = 2 (**bigrams**) on one word before, and with *n* = 3 (**trigrams**) on two.

Two special tokens mark the edges of a sentence. Every sentence gets *n* − 1 tokens `<s>` (START) in front, so that the first word has a context too, and a token `</s>` (END) at the back. The model predicts END like any word, because it has to know when to stop. START is never predicted: it is only a context. The vocabulary *V* is the words of the training data together with END.

**Learning is counting.** The probability of a word *w* after a context *c* is the share of the cases in which *c* was followed by *w*:

$$P(w \mid c) = \frac{\mathrm{count}(c, w)}{\mathrm{count}(c)}.$$

The smallest examples in this lesson are robot event logs. Each log is one "sentence" of the events `start`, `pick` (picking up a parcel), `charge` (charging) and `dock` (returning to the dock):

<!-- generated:ngram-table example=bigram_worked lang=en -->
Robot event logs, each one sentence: `start pick pick dock`, `start charge pick dock`, `start pick dock`. Vocabulary *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).

P(*w* | context) = (count + *k*) / (total + *k* · |*V*|). Without smoothing *k* = 0, with add-1 smoothing *k* = 1.

| Context | Next events (counts) | Total | P without smoothing | P with add-1 |
|---|---|---|---|---|
| `<s>` | `start` 3 | 3 | `start` 1 | `start` 0.5; any other 0.125 |
| `charge` | `pick` 1 | 1 | `pick` 1 | `pick` ≈ 0.3333; any other ≈ 0.1667 |
| `dock` | `</s>` 3 | 3 | `</s>` 1 | `</s>` 0.5; any other 0.125 |
| `pick` | `dock` 3, `pick` 1 | 4 | `dock` 0.75; `pick` 0.25 | `dock` ≈ 0.4444; `pick` ≈ 0.2222; any other ≈ 0.1111 |
| `start` | `pick` 2, `charge` 1 | 3 | `pick` ≈ 0.6667; `charge` ≈ 0.3333 | `pick` 0.375; `charge` 0.25; any other 0.125 |
<!-- /generated -->

In the column without smoothing the context `charge` gives `pick` the probability 1 and every other word 0. In the three logs a charge was always followed by a pick, but that does not mean nothing else can happen. A zero is dangerous. A text with an event of probability 0 gets probability 0 as a whole, however well the other words fit. If you did the optional lesson 6.6, you know this problem from the naive Bayes classifier.

**Add-*k* smoothing** adds *k* to every count and *k* · |*V*| to the total:

$$P(w \mid c) = \frac{\mathrm{count}(c, w) + k}{\mathrm{count}(c) + k\,|V|}.$$

With *k* = 1 this is the Laplace smoothing that the naive Bayes classifier of the optional lesson 6.6 also uses. Every word gets a little probability, and frequent words give up some of theirs. With a large vocabulary *k* = 1 gives rare words far too much, so real text uses a small *k*, e.g. 0.001. A context that never occurred in the data has no distribution without smoothing (0 / 0). With smoothing it gets the uniform distribution.

**From history.** Claude Shannon generated text in exactly this way in 1948, though without a computer. He opened a book at a random page, read until he came to the word he had just written down, and wrote down the word after it. Then he opened another page and looked for that new word. This gives text from a bigram model in which the book itself replaces the table of counts. Pieces of his English text sound like fragments of real sentences, but the whole makes no sense. Your models will do the same in the experiments.

## Generating

The model gives the distribution of the next word. There are two ways to pick a word from it:

- **at random**, following the distribution: a word with probability 0.7 comes up 70% of the time. Each run gives a different text;
- **greedily**: always the most probable word. The result is always the same, and the model repeats the most common paths of the data.

The **temperature** *T* moves the choice between these extremes. Raise every probability to the power 1/*T* and normalize:

$$P_T(w) = \frac{P(w)^{1/T}}{\sum_{v} P(v)^{1/T}}.$$

At *T* = 1 the distribution does not change. At *T* < 1 frequent words become even more frequent, and as *T* → 0 only the greedy choice is left. That is why *T* = 0 means the greedy choice in this lesson, with no drawing. At *T* > 1 the distribution flattens, and rare words get a better chance.

<!-- generated:temperature-table example=temperature_worked lang=en -->
The next event's distribution after `start`: `pick` ≈ 0.6667; `charge` ≈ 0.3333. Temperatures *T*: 0.5 and 2.

Raise each *p* to the power 1/*T*, then divide by the sum, so that the results add up to 1 again.

| *T* | *p*<sup>1/*T*</sup> | Sum | Normalized |
|---|---|---|---|
| 0.5 | `pick` ≈ 0.4444; `charge` ≈ 0.1111 | ≈ 0.5556 | `pick` 0.8; `charge` 0.2 |
| 2 | `pick` ≈ 0.8165; `charge` ≈ 0.5774 | ≈ 1.3938 | `pick` ≈ 0.5858; `charge` ≈ 0.4142 |
<!-- /generated -->

The same formula can be written as *P*<sub>*T*</sub>(*w*) ∝ exp(ln *P*(*w*) / *T*). This is the **softmax** of the log probabilities divided by *T*. Simulated annealing in lesson 4.1 has the same form: there a worse move is accepted with probability exp(−Δ / *T*). In both cases a high temperature gives worse options a better chance, and a low one leads to the greedy choice of the best. The name comes from statistical physics.

**What temperature does not change.** A word with probability 0 has 0 at every temperature. The order of the words from the most to the least probable does not change either. Temperature changes only how often the words the model already knows come up. It adds no knowledge. A model that does not know which repair a robot got will not learn it at any temperature.

## Evaluation: perplexity

How do we check whether a language model is good? A good model gives a high probability to texts it has not seen but that are like its training data. The probability of a whole text falls quickly with its length, so we compare the average per word. **Perplexity** is:

$$\mathrm{PP} = \exp\Bigl(-\frac{1}{N} \sum_{i=1}^{N} \ln P(w_i \mid \text{context}_i)\Bigr),$$

where the sum runs over every predicted token of the test text, END included, and *N* is their number. START is not in the sum, because we never predict it.

Read perplexity as **the average number of equally likely options** the model chooses the next word from. A model that gives every word of the vocabulary the same chance 1/|*V*| has perplexity |*V*|. A model that always guesses right has perplexity 1. Lower is better.

<!-- generated:perplexity-trace example=perplexity_worked lang=en -->
Model: bigrams of the logs `start pick pick dock`, `start charge pick dock`, `start pick dock`; the vocabulary has 5 words, `</s>` included. Test logs: `start pick dock` without smoothing, `start dock` without smoothing, `start dock` with add-1.

Perplexity is exp(−mean ln P) over every predicted token, `</s>` included, `<s>` never.

**`start pick dock`, without smoothing**

| Step | Context | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `pick` | ≈ 0.6667 | ≈ −0.4055 |
| 3 | `pick` | `dock` | 0.75 | ≈ −0.2877 |
| 4 | `dock` | `</s>` | 1 | 0 |

Sum of ln P ≈ −0.6931, mean ≈ −0.1733, perplexity = exp(−mean) ≈ 1.189.

**`start dock`, without smoothing**

| Step | Context | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `dock` | 0 | −∞ |

P = 0, so the perplexity is infinite.

**`start dock`, add-1**

| Step | Context | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 0.5 | ≈ −0.6931 |
| 2 | `start` | `dock` | 0.125 | ≈ −2.0794 |
| 3 | `dock` | `</s>` | 0.5 | ≈ −0.6931 |

Sum of ln P ≈ −3.4657, mean ≈ −1.1552, perplexity = exp(−mean) ≈ 3.175.
<!-- /generated -->

One token with probability 0 makes the perplexity infinite. That is why perplexity on a test text is computed with smoothing.

**Perplexity and overfitting.** Perplexity is measured on text the model has not seen, for the same reason as the error in lesson 7.2. On the training data, the longer the context, the better the model remembers it. The course's lesson texts (90% of the sentences for training, 10% for testing, *k* = 0.001) give:

| *n* | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Polish, training sentences | 604.3 | 32.0 | 12.8 | 11.8 | 11.9 |
| Polish, test sentences | 802.5 | 376.1 | 952.6 | 1949.0 | 2618.7 |
| English, training sentences | 305.4 | 31.4 | 9.2 | 6.5 | 6.3 |
| English, test sentences | 335.0 | 139.7 | 294.6 | 636.4 | 923.4 |

On the training sentences perplexity falls as *n* grows up to *n* = 4, and then hardly changes. On the test sentences it is lowest at *n* = 2 and then grows. A model with a long context remembers the training sentences, but in a new sentence most three-word sequences are new to it: in Polish, 61.4% of the trigrams of the test sentences never occurred in the training sentences. This is the overfitting of lesson 7.2.

The choice of *k* matters too. At *k* = 0.01 and about 9000 words in the vocabulary, every context gets *k* · |*V*| ≈ 92 imaginary occurrences. In rare contexts they outweigh the real ones, so the training curve stops falling already after *n* = 2. Experiment 4 lets you check this.

Polish has a higher perplexity than English with the same content. The Polish course text has 91,686 words and 9216 different word forms, the English one 111,397 words and only 4168 forms. Polish inflection gives one word many forms ("robot", "robota", "robotowi", "robotem"), and the model counts each form separately. In Polish 33.4% of the bigrams of the test sentences never occurred in the training sentences, in English 19.7%. [Lesson 9.3](../03_tokenization/README.md) shows how tokenizing into pieces of words reduces this problem, and what it costs.

The service reports do not show this. They come from a few templates, so once the robot id is replaced by one token `<id>`, a trigram of a test report has almost always occurred in the training reports already. Even at *n* = 6 the perplexity is 1.41 on the training reports and 1.49 on the test reports. That is why we measure overfitting on real text.

## From n-grams to large models

Large language models, like those behind AI assistant chats, do the same as your model: they get the beginning of a text, return the distribution of the next token, draw it with a temperature, append it and repeat. They differ in where the distribution comes from.

```mermaid
flowchart LR
    A["the text so far"] --> B["model: the next-token distribution"]
    B --> C["temperature and drawing"]
    C --> D["a new token"]
    D -->|"append and repeat"| A
    B -.- E["n-grams: a table of counts<br/>for the last n − 1 tokens"]
    B -.- F["a large model: a neural network<br/>with attention over the whole text"]
```

- **A network instead of a table.** A table of counts treats every context separately. It knows what followed "I replaced the battery" but carries nothing of it over to "I changed the battery". Bengio and colleagues (2003) replaced the table with a neural network like the one in lesson 7.3. Each word gets a vector of numbers in it, and words used in similar contexts get similar vectors. What the network learns about one context then carries over to similar contexts, including ones that never occurred in the data.
- **Attention and the Transformer.** An n-gram model sees only the last *n* − 1 tokens, and raising *n* ends in overfitting. The **Transformer** architecture (Vaswani et al., 2017) replaces the fixed context with **attention**: at every token the network itself decides which earlier tokens of the text to look at, and with what weight. The context can then be thousands of tokens long.
- **Huge data.** A large model learns to predict the next token on huge collections of text. In doing so it minimizes the mean of −ln *P* of the next token, which is the logarithm of perplexity. Your quality measure is its training goal.
- **Tuning with a reward.** A model that only continues text does not answer questions the way a user wants. Ouyang and colleagues (2022) therefore tuned it in two steps. First on examples of good answers written by people. Then people ranked several answers of the model, a separate network learned to predict a reward from these rankings, and the model was tuned with reinforcement learning (learning from rewards for its own actions, module 8) to increase that reward. So the model optimizes a reward learned from people's rankings, not what people really wanted. If you did the optional lesson 8.4, you know this problem: the agent earns the reward but does not do what was meant.

What stays the same? The model still predicts the next token from data, still draws with a temperature, and still knows only what could be read from the text. Lesson 9.2 shows what follows from this.

**The illusion of understanding.** The ELIZA program (Weizenbaum, 1966), which the optional lesson 1.4 mentions, had no probabilities at all. It looked for key words in the user's sentence and built an answer from a ready template. Even so, people talking to it credited it with understanding. Your n-gram model understands nothing either, yet it writes reports that look real. A text that sounds right tells you nothing about whether it is true.

## Limitations

- **A short memory.** An n-gram model sees only the last *n* − 1 tokens. At *n* = 2, after a full stop, it forgets whether the report already had its symptoms and its repair. That is why it writes reports with two repairs or none.
- **Form without facts.** The model counts which words follow which. It does not know which repair robot r-1097 got, unless it happens to have memorized its report. Lesson 9.2 measures how often the model writes fluently and falsely.
- **A small, regular world.** The reports come from a few templates, so an n-gram model reproduces them almost without errors. Real text is far more varied, as the lesson texts show.
- **Zeros and smoothing.** Without smoothing the model cannot score any new sentence with a new n-gram, and add-*k* shares probability equally among all new words, absurd ones included.

## Pseudocode

```text
function NGRAM-COUNTS(sentences, n) returns counts
    if n < 1 then error
    counts ← empty dictionary
    for each sentence in sentences
        tokens ← (n − 1) × [START] + sentence + [END]
        for i from n − 1 to the last position of tokens         ▷ positions from 0
            context ← the n − 1 tokens before tokens[i], as a tuple    ▷ () for n = 1
            counts[context][tokens[i]] ← counts[context][tokens[i]] + 1
    return counts

function NEXT-WORD-PROBS(counts, context, vocabulary, k) returns a distribution
    following ← counts[context] (empty if the context was never seen)
    total ← the sum of the counts in following
    if total = 0 and k = 0 then error                    ▷ no distribution: 0 / 0
    for each word w in vocabulary, in its order
        P[w] ← (following[w] + k) / (total + k × |vocabulary|)    ▷ following[w] = 0 if absent
    return P

function WITH-TEMPERATURE(P, T) returns a distribution
    if T ≤ 0 then error
    for each word w in P: Q[w] ← P[w] ^ (1 / T)
    return Q[w] / (the sum of Q) for each word w, in the same order

function GENERATE(counts, n, vocabulary, rng, T, prompt, max_words) returns words
    history ← (n − 1) × [START] + prompt; words ← a copy of prompt
    repeat at most max_words times
        context ← the last n − 1 tokens of history, as a tuple   ▷ () for n = 1
        P ← NEXT-WORD-PROBS(counts, context, vocabulary, 0)
        if T = 0 then w ← the word with the largest P            ▷ a tie: the first in vocabulary
        else w ← one word drawn from WITH-TEMPERATURE(P, T) with rng
        if w = END then stop                                     ▷ END is not returned
        append w to words and to history
    return words

function PERPLEXITY(counts, n, sentences, vocabulary, k) returns a number
    if sentences is empty or a word is not in vocabulary then error
    total ← 0; N ← 0
    for each sentence in sentences
        tokens ← (n − 1) × [START] + sentence + [END]
        for i from n − 1 to the last position of tokens
            p ← NEXT-WORD-PROBS(counts, the n − 1 tokens before tokens[i], vocabulary, k)[tokens[i]]
            if p = 0 then return ∞                               ▷ at once: ask nothing more
            total ← total + ln p; N ← N + 1
    return exp(−total / N)
```

## Trace it by hand

The worked examples are in the text above: bigrams with and without smoothing, temperature and the perplexity of three short logs.

### Your turn

**1. Bigrams.** Other event logs:

<!-- generated:ngram-table example=bigram_exercise lang=en show=inputs -->
Robot event logs, each one sentence: `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`. Vocabulary *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).
<!-- /generated -->

**2. Temperature.**

<!-- generated:temperature-table example=temperature_exercise lang=en show=inputs -->
The next event's distribution after `start`: `pick` 0.75; `charge` 0.25. Temperatures *T*: 0.5 and 2.
<!-- /generated -->

**3. Perplexity.**

<!-- generated:perplexity-trace example=perplexity_exercise lang=en show=inputs -->
Model: bigrams of the logs `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`; the vocabulary has 5 words, `</s>` included. Test logs: `start charge pick dock` without smoothing, `start dock` with add-1.
<!-- /generated -->

Fill in `task.py`:

- `P_DOCK_AFTER_PICK`: P(`dock` | `pick`) in the logs of item 1, without smoothing;
- `P_PICK_AFTER_CHARGE_SMOOTHED`: P(`pick` | `charge`) in the same logs with add-1 smoothing;
- `P_PICK_COLD` and `P_PICK_HOT`: the probability of `pick` from item 2 at temperature 0.5 and at temperature 2;
- `PERPLEXITY`: the perplexity of the first test log of item 3, without smoothing;
- `PERPLEXITY_SMOOTHED`: the perplexity of the second test log of item 3, with add-1.

## Properties

| | An n-gram model |
|---|---|
| Learning | one pass over the data: counting |
| Context | the last *n* − 1 tokens |
| Memory | one entry for each n-gram of the data; grows with *n* |
| A new context | no distribution without smoothing; uniform with add-*k* |
| Evaluation | perplexity on text the model has not seen |
| Generation | token by token, at random with a temperature, or greedily |

## Common mistakes

1. **No END.** `ngram_counts` does not append END to the sentence. The model then never predicts the end, so generation runs until `max_words`, and a context that occurred in the data only at the end of a sentence has no distribution at all.
2. **One START for every *n*.** `ngram_counts` puts one START in front instead of *n* − 1. At *n* = 3 the first word of a sentence then has a shorter context than the others.
3. **Smoothing without the vocabulary.** `next_word_probs` adds *k* to the total instead of *k* · |*V*|. The probabilities then no longer sum to 1.
4. **T instead of 1/T.** `with_temperature` raises *p* to the power *T*. A low temperature then flattens the distribution instead of sharpening it.
5. **A tie for the last word.** At temperature 0 `generate` picks the last of the equally probable words, not the first in the vocabulary.
6. **Temperature computed and not used.** `generate` calls `with_temperature` but draws from the original distribution.
7. **END in the text.** `generate` appends END to the words it returns before it leaves the loop.
8. **Perplexity without END.** `perplexity` does not predict END at the end of a sentence. A model that cannot end sentences then looks better than it is.
9. **The global random.** `generate` draws with `random.random()` instead of the generator `rng`, so the same `rng` does not give the same text.
10. **The log of zero.** `perplexity` takes ln *p* before checking whether *p* = 0, or collects all the probabilities first and looks for a zero only at the end. In the first case `math.log(0)` raises an error, and in the second the function still asks about the contexts after the zero, which may never have occurred in the data.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round numbers to three decimal places. The tests accept an error of up to 0.002. Work out powers and roots with a calculator or in Python.

### Part B: implementation

Implement five functions in `task.py` following the pseudocode:

- `ngram_counts(sentences, n)`: a dict {context: {word: count}}, where a context is a tuple of *n* − 1 tokens;
- `next_word_probs(counts, context, vocabulary, k=0.0)`: a dict {word: probability} for every word of the vocabulary, in its order;
- `with_temperature(probs, temperature)`: a new distribution in the same order;
- `generate(counts, n, vocabulary, rng, temperature=1.0, prompt=(), max_words=50)`: a list of words, first the `prompt`, then the new words;
- `perplexity(counts, n, sentences, vocabulary, k=0.0)`: a number, `math.inf` at a probability of 0.

A sentence is a list of tokens without START or END. A vocabulary is a list: the words of the training data in alphabetical order, then END. `START` and `END` are already defined in `task.py`. All randomness comes from `rng`, a `random.Random`. No function changes the lists or dicts it is given.

The tests check:

- `ngram_counts`: the bigram counts of the worked example, unigrams (context `()`, END counted, START never), trigrams (two START tokens), an empty sentence and the error for *n* < 1;
- `next_word_probs`: the numbers of the worked example without smoothing and with add-1, the vocabulary order, a context given as a list, a new context: an error at *k* = 0 and the uniform distribution at *k* > 0;
- `with_temperature`: *T* = 1 changes nothing, the numbers of the worked example at *T* = 0.5 and *T* = 2, zeros, *T* = 0.1 with close probabilities and the error at *T* ≤ 0;
- `generate`: at temperature 0 the same reports as the reference solution, without drawing, with a tie going to the first word of the vocabulary; at temperature 1 and 0.5 the frequencies of the first word in 20,000 draws; stopping at END, the `max_words` limit, the `prompt` and the error for a context never seen; only the given `rng`;
- `perplexity`: the numbers of the worked example, `math.inf` at a zero (also before a context never seen comes up), END counted and START not, the error for a word outside the vocabulary and for an empty list of sentences, perplexity |*V*| with a very large *k*;
- that the functions do not change what they are given.

`task.py` does not import the package's `reference` modules.

### How to check

From the repository root:

```bash
uv run pytest modules/09_modern_ai/01_language_models
```

Start with `ngram_counts` and `next_word_probs`, then write `with_temperature`, `generate` and `perplexity`.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why a bigram model writes reports with two repairs and a trigram model does not.
- You can say what temperature changes and what it does not.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The order of draws.** The tests check how often words come up, not which random numbers `generate` uses. Drawing with `rng.choices` passes too.
- **The quality of the text.** The tests do not judge whether the generated reports make sense. You do that in the experiments, and lesson 9.2 measures it more precisely.
- **Very small temperatures.** At *T* = 0.001 the power *p*<sup>1000</sup> falls to zero even for the most frequent word, and the sum cannot be divided by. The tests check only *T* = 0.1. An alternative in the solutions shows how to avoid this.
- **Speed.** The tests do not measure time. Your functions compute a full distribution for every word, so for the large measurements the notebook uses a fast model from the package, which it first compares with your functions.
- **Understanding.** Passing tests do not prove that you can explain what perplexity measures or why it grows on the test text.
- **Ways around the import ban.** The test detects a plain import from the `reference` modules, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. Reports from models with *n* = 1, 2 and 3, in Polish and in English, and the share of badly formed reports for *n* from 1 to 5.
2. Temperature: the distribution of the word after the symptoms, and reports at *T* = 0, 0.5 and 2.
3. The course's lesson texts: sentences from a trigram model, the number of word forms, new n-grams and the perplexity on the training and test sentences.
4. Your turn: another *n*, *k*, temperature or start of a report.

For the large measurements the notebook uses the package's `NgramModel`. It computes the same as your functions, but faster, and for a context never seen in the data it can shorten the context (*backoff*). In the perplexity of the course texts, a word that never occurred in the training sentences counts as one extra word of the vocabulary, `<unk>`. Your `perplexity` would raise an error for such a word. The second code cell, the one with the imports, checks that the model gives the same counts, reports and perplexity as your code.

## Review questions

1. A bigram model writes reports with two repairs or none, and a trigram model almost never does. Why? In English the trigram model still writes nearly one report in three badly. What is in the English reports that is not in the Polish ones?
2. What does temperature change in the generated reports, and what can it not change? Does the model know more at a low temperature?
3. The Polish and English course texts have the same content, yet in Polish many more bigrams are new to the model. Why?
4. Why does the perplexity on the test sentences grow with *n*, although it falls on the training sentences? How does this connect to lesson 7.2?
5. What does a large language model have that an n-gram model lacks? What do they share?

## If you get stuck

<details>
<summary>Hint 1: ngram_counts</summary>

For each sentence build `tokens = [START] * (n - 1) + list(sentence) + [END]`. The loop `for i in range(n - 1, len(tokens))` goes over the tokens after the padding, and `tuple(tokens[i - n + 1 : i])` is their context (at *n* = 1 that is `tokens[i:i]`, the empty tuple). Increase `counts[context][tokens[i]]`, creating the missing dicts.

</details>

<details>
<summary>Hint 2: next_word_probs and with_temperature</summary>

`following = counts.get(tuple(context), {})` and `total = sum(following.values())`. If `total == 0 and k == 0`, raise a `ValueError`. Otherwise return `{w: (following.get(w, 0) + k) / (total + k * len(vocabulary)) for w in vocabulary}`. In `with_temperature` compute `p ** (1 / temperature)` for every word and divide by the sum.

</details>

<details>
<summary>Hint 3: generate</summary>

Keep two lists: `history` (with the START tokens) and `words` (without them). The context is `history[len(history) - (n - 1):]`, and the empty list at *n* = 1. At temperature 0 `max(vocabulary, key=lambda w: probs[w])` returns the first of the equally probable words. Otherwise draw `r = rng.random()` and go through the words adding up their probabilities until the sum passes `r`. If rounding keeps the sum from passing `r` all the way to the end, take the last word with a probability above 0. Check for END before you append the word.

</details>

<details>
<summary>Hint 4: perplexity</summary>

First check that the list of sentences is not empty and that every word is in the vocabulary. Then go over the tokens as in `ngram_counts`: for each take `p = next_word_probs(...)[tokens[i]]`. When `p == 0`, return `math.inf` at once. Otherwise add `math.log(p)` to the sum and increase the count. At the end return `math.exp(-sum / count)`.

</details>

## What to remember

- A language model predicts the distribution of the next word. Text comes from drawing word after word until END.
- An n-gram model assumes that only the last *n* − 1 words matter, and it learns by counting. Smoothing protects it from zeros.
- Temperature sharpens or flattens the distribution but adds no knowledge. Temperature 0 is the greedy choice.
- Perplexity is the average number of equally likely options. It is measured on text the model has not seen, because on the training data a longer context always looks better.
- Large language models predict the next token too. They have a network with attention instead of a table of counts, huge data and tuning with a reward, but a text that sounds right still need not be true.

## What next

- After your own attempt, compare with the solution and answers in [solutions/09_modern_ai/01_language_models/](../../../solutions/09_modern_ai/01_language_models/).
- Lesson 9.2 asks your model about particular robots and measures how often it answers fluently, confidently and falsely.

## References

- C. E. Shannon, "A mathematical theory of communication", *Bell System Technical Journal* 27, 1948, pp. 379–423 and 623–656.
- Y. Bengio, R. Ducharme, P. Vincent, C. Jauvin, "A neural probabilistic language model", *Journal of Machine Learning Research* 3, 2003, pp. 1137–1155.
- A. Vaswani et al., "Attention is all you need", *Advances in Neural Information Processing Systems* 30, 2017.
- L. Ouyang et al., "Training language models to follow instructions with human feedback", *Advances in Neural Information Processing Systems* 35, 2022.
- J. Weizenbaum, "ELIZA — a computer program for the study of natural language communication between man and machine", *Communications of the ACM* 9(1), 1966, pp. 36–45.
- D. Jurafsky, J. H. Martin, *Speech and Language Processing*, 3rd ed. draft, chapter "N-gram Language Models".
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, chapters 23 (natural language processing) and 24 (deep learning for natural language processing).
