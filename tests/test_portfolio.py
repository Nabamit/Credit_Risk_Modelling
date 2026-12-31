"""Portfolio numbers: 20 questions, compared with pandas code written by hand."""
import pytest

from helpers.portfolio import query_portfolio

QUESTIONS = [
    {},
    {"home": "Rent"},
    {"home": "Own"},
    {"home": "Mortgage"},
    {"loan_reason": "Medical"},
    {"loan_reason": "Venture"},
    {"loan_reason": "Debt consolidation"},
    {"grade": "A"},
    {"grade": "D"},
    {"grade": "G"},
    {"default_before": "Yes"},
    {"default_before": "No"},
    {"income_group": "Q1 (lowest)"},
    {"income_group": "Q5 (highest)"},
    {"loan_to_income_band": "31-40%"},
    {"home": "Rent", "loan_reason": "Debt consolidation"},
    {"home": "Rent", "loan_to_income_band": "Above 40%"},
    {"home": "Own", "grade": "A"},
    {"grade": "D", "loan_reason": "Medical"},
    {"home": "Mortgage", "default_before": "Yes", "income_group": "Q3"},
]


def calculate_by_hand(loans, question):
    """Go through the loans one by one. This is slow, but very easy to check."""
    columns = {
        "home": "person_home_ownership",
        "loan_reason": "loan_intent",
        "grade": "loan_grade",
        "default_before": "cb_person_default_on_file",
        "income_group": "income_group",
        "loan_to_income_band": "loan_to_income_band",
    }
    loan_count = 0
    default_count = 0
    for loan in loans.to_dict("records"):
        is_match = True
        for name, value in question.items():
            if loan[columns[name]] != value:
                is_match = False
        if is_match:
            loan_count = loan_count + 1
            default_count = default_count + loan["loan_status"]
    return loan_count, default_count


def test_there_are_20_questions():
    assert len(QUESTIONS) == 20


@pytest.mark.parametrize("question", QUESTIONS)
def test_question(loans, question):
    result = query_portfolio(loans, question)
    loan_count, default_count = calculate_by_hand(loans, question)

    assert loan_count > 0
    assert result["loans"] == loan_count
    assert result["defaults"] == default_count
    assert result["default_rate_percent"] == round(default_count / loan_count * 100, 2)


def test_unknown_filter_gives_an_error(loans):
    with pytest.raises(ValueError):
        query_portfolio(loans, {"age": "25"})
    with pytest.raises(ValueError):
        query_portfolio(loans, {"home": "Castle"})
