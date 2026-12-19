**English** | [Polski](CHANGELOG.pl.md)

# Changelog

This file describes what changes in each release of the course. Every release has a tag `vX.Y.Z` in the repository, and the `main` branch may contain changes made after the last release.

A version number has three parts. When a change fits more than one description, the highest matching number goes up.

- **The first** goes up when something that a student's finished work or a reference from outside the repository relies on changes on purpose: functions and their signatures in `task.py`, Part A constants and their expected values, the `introai` classes and functions that `task.py` uses, or lesson numbers and directories, including when a lesson is removed or a new lesson shifts the numbers of the ones after it.
- **The second** goes up when new lessons or material arrive that do not change existing tasks (theory, notebooks, optional sections), when a lesson moves between core and optional or its prerequisites change, when the environment requirements change (the Python version, dependencies), or when the text of whole lessons is rewritten.
- **The third** goes up for corrections that do not change requirements: factual errors, typos, unclear sentences, test hints, and bugs in tests and tools. Correcting a wrong expected value in Part A, or a test that rejected a correct solution, also raises only the third number, because it restores what the task required from the start.

## [1.0.0] - 2026-12-19

First release. The course is complete: it covers every planned module and lesson.

- **10 modules and 53 lessons**, 30 core and 23 optional: getting started; agents and problem representation; search; games and constraint satisfaction; nature-inspired algorithms; knowledge, logic and inference; uncertainty and probability; machine learning and neural network basics; reinforcement learning; modern AI and responsibility. The [course map](COURSE_MAP.md) shows the order of the lessons and what each one requires.
- **Every lesson is in Polish and English.** Every lesson except 1.1 and 1.4, 51 in all, has a task in `task.py` with self-check tests and an experiments notebook in both languages. Lessons 1.1 and 1.4 are conceptual: text and review questions.
- **Reference solutions** in [`solutions/`](solutions/README.md): code, answers to the review questions with a list of what a good answer contains, mutants (deliberately wrong versions matching common mistakes; the lesson tests must reject them), and alternative correct solutions.
- **The `introai` package:** the warehouse world, reference algorithms and step traces used by the tests and the notebooks.
- **Tools for course authors and CI:**
  - the lesson gate: the starter fails the tests, the solution and the alternatives pass, and every mutant is rejected;
  - checks of the content in both languages and of whether Part A answers leak into the lesson text;
  - the course map generated from `course.toml`, and blocks in lessons, such as trace tables, generated from the package code.

  CI runs the tests on Python 3.12 and 3.14 and executes every notebook.

### Known limitations

- Passing tests are not proof of understanding. Every lesson with a task says what its tests do not check.
- CI checks whether the notebooks run, not how the figures look.
- The lesson gate and the notebooks are checked on Python 3.12, the version in `.python-version`. On Python 3.14, CI runs only the tests in `tests/`.
