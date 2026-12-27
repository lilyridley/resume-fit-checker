"""A checker with no AI: it matches keywords.

It is free and always gives the same answer. Claude has to beat it to be
worth paying for.
"""

import re

from .schema import FitReport, Requirement

# Words that appear in most requirements and say nothing about the skill.
STOPWORDS = {
    "a", "an", "and", "at", "experience", "for", "in", "least", "of", "on",
    "or", "the", "to", "using", "with", "years",
}
THRESHOLD = 0.5


def keywords(text: str) -> set[str]:
    """Lowercase the text and keep its distinct, meaningful words."""
    return set(re.findall(r"[a-z0-9+#]+", text.lower())) - STOPWORDS


def bullets(text: str) -> list[str]:
    """Return the text of each line that starts with '- '."""
    lines = (line.strip() for line in text.splitlines())
    return [line[2:].strip() for line in lines if line.startswith("- ")]


def check(resume: str, posting: str) -> FitReport:
    resume_lines = [line.strip() for line in resume.splitlines() if line.strip()]
    results = []

    for requirement in bullets(posting):
        needed = keywords(requirement)
        evidence = []
        for line in resume_lines:
            shared = needed & keywords(line)
            if needed and len(shared) / len(needed) >= THRESHOLD:
                evidence.append(line)

        results.append(
            Requirement(
                posting_quote=requirement,
                status="supported" if evidence else "not_shown",
                evidence=evidence,
            )
        )

    return FitReport(requirements=results)
