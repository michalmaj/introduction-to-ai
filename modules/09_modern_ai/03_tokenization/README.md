**English** | [Polski](README.pl.md)

# Lesson 9.3 — Tokenization

**Optional** · Prerequisites: 9.2 Limits and responsibility (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- explain what a token is and why a language model sees neither words nor letters, only tokens;
- implement byte pair encoding (BPE) on characters: counting pairs, merging, learning the rules and splitting a new word;
- measure on the course texts how many tokens per word a tokenizer gives, depending on the language of the text and on the text it learned from;
- check what happens to the n-gram model of lesson 9.1 when it gets tokens instead of words;
- judge who pays the "language tax" in services that count tokens.

## The problem

In lessons 9.1 and 9.2 a token was a word. On the course texts this choice cost a lot:

- 3.5% of the words of the Polish test text did not occur in the training text (1.1% in English). The model has no probability for them, so we replaced them with `<unk>`;
- the Polish training text has about 8800 different words and the English one about 4000, although they are the same lessons;
- every form of a word is a separate word. The model learns "robot", "robota", "robotem" and "robotowi" separately, and what it knows about "naprawiłem" (I repaired, said by a man) tells it nothing about "naprawiłam" (said by a woman).

We could go down to single characters. Then there are almost no unknown tokens, because a new word is made of characters the model has already seen. But sentences get long: a Polish word of the course text has 5.4 characters on average, so a context of a few tokens of an n-gram model covers only a piece of a word.

Large language models choose something in between. Frequent words are one token, and rare ones are made of several pieces. How do we choose those pieces? This lesson builds such a tokenizer from scratch, by byte pair encoding, and measures what follows for text in Polish.

## Intuition

Take all the words of a text, each split into letters, and find which two neighbouring symbols occur together most often. Join them into one symbol and count again. After a few hundred such steps the most frequent words are a single symbol. Frequent beginnings and endings, such as "na…" or "…em" in Polish, are too, and rare words stay split into a few pieces. The list of joins, in the order we found them, is the whole tokenizer.

## Byte pair encoding

Philip Gage described byte pair encoding (BPE) in 1994 as a compression method: the most frequent pair of bytes in a file is replaced by one byte the file does not use, and this is repeated while it pays. Sennrich, Haddow and Birch (2016) carried the idea over to words, so that a machine translation system could handle rare words. Instead of the bytes of a file they joined the characters of words. That is the version we write in this lesson.

- **A symbol** is a piece of text, at first one character. Every word starts as its characters followed by the **end-of-word marker** `</w>`: "dock" is `d o c k </w>`.
- **The end-of-word marker** tells a piece at the end of a word from the same piece inside a word: `k</w>` ends a word and `k` does not. Thanks to it, the word boundaries can be recovered from the tokens.
- **Pairs are counted with weights.** A text gives words and how often each occurs. A pair of neighbouring symbols in a word that occurs 4 times counts 4 times.
- **A learning step.** Find the most frequent pair, record it as a rule and merge it in every word. Then count the pairs again, because a merge makes new pairs, e.g. (`ck`, `</w>`), and removes some old ones.
- **Merging** goes from left to right, and occurrences of a pair never overlap: `a a a` with the pair (`a`, `a`) gives `aa a`. Whole symbols are compared. `ca b` does not contain the pair (`a`, `b`), although the text "cab" contains "ab".
- **Ties.** When several pairs have the same count, we choose the smallest, the way Python compares tuples of strings: first the left symbols, and when they are equal the right ones. The character `<`, which starts `</w>`, comes before the letters in this order. This is the course's rule, so that results can be repeated. Other implementations break ties differently, and on a large text ties are rare.
- **The end.** Learning ends after the given number of merges, or earlier when every word is one symbol.

An example: words from a robot's log, `pick` and `dock`, in two forms each.

<!-- generated:bpe-trace example=bpe_worked lang=en -->
Words from a robot's log and their counts: `pick` 4, `picked` 3, `dock` 3, `docked` 2. Number of merges: 3.

Each word starts as its characters followed by `</w>`. Each step counts the pairs of neighbouring symbols, each as many times as its word occurs, and merges the most frequent pair. A tie goes to the smallest pair: compare the left symbols, and when they are equal the right ones, as Python compares tuples of strings.

| Step | Most frequent pairs (count) | Merge | Words after the merge (counts) |
|---|---|---|---|
| 1 | (`c`, `k`): 12 | `c` + `k` → `ck` | `p i ck </w>` 4, `p i ck e d </w>` 3, `d o ck </w>` 3, `d o ck e d </w>` 2 |
| 2 | (`ck`, `</w>`), (`i`, `ck`), (`p`, `i`): 7 | `ck` + `</w>` → `ck</w>` | `p i ck</w>` 4, `p i ck e d </w>` 3, `d o ck</w>` 3, `d o ck e d </w>` 2 |
| 3 | (`p`, `i`): 7 | `p` + `i` → `pi` | `pi ck</w>` 4, `pi ck e d </w>` 3, `d o ck</w>` 3, `d o ck e d </w>` 2 |

The rules in the order learned: 1. (`c`, `k`), 2. (`ck`, `</w>`), 3. (`p`, `i`).
<!-- /generated -->

The pair (`c`, `k`) is in every word, so in step 1 it has 4 + 3 + 3 + 2 = 12. In step 2 three pairs have 7 each: (`ck`, `</w>`) in `pick` and `dock`, and (`i`, `ck`) and (`p`, `i`) in `pick` and `picked`. (`ck`, `</w>`) wins, because "ck" comes before "i" and "p". The pair (`ck`, `</w>`) appeared only after step 1, so without counting again it could not be found. After step 3 the word `pick` has only two symbols, `pi` and `ck</w>`.

## Encoding a new word

The rules in the order learned are the tokenizer. A word is split into its characters and `</w>`, and then the rules are applied one by one, each over the whole word, just as in learning.

<!-- generated:encode-trace example=encode_worked lang=en -->
The rules in order: 1. (`c`, `k`), 2. (`ck`, `</w>`), 3. (`p`, `i`). Words: `picking`, `dock`.

Split the word into its characters and `</w>`, then apply the rules one by one, each over the whole word, from left to right.

| Word | Step | Changes the word | Symbols |
|---|---|---|---|
| `picking` | split into characters | — | `p i c k i n g </w>` |
| | 1. (`c`, `k`) | yes | `p i ck i n g </w>` |
| | 2. (`ck`, `</w>`) | no | `p i ck i n g </w>` |
| | 3. (`p`, `i`) | yes | `pi ck i n g </w>` |
| `dock` | split into characters | — | `d o c k </w>` |
| | 1. (`c`, `k`) | yes | `d o ck </w>` |
| | 2. (`ck`, `</w>`) | yes | `d o ck</w>` |
| | 3. (`p`, `i`) | no | `d o ck</w>` |

Tokens: `picking` → `pi`, `ck`, `i`, `n`, `g`, `</w>`; `dock` → `d`, `o`, `ck</w>`.
<!-- /generated -->

The word `picking` was not among the words the tokenizer learned from, but it still splits into known pieces and single letters. In `picking` no `</w>` follows `ck`, so rule 2 changes nothing. A character that no rule mentions, e.g. "ż" in a tokenizer learned on English text, stays a token of its own.

The order of the rules matters, because a later rule may need a symbol made by an earlier one: (`ck`, `</w>`) needs `ck`. Another order, or looking for the longest known piece, gives other tokens than the ones the model learned on.

Applying every rule in order is simple but slow, because with 2000 rules every word goes through all of them. The course package's tokenizer (`introai.language.bpe`) jumps straight to the next rule that changes the word, and gives the same tokens.

## Characters and bytes

In this lesson the starting symbols are characters, that is Python strings. The tokenizers of large models often start from the bytes of the UTF-8 encoding. In it a letter without diacritics takes one byte, and "ą", "ł" or "ż" take two. Radford et al. (2019) described such a byte-level tokenizer for the GPT-2 model.

A byte-level tokenizer starts from 256 symbols, one for each possible byte. So it never meets an unknown symbol: every text in every language, emoji included, is a sequence of bytes. The price is length. A Polish letter with a diacritic starts as two symbols, and only merges can join them. If the tokenizer learned mostly from English text, there are few merges for Polish letters, and Polish words fall apart into more pieces.

## The language tax

The number of tokens per word depends on the language of the text and on the text the tokenizer learned from. A tokenizer learned on English knows English words and endings. It splits Polish words, with their diacritics and many forms, into small pieces. Petrov et al. (2023) compared the tokenizers of well-known models on the same text translated into many languages. The tokenized lengths differed between languages by up to 15 times.

This has practical effects:

- services with large language models charge per token, so the same content costs more in a language that gives more tokens;
- the context window, that is how much text a model sees at once, is counted in tokens, so less content fits into it in such a language;
- a longer sequence of tokens takes longer to process.

How do we measure it? The tokens of the same content are the number of words times the mean number of tokens per word. Tokens per word must be measured on text the tokenizer did not see in learning, because it does better on its own training text. An example: the same manual has 30 words in Polish and 40 in English. The tokenizer gives 3.5 tokens per Polish word and 1.5 tokens per English word. The Polish version has 30 · 3.5 = 105 tokens and the English one 40 · 1.5 = 60. So the Polish one costs 105 / 60 = 1.75 times as many tokens, although it has fewer words. The notebook measures the same on the course texts.

## Tokens in a language model

The n-gram model of lesson 9.1 can count tokens instead of words. A sentence then becomes a sequence of pieces of words, and three things change in the model:

- unknown words almost vanish, because a new word splits into known pieces;
- a context of *n* − 1 tokens covers fewer words, because a word has more than one token on average;
- the model can write a word that is not in the data, by joining pieces in a new way. Sometimes it is a correct form the model has not seen, more often a meaningless word.

The notebook measures all three.

## Limitations

- **A small text and characters.** The tokenizer learns on the course texts: about 80 thousand words in Polish and 100 thousand in English. The tokenizers of large models learn on huge collections of text in many languages and often start from bytes.
- **Splitting the text into words is simplified.** The tokenizers of large models first split the text by their own rules (spaces, punctuation, digits) and often attach the space to the beginning of a word instead of an end-of-word marker. Here the words come from the function `words` of lesson 9.1, which lowercases the letters and skips digits.
- **BPE knows no grammar.** The pieces are frequent, not meaningful. They need not be stems or endings: the course's Polish tokenizer splits "robotem" into `robo` and `tem`, not into "robot" and "em".
- **The tie rule is a convention.** Another rule gives slightly different merge rules on a small text.

## Pseudocode

```text
function PAIR-COUNTS(words) returns {pair: count}
    counts ← an empty map
    for each (symbols, count) in words
        for each pair of neighbouring symbols (left, right) in symbols
            counts[(left, right)] ← counts[(left, right)] + count     ▷ 0 when not there yet
    return counts

function MERGE-PAIR(symbols, pair) returns symbols
    out ← an empty list; i ← 0
    while i < length(symbols)
        if i + 1 < length(symbols) and (symbols[i], symbols[i + 1]) = pair then
            append symbols[i] + symbols[i + 1] to out; i ← i + 2     ▷ occurrences never overlap
        else
            append symbols[i] to out; i ← i + 1
    return out

function LEARN-BPE(word-counts, merges) returns a list of rules
    if merges < 0 then error
    words ← {the characters of w followed by END-OF-WORD: count} for each (w, count)
    rules ← an empty list
    repeat merges times
        counts ← PAIR-COUNTS(words)                    ▷ again after every merge
        if counts is empty then stop                   ▷ every word is one symbol
        best ← the pair with the largest count; ties: the smallest pair
        append best to rules
        replace each symbols in words by MERGE-PAIR(symbols, best)
    return rules

function ENCODE(word, rules) returns tokens
    symbols ← the characters of word followed by END-OF-WORD
    for each rule in rules, in order
        symbols ← MERGE-PAIR(symbols, rule)
    return symbols
```

## Trace it by hand

The worked examples are in the text above: three merges on words from a log, the splitting of two words and the arithmetic of the language tax.

### Your turn

**1. Merges.** Write down the first three merge rules.

<!-- generated:bpe-trace example=bpe_exercise lang=en show=inputs -->
Words from a robot's log and their counts: `dock` 5, `docks` 2, `stock` 3, `stocks` 2, `sock` 1. Number of merges: 3.
<!-- /generated -->

**2. Splitting a word.** Split the word into tokens.

<!-- generated:encode-trace example=encode_exercise lang=en show=inputs -->
The rules in order: 1. (`o`, `c`), 2. (`oc`, `k`), 3. (`k`, `s`), 4. (`d`, `oc`). Words: `docks`.
<!-- /generated -->

**3. The language tax.** A robot's manual has 45 words in Polish and 56 in English. The tokenizer gives 4 tokens per Polish word and 1.25 tokens per English word on average. How many times as many tokens does the Polish version have as the English one?

Fill in `task.py`:

- `MERGES`: the first three rules of item 1, in the order learned, as a tuple of pairs of strings;
- `TOKENS`: the tokens of the word of item 2 as a tuple of strings, with `</w>` wherever it ends up;
- `TOKEN_RATIO`: the number of tokens of the Polish version divided by the number of tokens of the English version, from item 3.

## Properties

| Property | BPE on characters |
|---|---|
| Unknown symbols | only characters that were not in the training text; none in byte-level BPE |
| Word → tokens | always the same tokens for the same rules |
| Reversibility | the tokens joined together, without `</w>`, give the word back |
| Number of merges | the designer's choice: more merges give fewer tokens per word and a larger token vocabulary |
| Token vocabulary | the characters of the training text and at most one new symbol per merge |
| Cost of learning (the simple version) | every merge counts the pairs in all words again |

## Common mistakes

1. **Each word once.** `pair_counts` counts the pairs of each word once, not as many times as the word occurs. A word that occurs a hundred times in the text then weighs as much as a word used once.
2. **Merging text instead of symbols.** `merge_pair` joins the symbols with spaces and replaces the text of the pair. Then `ca b` with the pair (`a`, `b`) becomes `cab`, although there is no symbol `a` in it.
3. **Merging from the right.** `merge_pair` scans the symbols from the end, so `a a a` with the pair (`a`, `a`) gives `a aa` instead of `aa a`.
4. **The first pair found wins a tie.** `learn_bpe` takes the pair it found first when there is a tie, so the result depends on the order of the words.
5. **Counting the pairs once.** `learn_bpe` counts the pairs once, before the first merge. It then never sees the pairs of new symbols, such as (`ck`, `</w>`), and still takes pairs that a merge removed for frequent.
6. **No end-of-word marker.** `learn_bpe` splits words into characters only, without `</w>`. A piece at the end of a word is then no different from the same piece inside a word, and the word boundaries cannot be recovered from the tokens.
7. **The longest known piece.** `encode` cuts the word from the left into the longest pieces the rules make, instead of applying the rules one by one. This gives other tokens than the ones the model learned on.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Write the rules as a tuple of pairs of strings, e.g. `(("x", "y"), ("xy", "z"))` for two rules, and the tokens as a tuple of strings, e.g. `("ab", "c</w>")`. Round the ratio to three decimal places. The tests compare the rules and the tokens exactly, and the ratio within 0.002.

### Part B: implementation

Implement four functions in `task.py`, following the pseudocode:

- `pair_counts(words)`: a dict {(left, right): count};
- `merge_pair(symbols, pair)`: a tuple of symbols after the merge;
- `learn_bpe(word_counts, merges)`: a list of rules in the order learned, each a tuple of two strings;
- `encode(word, rules)`: a list of tokens.

`words` is a dict {tuple of symbols: number of occurrences}, and `word_counts` is a dict {word: number of occurrences}. `END_OF_WORD` is already defined in `task.py`. No function changes what it is given.

The tests check:

- `END_OF_WORD`: the same string as in the course;
- `pair_counts`: the weight of the words, the same pair in two words, two pairs (`a`, `a`) in `a a a`, words of one symbol and the first step of the worked example;
- `merge_pair`: several occurrences of the pair, `a a a` and `a a a a`, comparing whole symbols (`ca b`), a word without the pair and a list instead of a tuple;
- `learn_bpe`: your `pair_counts` and `merge_pair` first, then the end-of-word marker, a tie in which the first pair found, the largest and the smallest are different, counting the pairs again after a merge, the worked example, 0 merges, an error for a negative number of merges and the end of learning when every word is one symbol;
- `encode`: your `merge_pair` first, then the worked example, a character no rule mentions, no rules, and a case in which the order of the rules gives other tokens than the longest known piece; and that the tokens of every word of the service reports join back into that word;
- that your `learn_bpe` learns the same 100 rules as the course's tokenizer on the words of the Polish and English service reports, and that `encode` splits each of those words the same way;
- that the functions do not change what they are given.

`task.py` imports nothing from the course package.

### How to check

From the repository root:

```bash
uv run pytest modules/09_modern_ai/03_tokenization
```

Start with `pair_counts` and `merge_pair`, then write `learn_bpe` and `encode`.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain what `</w>` is for and why the pairs must be counted again after each merge.
- You can explain what decides how many tokens the same content has in different languages.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Measurements on the course texts.** The tests compare your functions with the course on the words of the service reports, of which there are about 40 in each language. On the course texts the notebook uses the faster tokenizer of the package (`introai.language.bpe`), which it first compares with your functions.
- **Speed.** The simple version of `learn_bpe` counts the pairs in all words after every merge. On 9000 words and 2000 merges this would take a long time. The tests do not measure time.
- **Your conclusions.** The tests do not judge what the measurements mean for the users of different languages. That is what the review questions are for.
- **Getting around the import ban.** The test catches an ordinary import from the `reference` modules, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. Your BPE on the service reports: 30 merges from the words of the Polish and English reports, the first rules, the tokens of the forms "naprawiłem" and "naprawiłam", and tokens per word.
2. A check: the package's tokenizer against your functions on the words of the reports, with 100 merges.
3. Tokens per word against the number of merges (0 to 2000) on the course texts, for the text in each language with a tokenizer learned in the same and in the other language.
4. The language tax: how many tokens the whole course text has in Polish and in English at 1000 merges.
5. Inflection: forms of the Polish words "robot" and "naprawić" (to repair), and "przeszukiwanie" and "searching", in both tokenizers.
6. Tokens in the n-gram model: unknown words against unknown tokens, samples of the model at *n* = 3 and 5 turned back into words, and the share of made-up words.
7. Your turn: another number of merges, a tokenizer learned on both languages together, or other words.

## Review questions

1. What would change if the tokenizer did not add the end-of-word marker? Use an example from the service reports.
2. Why does a tokenizer learned on English text split Polish words into many pieces? What does it mean for a Polish user of a paid service with a limited context window?
3. Why does the n-gram model on tokens have almost no unknown tokens, and what does it lose?
4. Why does a byte-level tokenizer never meet an unknown character, and why does a Polish letter cost more in it than an English one?
5. A company chooses a tokenizer for an assistant that is to talk in Polish. What must be measured before choosing, and on what text?

## If you get stuck

<details>
<summary>Hint 1: pair_counts</summary>

Start from an empty dict `counts`. For each `symbols, count` in `words.items()` go over the neighbouring symbols: `zip(symbols, symbols[1:])` gives tuples `(left, right)`. Add `count` to `counts[(left, right)]`, not 1. A word of one symbol gives no pair.

</details>

<details>
<summary>Hint 2: merge_pair</summary>

Move an index `i` from the left. When `symbols[i]` and `symbols[i + 1]` are the pair, add their join to the result and move `i` by 2. Otherwise add `symbols[i]` and move `i` by 1. Compare symbols, not text: do not join everything into one string.

</details>

<details>
<summary>Hint 3: learn_bpe</summary>

Build `words = {tuple(word) + (END_OF_WORD,): count ...}`. In a loop compute `counts = pair_counts(words)` and stop when it is empty. The most frequent pair, the smallest on a tie, is `min(counts, key=lambda pair: (-counts[pair], pair))`. Record it, then build a new dict `words` in which every word went through `merge_pair`.

</details>

<details>
<summary>Hint 4: encode</summary>

Start from `tuple(word) + (END_OF_WORD,)` and, for each rule in turn, replace the symbols by `merge_pair(symbols, rule)`. Return a list at the end. Do not look for the longest piece: the order of the rules decides the tokens.

</details>

## What to remember

- A language model sees tokens. Their choice decides how many unknown words the model has, how long sentences are and how much a text costs.
- BPE starts from characters and joins the most frequent pair, counting the pairs again after every merge. Frequent words become one token and rare ones split into pieces, so unknown words almost vanish.
- A tokenizer is a list of rules in the order learned. A new word is split by applying them one by one.
- The number of tokens depends on the language and on the text the tokenizer learned from. A language that is rare in that text pays more: a higher bill, less content in the context window, longer processing.
- BPE pieces are frequent, not meaningful: they need not match stems or endings.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/09_modern_ai/03_tokenization/](../../../solutions/09_modern_ai/03_tokenization/).
- The optional lesson [9.4 Evaluating AI answers](../04_evaluating_ai_answers/README.md) shows how to check a system's answers against a source of truth and how to score them so that "I don't know" does not lose to guessing.

## References

- P. Gage, "A new algorithm for data compression", *The C Users Journal* 12(2), 1994, pp. 23–38.
- R. Sennrich, B. Haddow, A. Birch, "Neural machine translation of rare words with subword units", *Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics*, 2016, pp. 1715–1725.
- A. Radford, J. Wu, R. Child, D. Luan, D. Amodei, I. Sutskever, "Language models are unsupervised multitask learners", OpenAI technical report, 2019.
- A. Petrov, E. La Malfa, P. H. S. Torr, A. Bibi, "Language model tokenizers introduce unfairness between languages", *Advances in Neural Information Processing Systems 36 (NeurIPS)*, 2023; arXiv:2305.15425.
