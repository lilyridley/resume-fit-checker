"""Run a checker on the test cases and save every answer.

python -m fit_checker.evaluate baseline
python -m fit_checker.evaluate v1 --split dev --repeats 1 --live
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

from . import agent, baseline
from .cases import CASES

ROOT = CASES.parent
RESULTS = ROOT / "results"


def load_cases(split: str) -> list[dict]:
    cases = []
    for folder in sorted(path for path in CASES.iterdir() if path.is_dir()):
        expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
        if split in ("all", expected["split"]):
            cases.append(
                {
                    "name": folder.name,
                    "split": expected["split"],
                    "requirements": expected["requirements"],
                    "resume": (folder / "resume.txt").read_text(encoding="utf-8"),
                    "posting": (folder / "posting.txt").read_text(encoding="utf-8"),
                }
            )
    return cases


def prompt_text(checker: str) -> str:
    if checker == "baseline":
        return ""
    return (ROOT / "prompts" / f"{checker}.txt").read_text(encoding="utf-8")


def fingerprint(text: str) -> str:
    """A short ID that changes whenever the prompt changes."""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def load_runs(checker: str) -> list[dict]:
    """Return saved runs made with the current version of the prompt."""
    path = RESULTS / f"{checker}.jsonl"
    if not path.exists():
        return []
    runs = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    current = fingerprint(prompt_text(checker))
    return [run for run in runs if run["prompt_id"] == current]


def run_checker(checker: str, case: dict, prompt: str) -> agent.Outcome:
    if checker == "baseline":
        return agent.Outcome(baseline.check(case["resume"], case["posting"]), None, 0.0)
    return agent.check(case["resume"], case["posting"], prompt)


def evaluate(checker: str, split: str, repeats: int, max_cost: float) -> None:
    prompt = prompt_text(checker)
    done = {(run["case"], run["repeat"]) for run in load_runs(checker)}
    spent = 0.0
    RESULTS.mkdir(exist_ok=True)

    for repeat in range(1, repeats + 1):
        for case in load_cases(split):
            if (case["name"], repeat) in done:
                continue
            if spent >= max_cost:
                sys.exit(f"Stopped at the ${max_cost:.2f} limit. Finished runs are saved.")

            outcome = run_checker(checker, case, prompt)
            if outcome.error and outcome.cost_usd == 0:
                # Nothing was billed, so this is a setup problem, not a wrong answer.
                sys.exit(f"Stopped, nothing saved for this run: {outcome.error}")

            spent += outcome.cost_usd
            run = {
                "case": case["name"],
                "split": case["split"],
                "repeat": repeat,
                "prompt_id": fingerprint(prompt),
                "model": None if checker == "baseline" else agent.MODEL,
                "effort": None if checker == "baseline" else agent.EFFORT,
                "cost_usd": outcome.cost_usd,
                "error": outcome.error,
                "report": outcome.report.model_dump() if outcome.report else None,
            }
            with open(RESULTS / f"{checker}.jsonl", "a", encoding="utf-8") as file:
                file.write(json.dumps(run) + "\n")
            print(f"{case['name']} run {repeat}: {outcome.error or 'ok'} (${spent:.3f} so far)")

    print(f"Finished. This command cost about ${spent:.3f}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checker", choices=["baseline", "v1", "v2"])
    parser.add_argument("--split", choices=["dev", "held_out", "all"], default="all")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-cost", type=float, default=1.00, help="US dollars")
    parser.add_argument("--live", action="store_true", help="allow paid Claude calls")
    args = parser.parse_args()

    if args.checker != "baseline":
        if not args.live:
            sys.exit("This would cost money. Add --live to allow it.")
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("ANTHROPIC_API_KEY is not set.")
    evaluate(args.checker, args.split, args.repeats, args.max_cost)


if __name__ == "__main__":
    main()
