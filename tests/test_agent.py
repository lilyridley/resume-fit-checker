"""These tests replace the SDK's query() with a fake, so they cost nothing."""

import asyncio

import pytest
from claude_agent_sdk import ResultMessage

from fit_checker import agent

GOOD = {"requirements": [{"posting_quote": "SQL", "status": "not_shown", "evidence": []}]}


def result(**changes):
    fields = {
        "subtype": "success",
        "duration_ms": 1,
        "duration_api_ms": 1,
        "is_error": False,
        "num_turns": 1,
        "session_id": "test",
        "total_cost_usd": 0.02,
        "structured_output": GOOD,
    }
    return ResultMessage(**(fields | changes))


def run_with(monkeypatch, messages, error=None):
    """Run get_result while query() yields these messages, then maybe fails."""

    async def fake_query(*, prompt, options):
        for message in messages:
            yield message
        if error:
            raise error

    monkeypatch.setattr(agent, "query", fake_query)
    return asyncio.run(agent.get_result("prompt", agent.build_options("system")))


# --- get_result ---


def test_returns_the_result_message(monkeypatch):
    final = result()
    assert run_with(monkeypatch, ["some other message", final]) is final


def test_keeps_the_result_if_the_sdk_raises_afterwards(monkeypatch):
    final = result(is_error=True, subtype="error_max_turns")
    assert run_with(monkeypatch, [final], RuntimeError("failed")) is final


def test_raises_if_there_was_no_result(monkeypatch):
    with pytest.raises(RuntimeError, match="could not connect"):
        run_with(monkeypatch, [], RuntimeError("could not connect"))


# --- read_result ---


def test_good_result_becomes_a_report():
    outcome = agent.read_result(result())
    assert outcome.error is None
    assert outcome.report.requirements[0].posting_quote == "SQL"
    assert outcome.cost_usd == 0.02


@pytest.mark.parametrize(
    "changes",
    [
        {"is_error": True},
        {"subtype": "error_max_structured_output_retries"},
        {"structured_output": None},
        {"structured_output": {"requirements": [GOOD["requirements"][0] | {"status": "supported"}]}},
    ],
)
def test_bad_results_become_errors_but_keep_their_cost(changes):
    outcome = agent.read_result(result(**changes))
    assert outcome.report is None and outcome.error
    assert outcome.cost_usd == 0.02


def test_claude_gets_no_tools_or_local_settings():
    options = agent.build_options("system")
    assert options.tools == [] and options.setting_sources == []
