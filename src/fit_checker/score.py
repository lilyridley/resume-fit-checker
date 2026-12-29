"""Compare a checker's report with the answer key.

Each score returns two counts: (how many, out of how many). Counts from
several cases can then be added together before dividing.
"""

from .schema import FitReport, Requirement

# One expected requirement and the checker's answer, or None if it was skipped.
Pair = tuple[Requirement, Requirement | None]


def normalize(text: str) -> str:
    """Ignore differences in capital letters, spaces and line breaks."""
    return " ".join(text.lower().split())


def match_requirements(expected: list[Requirement], report: FitReport) -> list[Pair]:
    """Pair each expected requirement with at most one of the checker's.

    Two match when one posting quote contains the other. Identical quotes are
    paired first, and no answer is used twice.
    """
    unused = list(report.requirements)
    answers: dict[int, Requirement] = {}

    for exact_only in (True, False):
        for index, item in enumerate(expected):
            if index in answers:
                continue
            want = normalize(item.posting_quote)
            for candidate in unused:
                got = normalize(candidate.posting_quote)
                contained = bool(got) and (want in got or got in want)
                if got == want or (contained and not exact_only):
                    answers[index] = candidate
                    unused.remove(candidate)
                    break

    return [(item, answers.get(index)) for index, item in enumerate(expected)]


# ---- Worked example: read this before writing yours ----


def irrelevant_quotes(pairs: list[Pair], resume: str) -> tuple[int, int]:
    """Count real quotes that are not in the answer key's evidence.

    Only looks at requirements that both sides call supported.
    """
    irrelevant = 0
    total = 0
    for expected, actual in pairs:
        if actual is None:
            continue
        if expected.status != "supported" or actual.status != "supported":
            continue
        accepted = [normalize(quote) for quote in expected.evidence]
        for quote in actual.evidence:
            if not quote_is_real(quote, resume):
                continue  # invented_quotes counts these
            total += 1
            text = normalize(quote)
            if not any(text in good or good in text for good in accepted):
                irrelevant += 1
    return irrelevant, total


# ---- Your four functions ----


def quote_is_real(quote: str, resume: str) -> bool:
    """Return True if the quote appears in the resume.

    Use normalize() on both. An empty or blank quote is not real.
    """
    quote = normalize(quote)
    if quote == empty:
        return False
    if quote is in resume:
        return True
    else:
        return False


def requirement_accuracy(pairs: list[Pair]) -> tuple[int, int]:
    """Return (correct, all expected requirements).

    Correct means the checker found it and gave the same status.
    A skipped requirement (None) is wrong, but still counts in the total.
    """
    raise NotImplementedError


def invented_quotes(report: FitReport, resume: str) -> tuple[int, int]:
    """Return (quotes not in the resume, all evidence quotes).

    Check every quote in the report, even for requirements not in the key.
    """
    raise NotImplementedError


def false_support(pairs: list[Pair]) -> tuple[int, int]:
    """Return (wrongly marked supported, all expected not_shown).

    A skipped requirement is not false support, but still counts in the total.
    """
    raise NotImplementedError
