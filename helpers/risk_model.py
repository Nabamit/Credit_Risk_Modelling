"""Model helpers: make the input table, find the reasons (SHAP) and choose the decision.

The notebook, the app and the tests all use these functions.
So the same applicant always gets the same answer.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
MODEL_FILE = PROJECT_FOLDER / "model" / "credit_risk_model.joblib"
MODEL_INFO_FILE = PROJECT_FOLDER / "model" / "model_info.json"

# The columns used by the app model.
# Lender grade and interest rate are not here: they are the lender's own opinion.
# Age and credit history are not here: we do not want to judge people by age.
NUMBER_COLUMNS = [
    "person_income",
    "person_emp_length",
    "loan_amnt",
    "loan_to_income",
    "emp_length_missing",
]
TEXT_COLUMNS = [
    "person_home_ownership",
    "loan_intent",
    "cb_person_default_on_file",
]
MODEL_COLUMNS = NUMBER_COLUMNS + TEXT_COLUMNS

# Names that people can read.
# "Years in work" uses two columns: the number and the "missing" mark.
FACTOR_NAMES = {
    "person_income": "Income",
    "person_emp_length": "Years in work",
    "emp_length_missing": "Years in work",
    "loan_amnt": "Loan amount",
    "loan_to_income": "Loan-to-income",
    "person_home_ownership": "Home ownership",
    "loan_intent": "Loan reason",
    "cb_person_default_on_file": "Default before",
}


def load_model():
    """Read the saved model and its settings from the model folder."""
    model = joblib.load(MODEL_FILE)
    with open(MODEL_INFO_FILE, encoding="utf-8") as file:
        model_info = json.load(file)
    return model, model_info


def make_applicant(income, years_in_work, loan_amount, home, loan_reason, default_before):
    """Put the form answers in a table with one row. years_in_work can be None (not known)."""
    if years_in_work is None:
        years_value = np.nan
        years_missing = 1
    else:
        years_value = float(years_in_work)
        years_missing = 0

    applicant = pd.DataFrame([{
        "person_income": income,
        "person_emp_length": years_value,
        "loan_amnt": loan_amount,
        "loan_to_income": round(loan_amount / income, 2),
        "emp_length_missing": years_missing,
        "person_home_ownership": home,
        "loan_intent": loan_reason,
        "cb_person_default_on_file": default_before,
    }])
    return applicant[MODEL_COLUMNS]


def predict_default(model, applicants):
    """Return the probability of default (PD) for each row, from 0 to 1."""
    probabilities = model.predict_proba(applicants[MODEL_COLUMNS])
    return probabilities[:, 1]


def find_original_column(model_feature):
    """Example: 'loan_intent_Medical' belongs to the column 'loan_intent'."""
    for column in MODEL_COLUMNS:
        if model_feature.startswith(column):
            return column
    raise ValueError("Unknown model feature: " + model_feature)


def get_shap_table(model, applicants):
    """Return one SHAP value for each applicant (row) and each factor (column).

    A plus value pushes the risk up. A minus value pushes the risk down.
    """
    prepare_step = model.named_steps["prepare"]
    tree_model = model.named_steps["model"]

    prepared = prepare_step.transform(applicants[MODEL_COLUMNS])
    feature_names = prepare_step.get_feature_names_out()

    explainer = shap.TreeExplainer(tree_model)
    shap_values = explainer.shap_values(prepared)

    # Add up the parts that belong to the same factor
    shap_table = pd.DataFrame(0.0, index=applicants.index, columns=list(dict.fromkeys(FACTOR_NAMES.values())))
    for position, feature in enumerate(feature_names):
        factor = FACTOR_NAMES[find_original_column(feature)]
        shap_table[factor] = shap_table[factor] + shap_values[:, position]
    return shap_table


def describe_value(factor, applicant):
    """Write the value of one factor as text, for example '35%' or '4 years'."""
    if factor == "Income":
        return f"{applicant['person_income']:,.0f} a year"
    if factor == "Loan amount":
        return f"{applicant['loan_amnt']:,.0f}"
    if factor == "Loan-to-income":
        return f"{applicant['loan_to_income'] * 100:.0f}%"
    if factor == "Years in work":
        if applicant["emp_length_missing"] == 1:
            return "not given"
        return f"{applicant['person_emp_length']:.0f} years"
    if factor == "Home ownership":
        return applicant["person_home_ownership"]
    if factor == "Loan reason":
        return applicant["loan_intent"]
    if factor == "Default before":
        return applicant["cb_person_default_on_file"]
    raise ValueError("Unknown factor: " + factor)


def get_top_factors(shap_row, applicant, how_many=5):
    """Return the strongest factors for one applicant, the strongest first."""
    strongest_first = shap_row.abs().sort_values(ascending=False)
    top_names = strongest_first.index[:how_many]

    top_factors = []
    for name in top_names:
        shap_value = float(shap_row[name])
        direction = "raises risk" if shap_value > 0 else "lowers risk"
        top_factors.append({
            "factor": name,
            "value": describe_value(name, applicant),
            "direction": direction,
            "shap": round(shap_value, 3),
        })
    return top_factors


def choose_decision(pd_value, loan_to_income, model_info):
    """Apply the decision rule. The language model never changes this result."""
    if pd_value >= model_info["decline_limit"]:
        return "Decline"
    if pd_value >= model_info["approve_limit"]:
        return "Review"

    # Safety rule: a big loan for the income is always checked by a person
    if loan_to_income > model_info["loan_to_income_limit"]:
        return "Review"
    return "Approve"


def assess_applicant(model, model_info, applicant_table):
    """Do all steps for one applicant and return everything in one dictionary."""
    applicant = applicant_table.iloc[0]
    pd_value = float(predict_default(model, applicant_table)[0])
    shap_row = get_shap_table(model, applicant_table).iloc[0]

    return {
        "pd": pd_value,
        "pd_text": f"{pd_value * 100:.1f}%",
        "decision": choose_decision(pd_value, applicant["loan_to_income"], model_info),
        "income": float(applicant["person_income"]),
        "loan_amount": float(applicant["loan_amnt"]),
        "loan_to_income": float(applicant["loan_to_income"]),
        "home": applicant["person_home_ownership"],
        "loan_reason": applicant["loan_intent"],
        "default_before": applicant["cb_person_default_on_file"],
        "years_in_work": describe_value("Years in work", applicant),
        "top_factors": get_top_factors(shap_row, applicant),
        "shap_row": shap_row,
    }
