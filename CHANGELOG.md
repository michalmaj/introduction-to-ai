**English** | [Polski](CHANGELOG.pl.md)

# Changelog

This file describes what changes in each release of the course. Every release has a tag `vX.Y.Z` in the repository, and the `main` branch may contain corrections made after the last release.

A version number has three parts:

- **the first** goes up when something changes that a student's finished work or an outside reference relies on: the requirements of an existing task (functions and their signatures in `task.py`, Part A constants and their answers) or lesson numbers and directories;
- **the second** goes up when new lessons or material arrive that do not change existing tasks (theory, notebooks, optional sections), or when the text gets a larger revision;
- **the third** goes up for corrections that do not change requirements: factual errors, typos, unclear wording, test hints, and bugs in tests and tools.

## [1.0.0] - 2026-12-19

First release. The course covers the whole approved scope.

- **10 modules and 53 lessons**, 30 core and 23 optional: getting started; agents and problem representation; search; games and constraint satisfaction; nature-inspired algorithms; knowledge, logic and inference; uncertainty and probability; machine learning and neural network basics; reinforcement learning; modern AI and responsibility. The [course map](COURSE_MAP.md) shows the order of the lessons and what each one requires.
- **Every lesson is in Polish and English.** 51 of them have a task in `task.py` with self-check tests and an experiments notebook in both languages. Lessons 1.1 and 1.4 are conceptual: text and questions.
- **Reference solutions** in [`solutions/`](solutions/README.md): code, answers to the questions with a list of what a good answer contains, mutants (deliberately wrong versions matching common mistakes, which the lesson tests must reject), and alternative correct solutions.
- **The `introai` package:** the warehouse world, reference algorithms and step traces used by the tests and the notebooks.
- **Authoring tools and CI:**
  - the lesson gate: the starter fails the tests, the solution and the alternatives pass, and every mutant is rejected;
  - a check of the content in both languages and a check that Part A answers do not leak into the lesson text;
  - the course map generated from `course.toml`, and blocks in lessons, such as trace tables, generated from the package code.

  CI runs the tests on Python 3.12 and 3.14 and executes every notebook.

### Known limitations

- Passing tests are not proof of understanding. Every lesson with a task says what its tests do not check.
- CI checks that the notebooks run, not how the figures look.
- The lesson gate and the notebooks are checked on Python 3.12, the version in `.python-version`. On Python 3.14, CI runs only the tests in `tests/`.
