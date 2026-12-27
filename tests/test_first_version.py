from pathlib import Path

import pytest
from pydantic import ValidationError

from fit_checker.baseline import check
from fit_checker.schema import Requirement

CASE = Path(__file__).parent.parent / "cases" / "01_sample"


def run_sample():
    resume = (CASE / "resume.txt").read_text(encoding="utf-8")
    posting = (CASE / "posting.txt").read_text(encoding="utf-8")
    return resume, {r.posting_quote: r for r in check(resume, posting).requirements}


def test_finds_all_five_requirements():
    _, results = run_sample()
    assert len(results) == 5


def test_missing_skill_is_not_shown():
    _, results = run_sample()
    assert results["Experience with Tableau"].status == "not_shown"


def test_every_quote_is_really_in_the_resume():
    resume, results = run_sample()
    for item in results.values():
        assert all(quote in resume for quote in item.evidence)


def test_supported_without_a_quote_is_rejected():
    with pytest.raises(ValidationError):
        Requirement(posting_quote="SQL", status="supported", evidence=[])


def test_not_shown_with_a_quote_is_rejected():
    with pytest.raises(ValidationError):
        Requirement(posting_quote="SQL", status="not_shown", evidence=["Wrote SQL"])
