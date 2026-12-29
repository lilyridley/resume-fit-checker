from fit_checker.report import add, difference, score_run

CASE = {
    "resume": "Wrote SQL",
    "requirements": [
        {"posting_quote": "SQL", "status": "supported", "evidence": ["Wrote SQL"]},
        {"posting_quote": "AWS", "status": "not_shown", "evidence": []},
    ],
}


def test_failed_run_gets_no_credit():
    scores, _ = score_run({"report": None}, CASE)
    assert scores["accuracy"] == (0, 2)


def test_counts_are_added_before_dividing():
    assert add([(1, 2), (0, 10)]) == (1, 12)


def test_identical_checkers_have_no_difference():
    same = {"a": (1, 2), "b": (3, 4)}
    assert difference(same, same) == (0, 0, 0)
