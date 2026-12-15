**English** | [Polski](answers.pl.md)

# Lesson 9.3 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/09_modern_ai/03_tokenization/README.md).

## Part A

```python
MERGES = (("c", "k"), ("o", "ck"), ("ock", "</w>"))

TOKENS = ("d", "ock", "s", "</w>")

TOKEN_RATIO = 2.571
```

### 1. Merges

<!-- generated:bpe-trace example=bpe_exercise lang=en -->
Words from a robot's log and their counts: `dock` 5, `docks` 2, `stock` 3, `stocks` 2, `sock` 1. Number of merges: 3.

Each word starts as its characters followed by `</w>`. Each step counts the pairs of neighbouring symbols, each as many times as its word occurs, and merges the most frequent pair. A tie goes to the smallest pair: compare the left symbols, and when they are equal the right ones, as Python compares tuples of strings.

| Step | Most frequent pairs (count) | Merge | Words after the merge (counts) |
|---|---|---|---|
| 1 | (`c`, `k`), (`o`, `c`): 13 | `c` + `k` → `ck` | `d o ck </w>` 5, `d o ck s </w>` 2, `s t o ck </w>` 3, `s t o ck s </w>` 2, `s o ck </w>` 1 |
| 2 | (`o`, `ck`): 13 | `o` + `ck` → `ock` | `d ock </w>` 5, `d ock s </w>` 2, `s t ock </w>` 3, `s t ock s </w>` 2, `s ock </w>` 1 |
| 3 | (`ock`, `</w>`): 9 | `ock` + `</w>` → `ock</w>` | `d ock</w>` 5, `d ock s </w>` 2, `s t ock</w>` 3, `s t ock s </w>` 2, `s ock</w>` 1 |

The rules in the order learned: 1. (`c`, `k`), 2. (`o`, `ck`), 3. (`ock`, `</w>`).
<!-- /generated -->

In step 1 the pairs (`c`, `k`) and (`o`, `c`) are in every word, so both have 5 + 2 + 3 + 2 + 1 = 13. The tie goes to (`c`, `k`), because "c" comes before "o". Whoever takes the first pair found on a tie gets (`o`, `c`), because in `dock` "o" and "c" come before "c" and "k". In step 2 the pair (`o`, `ck`) is again in every word. In step 3 the most frequent is (`ock`, `</w>`): in `dock`, `stock` and `sock`, 9 in all. Without counting the pairs again, the second and third merges would be (`o`, `c`) and (`k`, `</w>`), pairs that after step 1 are in no word any more. Without `</w>` the third would be (`d`, `ock`), with a count of 7.

### 2. Splitting a word

<!-- generated:encode-trace example=encode_exercise lang=en -->
The rules in order: 1. (`o`, `c`), 2. (`oc`, `k`), 3. (`k`, `s`), 4. (`d`, `oc`). Words: `docks`.

Split the word into its characters and `</w>`, then apply the rules one by one, each over the whole word, from left to right.

| Word | Step | Changes the word | Symbols |
|---|---|---|---|
| `docks` | split into characters | — | `d o c k s </w>` |
| | 1. (`o`, `c`) | yes | `d oc k s </w>` |
| | 2. (`oc`, `k`) | yes | `d ock s </w>` |
| | 3. (`k`, `s`) | no | `d ock s </w>` |
| | 4. (`d`, `oc`) | no | `d ock s </w>` |

Tokens: `docks` → `d`, `ock`, `s`, `</w>`.
<!-- /generated -->

After rule 2 the word has no separate `k` or `oc` any more, so rules 3 and 4 change nothing. Whoever looks for the longest known piece from the left gets `doc`, `ks`, `</w>`. The rules do make both pieces, but not in the order in which the tokenizer learned them.

### 3. The language tax

The Polish version has 45 · 4 = 180 tokens and the English one 56 · 1.25 = 70. So the Polish one has 180 / 70 ≈ 2.571 times as many tokens, although it has fewer words. A common mistake is to divide the tokens per word alone, 4 / 1.25 = 3.2, which compares a word with a word instead of content with content.

## Part B

The reference solution follows the lesson's pseudocode. `pair_counts` adds up the word counts in a plain dict. `merge_pair` moves the index by two after a merge and by one otherwise. `learn_bpe` counts the pairs again after every merge and builds a new dict of words, and `encode` applies the rules one by one to a single word. This is simple and enough for the words of the reports. On the course texts the notebook uses `learn` and `Tokenizer` from the package.

Alternatives:

- [learn_bpe_with_incremental_counts.py](alternatives/learn_bpe_with_incremental_counts.py) counts the pairs once, and after each merge corrects the counts only in the words that contained the merged pair: it subtracts their old pairs and adds their new ones. The rules are the same, and on a large text it is much faster. The package's `learn` works this way;
- [encode_with_ranks.py](alternatives/encode_with_ranks.py) does not go through all the rules, but looks straight for the earliest rule after the last one applied whose pair is in the word. A rule without its pair in the word changes nothing, and a merge leaves no occurrence of its own pair in the word, so the tokens are the same. The package's `Tokenizer` works this way;
- [pair_counts_with_counter.py](alternatives/pair_counts_with_counter.py) adds up the counts with `collections.Counter`.

## Review questions

### 1. Without the end-of-word marker

