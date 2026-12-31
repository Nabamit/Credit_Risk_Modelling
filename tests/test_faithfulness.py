"""Faithfulness: the explanation must use only real reasons.

The first tests check good texts. The other tests check that bad texts are caught.
"""
import copy

from helpers.checks import check_blocked_words, check_decision, check_factors, run_all_checks
from helpers.explainer import write_simple_explanation


def find_by_decision(assessments, decision):
    """Return the first applicant with this decision."""
    for assessment in assessments:
        if assessment["decision"] == decision:
            return assessment
    raise ValueError("No applicant with decision " + decision)


def test_100_explanations_are_faithful(assessments):
    assert len(assessments) == 100
    for assessment in assessments:
        explanation = write_simple_explanation(assessment)
        assert run_all_checks(explanation, assessment) == []


def test_sample_has_all_three_decisions(assessments):
    decisions = set()
    for assessment in assessments:
        decisions.add(assessment["decision"])
    assert decisions == {"Approve", "Review", "Decline"}


def test_same_input_gives_same_text(assessments):
    for assessment in assessments:
        first = write_simple_explanation(assessment)
        second = write_simple_explanation(assessment)
        assert first == second


def test_wrong_factor_is_caught(assessments):
    assessment = assessments[0]
    explanation = write_simple_explanation(assessment)
    explanation["reasons"].append({"factor": "Credit card debt", "text": "You have too much card debt."})
    assert len(check_factors(explanation, assessment)) > 0


def test_wrong_direction_is_caught(assessments):
    # For a declined loan, a factor that lowers the risk cannot be a reason
    assessment = copy.deepcopy(find_by_decision(assessments, "Decline"))
    assessment["top_factors"][0]["direction"] = "lowers risk"
    factor = assessment["top_factors"][0]["factor"]
    explanation = {"summary": "Declined.", "reasons": [{"factor": factor, "text": "This is a reason."}]}
    assert len(check_factors(explanation, assessment)) > 0


def test_hidden_factor_in_the_text_is_caught(assessments):
    assessment = copy.deepcopy(assessments[0])
    remaining = []
    for item in assessment["top_factors"]:
        if item["factor"] != "Default before":
            remaining.append(item)
    assessment["top_factors"] = remaining

    explanation = {"summary": "You had a past default.", "reasons": []}
    assert len(check_factors(explanation, assessment)) > 0


def test_age_is_caught():
    explanation = {"summary": "You are too young for this loan.", "reasons": []}
    assert len(check_blocked_words(explanation)) > 0

    explanation = {"summary": "Your age raises the risk.", "reasons": []}
    assert len(check_blocked_words(explanation)) > 0


def test_mortgage_is_not_seen_as_age():
    explanation = {"summary": "You have a mortgage. The average manager is fine.", "reasons": []}
    assert check_blocked_words(explanation) == []


def test_wrong_decision_is_caught(assessments):
    assessment = find_by_decision(assessments, "Decline")
    explanation = {"summary": "Your loan is approved.", "reasons": []}
    # Two problems: the right decision is missing and a wrong decision is there
    assert len(check_decision(explanation, assessment)) == 2
