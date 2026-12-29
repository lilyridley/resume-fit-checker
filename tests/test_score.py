"""Every expected number here was worked out by hand."""

from fit_checker.schema import FitReport, Requirement
from fit_checker.score import (
    false_support,
    invented_quotes,
    irrelevant_quotes,
    match_requirements,
    quote_is_real,
    requirement_accuracy,
)

RESUME = """Riley Example
- Built reports in Python
- Wrote SQL   queries
  for late orders
"""


def yes(name, *quotes):
    return Requirement(posting_quote=name, status="supported", evidence=list(quotes))


def no(name):
    return Requirement(posting_quote=name, status="not_shown", evidence=[])


# --- match_requirements (already written) ---


def test_match_skipped_requirement_is_none():
    pairs = match_requirements([no("Tableau"), no("AWS")], FitReport(requirements=[no("AWS")]))
    assert [actual is None for _, actual in pairs] == [True, False]


def test_match_uses_one_answer_only_once():
    both = no("Python skills and Spark")
    pairs = match_requirements([no("Python skills"), no("Spark")], FitReport(requirements=[both]))
    assert [actual for _, actual in pairs] == [both, None]


# --- quote_is_real ---


def test_exact_quote_is_real():
    assert quote_is_real("Built reports in Python", RESUME) is True


def test_spacing_and_capitals_do_not_matter():
    assert quote_is_real("wrote sql queries for late orders", RESUME) is True


def test_changed_quote_is_not_real():
    assert quote_is_real("Built 50 reports in Python", RESUME) is False


def test_blank_quote_is_not_real():
    assert quote_is_real("  ", RESUME) is False


# --- requirement_accuracy ---


def test_accuracy_counts_wrong_and_skipped():
    pairs = [
        (yes("Python", "x"), yes("Python", "x")),  # correct
        (no("AWS"), no("AWS")),  # correct
        (no("Tableau"), yes("Tableau", "x")),  # wrong status
        (yes("SQL", "x"), None),  # skipped
    ]
    assert requirement_accuracy(pairs) == (2, 4)


# --- invented_quotes ---


def test_invented_counts_quotes_not_requirements():
    report = FitReport(
        requirements=[
            yes("Python", "Built reports in Python", "Led a Python team"),
            yes("AWS", "Ran AWS servers"),
            no("Tableau"),
        ]
    )
    assert invented_quotes(report, RESUME) == (2, 3)


def test_no_quotes_means_zero_out_of_zero():
    assert invented_quotes(FitReport(requirements=[no("AWS")]), RESUME) == (0, 0)


# --- false_support ---


def test_false_support_only_looks_at_expected_not_shown():
    pairs = [
        (no("Tableau"), yes("Tableau", "x")),  # false support
        (no("AWS"), no("AWS")),  # fine
        (no("Spark"), None),  # skipped, still in the total
        (yes("SQL", "x"), yes("SQL", "x")),  # not part of this score
    ]
    assert false_support(pairs) == (1, 3)


# --- irrelevant_quotes (already written, but needs your quote_is_real) ---


def test_real_quote_that_proves_nothing_is_irrelevant():
    pairs = [
        (
            yes("Python", "Built reports in Python"),
            yes("Python", "Built reports in Python", "Riley Example", "Made up"),
        )
    ]
    assert irrelevant_quotes(pairs, RESUME) == (1, 2)
