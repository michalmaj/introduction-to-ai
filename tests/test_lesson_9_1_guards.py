"""Regression guards for lesson 9.1: what a student sees when perplexity mishandles a zero."""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
LESSON = "09_modern_ai/01_language_models"


@pytest.mark.parametrize("mutant", ["log_of_zero", "zero_found_at_the_end"])
def test_a_zero_in_perplexity_gets_the_rule_as_a_hint(run_lesson, mutant):
    source = (REPO / "solutions" / LESSON / "mutants" / f"{mutant}.py").read_text()
    output = run_lesson(LESSON, source, "test_perplexity_examples")
    assert "1 failed" in output
    assert "return math.inf at once" in output
    assert "Contexts are tuples" not in output
