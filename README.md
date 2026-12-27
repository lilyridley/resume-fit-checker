# Resume-to-posting fit checker

Work in progress. Reads a made-up resume and a job posting, then lists each
requirement with exact resume quotes or "not shown".

So far it has only a keyword baseline with no AI. The Claude version, the
evaluation and the results are not built yet.

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
    python -m pip install -e ".[dev]"
    python -m pytest
    fit-checker cases/01_sample/resume.txt cases/01_sample/posting.txt

Built with help from Claude Code.
