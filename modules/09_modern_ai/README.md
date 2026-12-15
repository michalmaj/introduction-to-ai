**English** | [Polski](README.pl.md)

# Module 9 — Modern AI and responsibility

Large language models write texts, answer questions and translate. Every ingredient they are built from has already appeared in this course: conditional probabilities (module 6), learning from data and neural networks (module 7), and tuning with a reward (module 8). This module puts them together into a language model you write yourself: an n-gram model trained on robot service reports and on the lesson texts of this course. Then it asks what such a model knows and what it does not. How often does it write fluently, confidently and falsely? What does it copy from its data? How does it amplify imbalances that were already in the data? Finally it asks about people: who answers for a system's output, and where a person has to stay when working with it. Two optional lessons go further: how a model splits text into tokens, and how to score a system's answers so that "I don't know" does not lose to guessing.

## Module goals

After this module you will be able to:

- explain how a generative model differs from a classifier, and describe a language model as the distribution of the next word;
- implement an n-gram model with smoothing, temperature, generation and perplexity, and measure overfitting on Polish and English text;
- describe what a large language model has beyond an n-gram model, and what it shares with it;
- measure hallucination, copying of the training data and the amplification of imbalances by temperature, checking the model's reports against an independent register;
- explain why a model's confidence is no evidence of truth, and describe who answers for the output of an AI system;
- in the optional lesson 9.3, implement byte pair encoding and measure how many tokens the same content needs in Polish and in English;
- in the optional lesson 9.4, compare systems' answers with a source of truth, score them with a penalty for mistakes, and check whether their confidence is calibrated.

## Lessons

The module's lessons, their prerequisites and their status are in the [course map](../../COURSE_MAP.md).

Do the core lessons in order:

- **9.1** requires lessons 6.3 and 7.3. Your n-gram model learns to write service reports, and the experiments show how the length of the context and the temperature change the text, and why on the course's lesson texts the test perplexity grows as the model remembers more;
- **9.2** asks your model about particular robots. Your tools check its answers against the service register and measure copying and the share of feminine forms, and the lesson ends by asking who answers for what the system wrote.

The optional lessons require lesson 9.2 and can be done in either order:

- **[9.3 Tokenization](03_tokenization/README.md)**: you write byte pair encoding, and the experiments measure on the course texts how many tokens per word a Polish and an English tokenizer give, what Polish text costs in a tokenizer learned in English, and what happens to the n-gram model when it counts tokens instead of words;
- **[9.4 Evaluating AI answers](04_evaluating_ai_answers/README.md)**: you write exact match, token F1, a score with a penalty for mistakes and a calibration table, and the experiments show where these measures fail, how often your n-gram model is right, and when it should say "I don't know".

## The module's world

- **The service register** (lessons 9.1, 9.2 and 9.4): the 3000 robots of lesson 6.6, each with its symptoms and the right repair. In the course package it is `introai.language.reports.service_register()`.
- **The service reports** (lessons 9.1–9.4): 595 training and 304 test reports in `data/reports/`, in Polish and in English. The course generated them from the register, from templates. The course chose the share of reports written by women: for each report it drew the author's gender, a woman with probability 0.2. The reports are not real documents and contain no names.
- **The course's lesson texts** (lessons 9.1 and 9.3): a frozen copy of the lesson texts of modules 0–8 in `data/texts/`, about 9000 sentences in each language, with the same content in Polish and in English. The files' header names the version they come from and the cleaning rules.
- **Warehouse questions** (lesson 9.4): 50 questions with reference answers from the knowledge base of lesson 5.5 and from the service register, in the course package as `introai.language.answers`. For each question the course wrote five answers to evaluate from templates, so for each it is known in advance whether it is true.
- **Robot event logs** (examples to work by hand): short sequences of the events `start`, `pick`, `charge` and `dock`, and in lesson 9.3 English words from such logs.

The lessons of module 9 introduce their own world, and refer to earlier modules only for comparison.

## What this module does not cover

This module does not run or tune real large language models, and it does not build neural language models in code. Everything you compute, you compute with an n-gram model and your own tokenizer, which can be fully checked, and large models are described in words, with sources. For more on language models see e.g. D. Jurafsky, J. H. Martin, *Speech and Language Processing*, 3rd ed. draft (the chapter on n-grams and the later chapters on neural networks and Transformers), and S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, chapters 23 and 24.

## At the end of the course

This is the course's last module. The questions the course asked along the way come together here: how to represent a problem, how to search for a solution, how to reason under uncertainty, how to learn from data and from rewards. Module 9 adds one more: what all this means for the people who use such systems and answer for them.
