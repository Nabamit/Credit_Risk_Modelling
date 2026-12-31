"""Numbers: the PD and the amounts in the text must be the same as in the model result."""
from helpers.checks import check_numbers, check_portfolio_answer, find_numbers
from helpers.explainer import make_memo, write_simple_explanation


def test_find_numbers():
    assert find_numbers("Income 55,000 and PD 12.5%") == [55000.0, 12.5]
    assert find_numbers("No numbers here") == []


def test_numbers_in_100_explanations(assessments):
    for assessment in assessments:
        explanation = write_simple_explanation(assessment)
        assert check_numbers(explanation, assessment) == []


def test_wrong_pd_is_caught(assessments):
    assessment = assessments[0]
    explanation = write_simple_explanation(assessment)
    explanation["summary"] = "The probability of default is 99.9%."
    assert len(check_numbers(explanation, assessment)) > 0


def test_invented_amount_is_caught(assessments):
    assessment = assessments[0]
    explanation = write_simple_explanation(assessment)
    explanation["summary"] = explanation["summary"] + " You owe 1,234,567."
    assert len(check_numbers(explanation, assessment)) > 0


def test_memo_has_the_right_numbers(assessments, model_and_info):
    model, model_info = model_and_info
    for assessment in assessments:
        explanation = write_simple_explanation(assessment)
        memo = make_memo(assessment, explanation, "Simple writer", model_info)
        assert assessment["pd_text"] in memo
        assert f"{assessment['income']:,.0f}" in memo
        assert f"{assessment['loan_amount']:,.0f}" in memo
        assert "Decision from the rule:      " + assessment["decision"] in memo
        # Every placeholder in the form must be filled
        assert "$" not in memo


def test_portfolio_answer_with_wrong_number_is_caught():
    tool_results = [{"filters": {"home": "Rent"}, "result": {"loans": 16374, "default_rate_percent": 31.61}}]
    assert check_portfolio_answer("16,374 loans, default rate 31.61%.", tool_results) == []
    assert len(check_portfolio_answer("The default rate is 45%.", tool_results)) > 0
