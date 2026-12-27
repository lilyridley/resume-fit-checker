"""Label cases by answering questions in the terminal.

python -m fit_checker.label       label everything unfinished
python -m fit_checker.label 03    redo case 03
"""

import json
import sys

from .cases import CASES


def resume_lines(resume: str) -> list[str]:
    """Return the non-empty resume lines without their '- ' bullets."""
    return [line.strip().removeprefix("- ") for line in resume.splitlines() if line.strip()]


def ask_status() -> str:
    while True:
        answer = input("  Supported or not shown? (s/n): ").strip().lower()
        if answer in ("s", "n"):
            return "supported" if answer == "s" else "not_shown"
        print("  Please type s or n.")


def ask_evidence(lines: list[str]) -> list[str]:
    while True:
        answer = input("  Which resume lines show it? (such as 4 or 4,6): ")
        try:
            numbers = [int(part) for part in answer.split(",")]
        except ValueError:
            numbers = []
        if numbers and all(1 <= number <= len(lines) for number in numbers):
            return [lines[number - 1] for number in numbers]
        print(f"  Please type line numbers from 1 to {len(lines)}.")


def ask_reason() -> str:
    while True:
        answer = input("  Why? One sentence: ").strip()
        if answer:
            return answer


def ask_requirements(posting: str) -> list[dict]:
    """Used when a case has no requirements listed yet."""
    print("\nNo requirements are listed yet. Copy each one from the posting.")
    found = []
    while True:
        quote = input("  Requirement (press Return when done): ").strip()
        if not quote and found:
            return found
        if not quote or quote not in posting:
            print("  That must match the posting exactly.")
            continue
        found.append({"posting_quote": quote, "status": "TODO", "evidence": [], "reason": "TODO"})


def label_case(folder, redo: bool) -> None:
    path = folder / "expected.json"
    expected = json.loads(path.read_text(encoding="utf-8"))
    resume = (folder / "resume.txt").read_text(encoding="utf-8")
    posting = (folder / "posting.txt").read_text(encoding="utf-8")

    def save() -> None:
        path.write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")

    items = expected["requirements"]
    if items and not redo and all(item["status"] != "TODO" for item in items):
        return

    lines = resume_lines(resume)
    print(f"\n===== {folder.name} =====\n\nPOSTING\n{posting}\nRESUME")
    for number, line in enumerate(lines, start=1):
        print(f"{number:3}. {line}")

    if not items:
        items.extend(ask_requirements(posting))
        save()

    for item in items:
        if item["status"] != "TODO" and not redo:
            continue
        print(f"\n> {item['posting_quote']}")
        status = ask_status()
        evidence = ask_evidence(lines) if status == "supported" else []
        reason = ask_reason()
        item.update(status=status, evidence=evidence, reason=reason)
        save()  # after every answer, so stopping early loses nothing


def main() -> None:
    chosen = sys.argv[1] if len(sys.argv) > 1 else ""
    folders = sorted(path for path in CASES.iterdir() if path.name.startswith(chosen))
    if not any(folder.is_dir() for folder in folders):
        sys.exit(f"No case starts with {chosen!r}")
    try:
        for folder in folders:
            if folder.is_dir():
                label_case(folder, redo=bool(chosen))
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nStopped. Your finished answers are saved.")
    print("\nDone. Now run: python -m fit_checker.cases")


if __name__ == "__main__":
    main()
