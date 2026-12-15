**English** | [Polski](answers.pl.md)

# Lesson 9.1 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/09_modern_ai/01_language_models/README.md).

## Part A

```python
P_DOCK_AFTER_PICK = 0.6
P_PICK_AFTER_CHARGE_SMOOTHED = 0.25

P_PICK_COLD = 0.9
P_PICK_HOT = 0.634

PERPLEXITY = 1.821
PERPLEXITY_SMOOTHED = 3.078
```

### 1. Bigrams

<!-- generated:ngram-table example=bigram_exercise lang=en -->
Robot event logs, each one sentence: `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`. Vocabulary *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).

P(*w* | context) = (count + *k*) / (total + *k* · |*V*|). Without smoothing *k* = 0, with add-1 smoothing *k* = 1.

| Context | Next events (counts) | Total | P without smoothing | P with add-1 |
|---|---|---|---|---|
| `<s>` | `start` 4 | 4 | `start` 1 | `start` ≈ 0.5556; any other ≈ 0.1111 |
| `charge` | `charge` 1, `dock` 1, `pick` 1 | 3 | `charge` ≈ 0.3333; `dock` ≈ 0.3333; `pick` ≈ 0.3333 | `charge` 0.25; `dock` 0.25; `pick` 0.25; any other 0.125 |
| `dock` | `</s>` 4 | 4 | `</s>` 1 | `</s>` ≈ 0.5556; any other ≈ 0.1111 |
| `pick` | `dock` 3, `charge` 1, `pick` 1 | 5 | `dock` 0.6; `charge` 0.2; `pick` 0.2 | `dock` 0.4; `charge` 0.2; `pick` 0.2; any other 0.1 |
| `start` | `pick` 3, `charge` 1 | 4 | `pick` 0.75; `charge` 0.25 | `pick` ≈ 0.4444; `charge` ≈ 0.2222; any other ≈ 0.1111 |
<!-- /generated -->

In the logs `pick` was followed by five events: `dock` three times, `pick` once and `charge` once, so P(`dock` | `pick`) = 3/5. `charge` was followed by three events, one of them `pick`. With add-1 the count grows to 2 and the total by |*V*| = 5, to 8: (1 + 1) / (3 + 5) = 0.25. The vocabulary has five words because END is a word too.

### 2. Temperature

<!-- generated:temperature-table example=temperature_exercise lang=en -->
The next event's distribution after `start`: `pick` 0.75; `charge` 0.25. Temperatures *T*: 0.5 and 2.

