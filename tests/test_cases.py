from fit_checker.cases import find_problems

RESUME = "- Wrote SQL queries"
POSTING = "- SQL\n- Tableau"


def label(**changes):
    item = {
        "posting_quote": "SQL",
        "status": "supported",
        "evidence": ["Wrote SQL queries"],
        "reason": "The resume says so.",
    }
    return {"requirements": [item | changes]}


def test_good_label_has_no_problems():
    assert find_problems(label(), RESUME, POSTING) == []


def test_mistyped_quote_is_caught():
    problems = find_problems(label(evidence=["Wrote SQL querys"]), RESUME, POSTING)
    assert len(problems) == 1 and "not in resume.txt" in problems[0]


def test_unfinished_label_is_caught():
    problems = find_problems(
        label(status="TODO", evidence=[], reason="TODO"), RESUME, POSTING
    )
    assert len(problems) == 2


def test_not_shown_with_a_quote_is_caught():
    problems = find_problems(label(status="not_shown"), RESUME, POSTING)
    assert problems == ["requirement 1: not_shown must have no quotes"]
