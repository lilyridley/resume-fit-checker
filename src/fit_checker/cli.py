"""Command line: fit-checker RESUME POSTING"""

import argparse
from pathlib import Path

from .baseline import check
from .schema import FitReport


def format_report(report: FitReport) -> str:
    lines = []
    for number, item in enumerate(report.requirements, start=1):
        lines.append(f"{number}. {item.posting_quote}")
        if item.status == "not_shown":
            lines.append("   not shown")
        for quote in item.evidence:
            lines.append(f'   evidence: "{quote}"')
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resume", type=Path)
    parser.add_argument("posting", type=Path)
    args = parser.parse_args()

    resume = args.resume.read_text(encoding="utf-8")
    posting = args.posting.read_text(encoding="utf-8")
    print(format_report(check(resume, posting)))


if __name__ == "__main__":
    main()
