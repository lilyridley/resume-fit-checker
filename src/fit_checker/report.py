"""Score the saved runs: python -m fit_checker.report --split dev"""

import argparse
import random
from collections import Counter

from . import score
from .evaluate import load_cases, load_runs
from .schema import FitReport, Requirement

CHECKERS = ["baseline", "v1", "v2"]
SCORES = ["accuracy", "invented", "false_support", "irrelevant"]


def score_run(run: dict, case: dict) -> tuple[dict, list[score.Pair]]:
    """Score one run. A failed run is an empty report, so nothing is found."""
    expected = [Requirement.model_validate(item) for item in case["requirements"]]
    report = FitReport.model_validate(run["report"] or {"requirements": []})
    pairs = score.match_requirements(expected, report)
    found = sum(actual is not None for _, actual in pairs)
    return {
        "accuracy": score.requirement_accuracy(pairs),
        "invented": score.invented_quotes(report, case["resume"]),
        "false_support": score.false_support(pairs),
        "irrelevant": score.irrelevant_quotes(pairs, case["resume"]),
        "extra": len(report.requirements) - found,
    }, pairs


def add(counts: list[tuple[int, int]]) -> tuple[int, int]:
    return sum(top for top, _ in counts), sum(bottom for _, bottom in counts)


def show(counts: tuple[int, int]) -> str:
    top, bottom = counts
    return f"{top}/{bottom} ({top / bottom:.0%})" if bottom else "0/0"


def difference(first: dict, second: dict) -> tuple[float, float, float]:
    """Accuracy of second minus first, with a 95% bootstrap interval.

    Resamples whole cases, because requirements in one case are related.
    """

    def gap(names: list[str]) -> float:
        a_top, a_bottom = add([first[name] for name in names])
        b_top, b_bottom = add([second[name] for name in names])
        return b_top / b_bottom - a_top / a_bottom

    names = sorted(first)
    rng = random.Random(0)
    gaps = sorted(gap(rng.choices(names, k=len(names))) for _ in range(10_000))
    return gap(names), gaps[249], gaps[9_749]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "held_out", "all"], default="dev")
    args = parser.parse_args()
    cases = {case["name"]: case for case in load_cases(args.split)}

    print("| Checker | Runs | Failed | Accuracy | Invented quotes | False support "
          "| Irrelevant quotes | Extra | Cost |")
    print("|---|---|---|---|---|---|---|---|---|")
    accuracy_by_case = {}
    mistakes = {}

    for checker in CHECKERS:
        runs = [run for run in load_runs(checker) if run["case"] in cases]
        if not runs:
            continue
        scored = [(run, *score_run(run, cases[run["case"]])) for run in runs]
        cells = [show(add([scores[name] for _, scores, _ in scored])) for name in SCORES]
        failed = sum(run["error"] is not None for run in runs)
        extra = sum(scores["extra"] for _, scores, _ in scored)
        cost = sum(run["cost_usd"] for run in runs)
        print(f"| {checker} | {len(runs)} | {failed} | {' | '.join(cells)} | {extra} | ${cost:.2f} |")

        accuracy_by_case[checker] = {
            name: add([scores["accuracy"] for run, scores, _ in scored if run["case"] == name])
            for name in {run["case"] for run in runs}
        }
        mistakes[checker] = Counter(
            (run["case"], expected.posting_quote, expected.status,
             actual.status if actual else "missing")
            for run, _, pairs in scored
            for expected, actual in pairs
            if actual is None or actual.status != expected.status
        )

    v1, v2 = accuracy_by_case.get("v1", {}), accuracy_by_case.get("v2", {})
    if v1 and v1.keys() == v2.keys():
        middle, low, high = difference(v1, v2)
        print(f"\nv2 minus v1 accuracy: {middle:+.1%} (95% interval {low:+.1%} to {high:+.1%}, "
              f"{len(v1)} cases)")

    for checker, found in mistakes.items():
        print(f"\nMistakes by {checker}:")
        for (case, quote, wanted, got), times in sorted(found.items()):
            print(f"  {case}: {quote!r} should be {wanted}, got {got} (x{times})")
        if not found:
            print("  none")


if __name__ == "__main__":
    main()
