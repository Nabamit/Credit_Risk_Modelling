"""Shared data for all tests."""
import sys
from pathlib import Path

import pytest

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

from helpers.portfolio import load_portfolio
from helpers.risk_model import (
    MODEL_COLUMNS,
    choose_decision,
    get_shap_table,
    get_top_factors,
    load_model,
    predict_default,
)

SAMPLE_SIZE = 100


@pytest.fixture(scope="session")
def loans():
    return load_portfolio()


@pytest.fixture(scope="session")
def model_and_info():
    return load_model()


@pytest.fixture(scope="session")
def assessments(loans, model_and_info):
    """Assess 100 random applicants. All tests use the same 100."""
    model, model_info = model_and_info
    sample = loans.sample(SAMPLE_SIZE, random_state=42)
    applicants = sample[MODEL_COLUMNS]

    pd_values = predict_default(model, applicants)
    shap_table = get_shap_table(model, applicants)

    results = []
    for position in range(SAMPLE_SIZE):
        applicant = applicants.iloc[position]
        shap_row = shap_table.iloc[position]
        pd_value = float(pd_values[position])

        if applicant["emp_length_missing"] == 1:
            years_text = "not given"
        else:
            years_text = f"{applicant['person_emp_length']:.0f} years"

        results.append({
            "pd": pd_value,
            "pd_text": f"{pd_value * 100:.1f}%",
            "decision": choose_decision(pd_value, applicant["loan_to_income"], model_info),
            "income": float(applicant["person_income"]),
            "loan_amount": float(applicant["loan_amnt"]),
            "loan_to_income": float(applicant["loan_to_income"]),
            "home": applicant["person_home_ownership"],
            "loan_reason": applicant["loan_intent"],
            "default_before": applicant["cb_person_default_on_file"],
            "years_in_work": years_text,
            "top_factors": get_top_factors(shap_row, applicant),
            "shap_row": shap_row,
        })
    return results
