"""Ask Claude to check a resume, using the Claude Agent SDK."""

import asyncio
from dataclasses import dataclass

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
from pydantic import ValidationError

from .schema import FitReport

MODEL = "claude-sonnet-5-6"
EFFORT = "medium"


@dataclass
class Outcome:
    """One finished run: either a report or an error, plus what it cost."""

    report: FitReport | None
    error: str | None
    cost_usd: float


def build_prompt(resume: str, posting: str) -> str:
    return f"<posting>\n{posting}\n</posting>\n\n<resume>\n{resume}\n</resume>"


def build_options(system_prompt: str) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        model=MODEL,
        effort=EFFORT,
        system_prompt=system_prompt,
        # Ask for JSON in the shape of our FitReport class.
        output_format={"type": "json_schema", "schema": FitReport.model_json_schema()},
        # Claude only needs the text we send: no files, commands or web.
        tools=[],
        # Ignore this computer's Claude Code settings, so results can be repeated.
        setting_sources=[],
        skills=[],
        strict_mcp_config=True,
        # Limits for one run.
        max_turns=5,
        max_budget_usd=0.25,
    )


async def get_result(prompt: str, options: ClaudeAgentOptions) -> ResultMessage | None:
    """Send the prompt to Claude and return the final ResultMessage.

    query() gives back several messages, one at a time. Only the ResultMessage
    holds the answer and the cost.
    """
    result = None
    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, ResultMessage):
                result = message
    except Exception:
            if result is None:
                raise
    return result


def read_result(result: ResultMessage | None) -> Outcome:
    """Turn the SDK's final message into an Outcome."""
    if result is None:
        return Outcome(None, "no result message", 0.0)
    cost = result.total_cost_usd or 0.0
    if result.is_error or result.subtype != "success":
        return Outcome(None, f"{result.subtype}: {result.errors or result.result}", cost)
    if result.structured_output is None:
        return Outcome(None, "no structured output", cost)
    try:
        return Outcome(FitReport.model_validate(result.structured_output), None, cost)
    except ValidationError as error:
        return Outcome(None, f"invalid report: {error}", cost)


def check(resume: str, posting: str, system_prompt: str) -> Outcome:
    prompt = build_prompt(resume, posting)
    return read_result(asyncio.run(get_result(prompt, build_options(system_prompt))))