Raise each *p* to the power 1/*T*, then divide by the sum, so that the results add up to 1 again.

| *T* | *p*<sup>1/*T*</sup> | Sum | Normalized |
|---|---|---|---|
| 0.5 | `pick` 0.5625; `charge` 0.0625 | 0.625 | `pick` 0.9; `charge` 0.1 |
| 2 | `pick` ≈ 0.866; `charge` 0.5 | ≈ 1.366 | `pick` ≈ 0.634; `charge` ≈ 0.366 |
<!-- /generated -->

At *T* = 0.5 the probabilities are squared: 0.5625 and 0.0625, and after normalizing `pick` has 0.9. At *T* = 2 we take square roots: 0.866 and 0.5, and `pick` has 0.866 / 1.366 ≈ 0.634. A low temperature strengthens the lead of the more frequent event, and a high one weakens it without reversing it.

### 3. Perplexity

<!-- generated:perplexity-trace example=perplexity_exercise lang=en -->
Model: bigrams of the logs `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`; the vocabulary has 5 words, `</s>` included. Test logs: `start charge pick dock` without smoothing, `start dock` with add-1.

Perplexity is exp(−mean ln P) over every predicted token, `</s>` included, `<s>` never.

**`start charge pick dock`, without smoothing**

| Step | Context | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `charge` | 0.25 | ≈ −1.3863 |
| 3 | `charge` | `pick` | ≈ 0.3333 | ≈ −1.0986 |
| 4 | `pick` | `dock` | 0.6 | ≈ −0.5108 |
| 5 | `dock` | `</s>` | 1 | 0 |

Sum of ln P ≈ −2.9957, mean ≈ −0.5991, perplexity = exp(−mean) ≈ 1.821.

**`start dock`, add-1**

| Step | Context | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | ≈ 0.5556 | ≈ −0.5878 |
| 2 | `start` | `dock` | ≈ 0.1111 | ≈ −2.1972 |
| 3 | `dock` | `</s>` | ≈ 0.5556 | ≈ −0.5878 |

Sum of ln P ≈ −3.3728, mean ≈ −1.1243, perplexity = exp(−mean) ≈ 3.078.
<!-- /generated -->

In the first log the product of the probabilities is 1 · 1/4 · 1/3 · 3/5 · 1 = 0.05, and five tokens are predicted, END included. The perplexity is 0.05<sup>−1/5</sup> = 20<sup>1/5</sup> ≈ 1.821. In the second log `dock` never followed `start`, so without smoothing the perplexity would be infinite. With add-1 the product is 5/9 · 1/9 · 5/9 = 25/729, and the perplexity (729/25)<sup>1/3</sup> ≈ 3.078. A common mistake is to leave out END: one then divides by 4 or 2 instead of 5 or 3.

## Part B

The reference solution follows the lesson's pseudocode. `ngram_counts` pads every sentence with START and END and counts in dicts of dicts. `next_word_probs` returns a dict in the vocabulary order. `generate` keeps the history with the START tokens apart from the words it returns, and draws with one number `rng.random()`, going through the distribution until its running total passes that number. `perplexity` checks the words first and returns `math.inf` at once at the first probability 0.

Alternatives:

- [generate_with_choices.py](alternatives/generate_with_choices.py) draws with `rng.choices`, weighting by the tempered distribution. It uses other random numbers than the reference solution, but the words come up with the same frequencies, so it passes the tests;
- [with_temperature_in_logs.py](alternatives/with_temperature_in_logs.py) computes the softmax of ln *p* / *T* and subtracts the largest value before exponentiating. The result is the same, and a very small temperature, e.g. 0.001, does not turn every power into zero;
- [counts_with_defaultdict.py](alternatives/counts_with_defaultdict.py) counts in nested `defaultdict`s and turns them into plain dicts at the end.

## Review questions

### 1. Two repairs with bigrams

A bigram model sees only one word back. A full stop ends every sentence of a report: the header, the symptoms, the repair and the closing. After a full stop alone the model does not know which sentence it has just written, so after the repair it may add another repair, and after the header go straight to the closing. A trigram model sees the word before the full stop, e.g. "motor ." or "battery .", and that word tells it which sentence has just ended. In Polish every sentence that follows a full stop in a report starts with a different word, so trigrams are enough. The header also starts with "Robot", like the closing "Robot wrócił do pracy" (The robot is back at work), but it stands at the start of the report, not after a full stop. In English two sentences start with "The": the symptoms ("The operator reported…") and the closing ("The robot is back at work."). After the header the trigram model sees the context ". the" and from there can jump to the closing, without symptoms or a repair. That is why 29.3% of the English reports are badly formed at *n* = 3, and none at *n* = 4.

A good answer includes:

- that the context is only *n* − 1 tokens, and a full stop ends sentences of every kind;
- that the word before the full stop settles where in the report the model is;
- the ambiguous "the" of the English templates as the cause of the errors at *n* = 3.

### 2. What temperature changes

Temperature changes how often the words the model knows come up. At *T* = 0 the model always chooses the same and writes the same report about robot r-0005 (the first id in the vocabulary, since every id occurs once). At *T* = 0.5 rare repairs and feminine forms almost vanish: after "… silnik ." the form "zmniejszyłam" has 0.022 instead of 0.093. At *T* = 2 rare words come up more often, and the model builds long, repetitive lists of symptoms. Temperature does not change what the model has not seen: a word with probability 0 has 0 at every temperature, and the order of the words from the most frequent stays the same. At a low temperature the model does not know more; it only repeats the most frequent pattern more often.

A good answer includes:

- the distribution moving towards frequent words at *T* < 1 and towards rare ones at *T* > 1;
- zeros and the order of the words as what temperature does not change;
- the conclusion that temperature adds no knowledge about the robots.

### 3. More new bigrams in Polish

Polish inflects words. The same word has many forms ("robot", "robota", "robotowi"), and an n-gram model counts each form as a separate word. The Polish course text has 9216 forms in 91,686 words, the English one 4168 forms in 111,397 words. The counts therefore spread over more, rarer n-grams, and in a new sentence more pairs of words are new: 33.4% of the bigrams of the test sentences in Polish, 19.7% in English. The freer word order of Polish may add to this. [Lesson 9.3](../../../modules/09_modern_ai/03_tokenization/README.md) shows how splitting words into pieces helps.

A good answer includes:

- inflection as the cause of the larger number of word forms;
- that every form is a separate word to the model, so the data are sparser;
- the numbers of forms or of new bigrams from experiment 3.

### 4. Perplexity grows with *n*

A longer context lets the model remember the training sentences: at *n* = 5 in Polish the perplexity of the training sentences is 11.9, against 604.3 at *n* = 1. In the test sentences, however, most longer n-grams are new (61.4% of the trigrams in Polish). The model then gives it only the small probability of smoothing, *k* / (total + *k* · |*V*|), so the test perplexity grows: it is lowest at *n* = 2 (376.1) and 2618.7 at *n* = 5. This is the overfitting of lesson 7.2: the model that fits the training data best is not the best on new data, as with kNN at *k* = 1.

A good answer includes:

- remembering the training sentences at a large *n*;
- new n-grams in the test text, left with nothing but smoothing;
- the link to overfitting and to choosing *n* on data the model has not seen.

### 5. A large model and n-grams

A large model has a neural network instead of a table of counts: words are vectors, so what it learns about one context carries over to similar ones. It has attention, so it sees thousands of earlier tokens instead of *n* − 1. It learns on huge data and is then tuned on example answers and with a reward from people's rankings. It shares with an n-gram model that it predicts the distribution of the next token, writes token by token and draws with a temperature. Its training goal is the logarithm of perplexity, and its knowledge comes only from data. So it too can write a fluent text that is not true.

A good answer includes:

- at least two differences: a network with word vectors, attention and a long context, the scale of the data, tuning with a reward;
- at least two similarities: the next-token distribution, generation with a temperature, perplexity as the goal, knowledge only from data.

## Measurements from the notebook

Reference implementation, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, badly formed reports, 2000 reports per setting, seed *n*, Polish / English | *n* = 1: 94.4% / 94.3%; *n* = 2: 91.5% / 90.8%; *n* = 3: 0% / 29.3%; *n* = 4 and 5: 0% / 0% |
| Experiment 2, the word after "… silnik ." (*n* = 3): "nie" / "zmniejszyłem" / "zmniejszyłam" | *T* = 0.5: 0.562 / 0.413 / 0.022; *T* = 1: 0.464 / 0.397 / 0.093; *T* = 2: 0.345 / 0.319 / 0.154 |
| Experiment 3, words / word forms / forms used once, Polish | 91,686 / 9216 / 43% |
| Experiment 3, words / word forms / forms used once, English | 111,397 / 4168 / 31% |
| Experiment 3, new in the test sentences: words / bigrams / trigrams, Polish / English | 3.5% / 33.4% / 61.4% and 1.1% / 19.7% / 49.8% |
| Experiment 3, perplexity at *k* = 0.001, *n* = 1–5, Polish: training / test | 604.3 / 32.0 / 12.8 / 11.8 / 11.9 and 802.5 / 376.1 / 952.6 / 1949.0 / 2618.7 |
| Experiment 3, perplexity at *k* = 0.001, *n* = 1–5, English: training / test | 305.4 / 31.4 / 9.2 / 6.5 / 6.3 and 335.0 / 139.7 / 294.6 / 636.4 / 923.4 |
| Reports with the ids replaced by `<id>`, *k* = 0.01, *n* = 6: training / test | 1.41 / 1.49 |
| Notebook run time | 12.5–12.7 s per language version, kernel start included |