Without `</w>` a piece at the end of a word is no different from the same piece inside a word. In the Polish reports the forms "naprawiłem" and "wymieniłem" end in "em", and the same "em" could stand inside another word. With `</w>` the tokenizer learns `em</w>`, the ending of a word, separately. Without it, the sequence of tokens also does not tell where a word ends: `robot` and `a` could be the word "robota" or the words "robot" and "a". In exercise 1 the missing marker already changes the third merge: (`d`, `ock`) instead of (`ock`, `</w>`).

A good answer includes:

- that the marker tells a piece at the end of a word from the same piece inside a word;
- that without it the word boundaries cannot be recovered from the tokens;
- an example from the reports, e.g. the endings "em" or "am".

### 2. Polish words in an English tokenizer

A tokenizer learns merges of what is frequent in its training text. In English that is English words and endings ("the", "ing", "ed"). Polish letters with diacritics and Polish endings hardly occur there, so a Polish word splits into letters and short pieces. In the notebook the Polish text with the English tokenizer has 4.15 tokens per word at 1000 merges, and with the Polish one 1.93. The whole Polish course text then has about 2.35 times as many tokens as the same content in English, although it has fewer words. For a user of a paid service this means a higher bill for the same content, less content in the same context window, e.g. a shorter document the model can read at once, and a longer wait for the answer.

A good answer includes:

- the explanation that the merges reflect the frequencies in the tokenizer's training text;
- the numbers from the notebook or their order of magnitude;
- at least two effects: cost, context window, processing time.

### 3. The n-gram model on tokens

A new word splits into pieces that were in the training text. At worst they are single letters, and those have almost always occurred. That is why 0.03% of the tokens are unknown against 3.48% of the words. The model pays for it. A sentence has 22.0 tokens instead of 12.5 words, so a context of *n* − 1 tokens covers fewer words and the model "remembers" less of what the sentence is about. It can also make up words: at *n* = 3, 4.2% of the words in the samples are not in the training text, e.g. "temperationary" or "jeżdża". At *n* = 5 it is 0.2%, and some of them are correct words, e.g. "uporządkować" (to put in order).

A good answer includes:

- the explanation that a new word is made of known pieces;
- at least one loss: a shorter context in words or made-up words.

### 4. A byte-level tokenizer

A byte-level tokenizer starts from all 256 possible bytes, and every text in UTF-8 is a sequence of bytes. So there is no character that its symbols cannot write. A letter without diacritics is one byte in UTF-8, and "ą" or "ł" are two. A Polish letter therefore starts as two symbols, and only a merge can join them. There are many such merges only when Polish text was frequent in the tokenizer's training data.

A good answer includes:

- that 256 bytes cover every text;
- that a Polish letter with a diacritic is two bytes, so it starts as two symbols;
- that whether merges join them depends on the tokenizer's training data.

### 5. Choosing a tokenizer for a Polish assistant

Measure the tokens per word, or better the tokens of the same content, on Polish text the tokenizer did not see in learning. The text should be like what the assistant will get: conversations, the company's documents, its field's vocabulary, with inflection and Polish letters. Compare several tokenizers on the same text and on its English translation, to see the language tax. Also check how a tokenizer splits important words (product names, terms) and the forms of one word, and how much a typical document costs and how much of it fits in the context window.

A good answer includes:

- a measurement of tokens per word or tokens per content;
- Polish text, like the target text and not seen in the tokenizer's learning;
- a comparison of several tokenizers or with the English version.

## Measurements from the notebook

Reference implementation, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, words of the reports and tokens per word before the merges / after 30 | Polish: 44 different words, 6835 in all, 7.32 / 4.31; English: 40 different words, 9153 in all, 5.36 / 2.94 |
| Experiment 1, the first rules of the reports | Polish: ob, er, ni, ot, obot, robot, i`</w>`, y`</w>`, e`</w>`, robot`</w>`; "naprawiłem" → n a p r a w ił em`</w>`, "naprawiłam" → n a p r a w ił a m`</w>` |
| Experiment 3, tokens per word at 0 / 100 / 250 / 500 / 1000 / 2000 merges | Polish text, Polish tokenizer: 6.36 / 3.74 / 2.94 / 2.40 / 1.93 / 1.54; Polish text, English tokenizer: 6.36 / 4.98 / 4.64 / 4.48 / 4.15 / 3.93; English text, English tokenizer: 5.40 / 2.81 / 2.21 / 1.80 / 1.45 / 1.18; English text, Polish tokenizer: 5.40 / 4.03 / 3.56 / 3.13 / 2.86 / 2.50 |
| Experiment 4, tokens of the whole course text, 1000 merges | words: Polish 91,686, English 111,397; Polish with the Polish tokenizer 177,070, Polish with the English one 380,186, English with the English one 161,707, English with the Polish one 318,427; Polish with English / English with English: 2.35; Polish with Polish / English with English: 1.10 |
| Experiment 5, tokens in the Polish / English tokenizer | "robotem": robo tem`</w>` / robo te m`</w>`; "naprawiłem": na pra wi ł em`</w>` / n ap ra wi ł e m`</w>`; "przeszukiwanie": 1 token / 11 tokens; "searching": 5 tokens / 3 tokens |
| Experiment 6, unknown words / unknown tokens in the test part | Polish: 3.48% / 0.03%; English: 1.06% / 0.01%; a test sentence: Polish 12.5 words and 22.0 tokens, English 14.5 words and 20.1 tokens |
| Experiment 6, made-up words in 300 samples | *n* = 3: 128 of 3013 (4.2%); *n* = 5: 5 of 3060 (0.2%) |
| Notebook run time | 13.0–13.4 s per language version, environment and kernel start included |
