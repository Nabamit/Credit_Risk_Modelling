"""Language model: what the app does with good, bad and missing answers.

Most tests use a fake client, so they cost nothing and need no internet.
The last test calls the real language model. It runs only if ANTHROPIC_API_KEY is set.
"""
import json
import os
from types import SimpleNamespace

import pytest

from helpers import explainer
from helpers.checks import run_all_checks
from helpers.explainer import ask_llm, explain, make_facts, write_simple_explanation
from helpers.portfolio_chat import ask_portfolio


class FakeClient:
    """Returns answers that we prepared, one after the other."""

    def __init__(self, responses):
        self.responses = responses
        self.requests = []
        self.messages = self

    def create(self, **request):
        self.requests.append(request)
        return self.responses[len(self.requests) - 1]


def make_text_response(text, stop_reason="end_turn"):
    block = SimpleNamespace(type="text", text=text)
    return SimpleNamespace(stop_reason=stop_reason, content=[block])


@pytest.fixture(autouse=True)
def use_temporary_log(tmp_path, monkeypatch):
    """The tests must not write into the real log file."""
    monkeypatch.setattr(explainer, "LOG_FILE", tmp_path / "logs" / "log.jsonl")


def test_age_is_not_sent_to_the_language_model(assessments):
    for assessment in assessments:
        facts = json.dumps(make_facts(assessment)).lower()
        assert "person_age" not in facts
        assert '"age' not in facts


def test_good_answer_is_used(assessments):
    good_answer = write_simple_explanation(assessments[0])
    client = FakeClient([make_text_response(json.dumps(good_answer))])
    explanation, writer, note = explain(assessments[0], client)
    assert explanation == good_answer
    assert writer.startswith("Language model")


def test_bad_answer_is_replaced(assessments):
    bad_answer = {"summary": "Your age is a problem. PD is 99.9%.", "reasons": []}
    client = FakeClient([make_text_response(json.dumps(bad_answer))])
    explanation, writer, note = explain(assessments[0], client)
    assert explanation == write_simple_explanation(assessments[0])
    assert writer == "Simple writer"
    assert "did not pass" in note


def test_refused_or_cut_answer_is_replaced(assessments):
    for stop_reason in ["refusal", "max_tokens"]:
        client = FakeClient([make_text_response("", stop_reason)])
        explanation, writer, note = explain(assessments[0], client)
        assert writer == "Simple writer"


def test_app_works_without_a_key(assessments, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    explanation, writer, note = explain(assessments[0])
    assert writer == "Simple writer"


def test_portfolio_chat_uses_the_tool(loans):
    tool_block = SimpleNamespace(type="tool_use", id="call_1", input={"home": "Rent"})
    first = SimpleNamespace(stop_reason="tool_use", content=[tool_block])
    second = make_text_response("16,374 loans are for renters. The default rate is 31.61%.")
    client = FakeClient([first, second])

    answer, tool_results = ask_portfolio("Default rate for renters?", loans, client)
    assert "31.61" in answer
    assert tool_results[0]["result"]["loans"] == 16374


def test_portfolio_chat_blocks_invented_numbers(loans):
    client = FakeClient([make_text_response("The default rate is 77%.")])
    answer, tool_results = ask_portfolio("Default rate for renters?", loans, client)
    assert "77" not in answer


@pytest.mark.skipif(not os.environ.get("ANTHROPIC_API_KEY"), reason="ANTHROPIC_API_KEY is not set")
def test_real_language_model(assessments):
    """Costs a little money. Set LIVE_TESTS=100 to check all 100 applicants."""
    how_many = int(os.environ.get("LIVE_TESTS", "5"))
    failed = 0
    for assessment in assessments[:how_many]:
        answer = ask_llm(assessment)
        if run_all_checks(answer, assessment):
            failed = failed + 1
    # Bad texts are never shown, but there should be only a few of them
    assert failed / how_many <= 0.1
