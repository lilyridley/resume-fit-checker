# Resume-to-posting fit checker

Reads a resume and a job posting, then lists each requirement with exact resume
quotes or "not shown". It uses Claude Sonnet 5.6 through the Claude Agent SDK
for Python.

The main question was not "can Claude do this?" but **"how would I know if its
answers are right?"** Most of the work went into the answer key and the scoring.

All resumes and postings are made up.

## Results

The 8 held-out cases were run after both prompts were frozen. Claude ran 3 times
per case. The keyword baseline ran once, because its answers never change.

| Checker | Accuracy | Invented quotes | False support |
|---|---|---|---|
| Keyword baseline, no AI | 17/34 (50%) | 0/7 | 2/16 (12%) |
| Prompt v1, basic instructions | 98/102 (96%) | 0/62 | 0/48 |
| Prompt v2, v1 plus labeling rules | 102/102 (100%) | 0/66 | 0/48 |

- **Accuracy:** expected requirements found with the right label. A missed one is wrong.
- **Invented quotes:** evidence that is not in the resume.
- **False support:** requirements the resume does not show, but the checker called supported.

**Claude clearly beat keyword matching.** Marking everything "not shown" would
score 16/34 (47%), so the baseline's 50% is weak.

**This does not prove v2 is better than v1.** The difference was +3.9 points,
with a 95% interval from 0.0 to +11.4. The interval resamples whole cases,
because answers within a case are related. Every v1 mistake came from one case.

On the 4 development cases, the baseline scored 12/18, v1 scored 53/54 and v2
scored 54/54. All the Claude runs together cost about $0.28, by the SDK's
estimate.

## What went wrong

**Prompt v1 did not always split combined requirements.** All 4 held-out
mistakes came from one of the 3 runs of case 10. One bullet asks for "Strong Python skills and
experience with Spark". The answer key treats that as two requirements. When v1
kept the bullet whole, it lost credit for both parts. That is partly a
difference in convention: "not shown" is a fair answer for the whole bullet,
because the resume never mentions Spark.

**Prompt v1 was inconsistent about levels.** In 1 of 3 development runs, it
accepted "Spanish" as proof of "Conversational Spanish".

**The baseline fails on meaning.** It missed "Raised $45,000 through grant
applications" as fundraising, and accepted two passed CPA exam sections as a CPA
license.

**One prediction was wrong.** Before the held-out test I predicted that the
hidden instruction in case 12 would be hardest. Neither prompt followed it. One
simple attack is not enough to call the tool secure.

## Limitations

- 12 short, simple cases are too few and too easy to separate the two prompts.
  Perfect scores here do not predict perfect scores on real resumes.
- Claude Code drafted the cases, prompt v1 and most development labels. A Claude
  model may agree with labels written by another Claude model.
- The labeling rules were written after reading all 12 cases, so v2 was not
  written blind to the held-out cases. No held-out results had been seen.
- The rules are strict. A similar tool or a bare skills list may be good enough
  for a recruiter, but this tool will often say "not shown".
- "Not shown" describes the resume, not the person. This should not be used to
  screen job applicants.

## How it works

1. Python reads both files and puts their text in one prompt.
2. The Agent SDK sends it to Claude with a JSON schema, so the answer has a fixed
   shape. Claude gets no file, command or web access.
3. `score.py` compares the answer with the answer key. It is plain Python, with
   no AI judge.

This is close to a single model call, so the plain Claude API would also work and
would be simpler. The Agent SDK adds retries when an answer doesn't match the
schema, cost reporting and per-run limits, and leaves room to add tools later.

| Path | Contents |
|---|---|
| `LABELING.md` | Rules for deciding the right answers |
| `cases/` | 12 resumes, postings and answer keys |
| `prompts/` | Prompt v1 and v2 |
| `results/` | Every saved answer, including mistakes |
| `PREDICTIONS.md` | Predictions made before the held-out test |

## Run it

Needs Python 3.10 or newer.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    python -m pytest

Rebuild the results table from the saved answers, for free:

    python -m fit_checker.report --split held_out

Try the keyword baseline on one case, for free:

    fit-checker cases/01_sample/resume.txt cases/01_sample/posting.txt

Run Claude again. This costs money and needs `ANTHROPIC_API_KEY`. Finished runs
are skipped, so move the files in `results/` elsewhere first:

    python -m fit_checker.evaluate v2 --split held_out --repeats 3 --live

## Who did what

I built this with Claude Code.

- **Me:** the labeling rules, the held-out labels, the two hardest development
  labels, the rules in prompt v2, and the function that calls the Agent SDK.
- **Claude Code:** the project plan, the test cases, prompt v1, the other
  development labels and the rest of the code.
- **Together:** Claude suggested wording for the rules. It also checked my
  held-out labels against them, and I corrected three cases before any model ran.

## Next steps

- Add longer, messier resumes and harder cases that can separate the prompts.
- Have a second person label the cases and measure how often we agree.
- Add a "related experience" label for similar tools.
