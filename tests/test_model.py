"""Model: the saved model and the decision rule."""
import numpy as np

from helpers.risk_model import (
    MODEL_COLUMNS,
    assess_applicant,
    choose_decision,
    get_shap_table,
    make_applicant,
    predict_default,
)


def test_model_does_not_use_protected_columns(model_and_info):
    forbidden = ["person_age", "age_group", "cb_person_cred_hist_length", "loan_grade", "loan_int_rate"]
    model, model_info = model_and_info
    used_features = list(model.named_steps["prepare"].get_feature_names_out())
    for column in forbidden:
        assert column not in MODEL_COLUMNS
        assert column not in used_features


def test_shap_values_add_up_to_the_pd(loans, model_and_info):
    """Base value + all SHAP values must give the PD of the model."""
    import shap

    model, model_info = model_and_info
    applicants = loans[MODEL_COLUMNS].head(50)
    explainer = shap.TreeExplainer(model.named_steps["model"])
    base_value = float(np.ravel(explainer.expected_value)[0])

    score = base_value + get_shap_table(model, applicants).sum(axis=1)
    pd_from_shap = 1 / (1 + np.exp(-score))
    assert np.allclose(pd_from_shap, predict_default(model, applicants), atol=0.0001)


def test_decision_rule(model_and_info):
    model, model_info = model_and_info
    assert choose_decision(0.05, 0.10, model_info) == "Approve"
    assert choose_decision(0.16, 0.10, model_info) == "Review"
    assert choose_decision(0.49, 0.10, model_info) == "Review"
    assert choose_decision(0.50, 0.10, model_info) == "Decline"
    # Safety rule: low PD, but the loan is above 30% of income
    assert choose_decision(0.05, 0.31, model_info) == "Review"


def test_renter_with_big_loan_is_declined(model_and_info):
    model, model_info = model_and_info
    applicant = make_applicant(40000, 3, 20000, "Rent", "Medical", "No")
    result = assess_applicant(model, model_info, applicant)
    assert result["loan_to_income"] == 0.5
    assert result["decision"] == "Decline"


def test_missing_years_in_work(model_and_info):
    model, model_info = model_and_info
    applicant = make_applicant(60000, None, 5000, "Own", "Education", "No")
    result = assess_applicant(model, model_info, applicant)
    assert result["years_in_work"] == "not given"
    assert 0 <= result["pd"] <= 1
