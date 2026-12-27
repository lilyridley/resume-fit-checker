"""Load the test cases and check your labels: python -m fit_checker.cases"""

import json
import sys
from pathlib import Path

CASES = Path(__file__).parents[2] / "cases"


def find_problems(expected: dict, resume: str, posting: str) -> list[str]:
    """Return one message for each unfinished or impossible label."""
    problems = []
    if not expected["requirements"]:
        problems.append("no requirements listed yet")

    for number, item in enumerate(expected["requirements"], start=1):
        where = f"requirement {number}"
        if item["posting_quote"] not in posting:
            problems.append(f"{where}: posting_quote is not in posting.txt")
        if item["reason"].strip() in ("", "TODO"):
            problems.append(f"{where}: reason is missing")
        if item["status"] not in ("supported", "not_shown"):
            problems.append(f"{where}: status must be supported or not_shown")
        if item["status"] == "supported" and not item["evidence"]:
            problems.append(f"{where}: supported needs at least one quote")
        if item["status"] == "not_shown" and item["evidence"]:
            problems.append(f"{where}: not_shown must have no quotes")
        for quote in item["evidence"]:
            if not quote.strip() or quote not in resume:
                problems.append(f"{where}: quote is not in resume.txt: {quote!r}")
    return problems


def main() -> None:
    folders = sorted(path for path in CASES.iterdir() if path.is_dir())
    finished = 0
    for folder in folders:
        try:
            expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            print(f"{folder.name}: expected.json is not valid JSON ({error})")
            continue
        resume = (folder / "resume.txt").read_text(encoding="utf-8")
        posting = (folder / "posting.txt").read_text(encoding="utf-8")

        problems = find_problems(expected, resume, posting)
        finished += not problems
        print(f"{folder.name}: {'ok' if not problems else ''}")
        for problem in problems:
            print(f"   {problem}")

    print(f"\n{finished} of {len(folders)} cases finished")
    sys.exit(finished != len(folders))


if __name__ == "__main__":
    main()
