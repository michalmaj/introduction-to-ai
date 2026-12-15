"""Language models and their limits (module 9).

- ``text``: tokens, the special tokens START, END and UNKNOWN, vocabularies;
- ``reports``: the service register of lesson 6.6, the service reports the course
  generated from it, the facts a text states and measurements of generated samples;
- ``texts``: the frozen lesson texts of modules 0–8 in Polish and English;
- ``ngram``: a fast n-gram model with backoff for the experiments;
- ``bpe``: byte pair encoding on characters, fast enough for the course texts;
- ``answers``: warehouse questions with reference answers, prepared answers and two
  answering systems that give a confidence;
- ``examples``: the worked examples and Part A exercises.

Reference versions of what the student writes live in ``introai.language.reference``.
"""
