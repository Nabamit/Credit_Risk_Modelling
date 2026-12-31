"""Answer number questions about the loan portfolio with pandas."""
from pathlib import Path

import pandas as pd

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
CLEAN_FILE = PROJECT_FOLDER / "Clean_Data" / "credit_risk_clean.csv"

# The name of each filter and its column in the clean file
FILTER_COLUMNS = {
    "home": "person_home_ownership",
    "loan_reason": "loan_intent",
    "grade": "loan_grade",
    "default_before": "cb_person_default_on_file",
    "income_group": "income_group",
    "loan_to_income_band": "loan_to_income_band",
}


def load_portfolio():
    """Read the clean loan file."""
    return pd.read_csv(CLEAN_FILE)


def get_filter_choices(loans):
    """Return the allowed values of each filter."""
    choices = {}
    for filter_name, column in FILTER_COLUMNS.items():
        choices[filter_name] = sorted(loans[column].unique())
    return choices


def query_portfolio(loans, filters):
    """Keep the loans that match all filters and return the main numbers.

    Example: query_portfolio(loans, {"home": "Rent", "loan_reason": "Medical"})
    """
    selected = loans
    for filter_name, value in filters.items():
        if filter_name not in FILTER_COLUMNS:
            raise ValueError("Unknown filter: " + str(filter_name))

        column = FILTER_COLUMNS[filter_name]
        if value not in set(loans[column]):
            raise ValueError(f"Unknown value for {filter_name}: {value}")
        selected = selected[selected[column] == value]

    if len(selected) == 0:
        return {"loans": 0, "defaults": 0, "default_rate_percent": None, "average_loan": None}

    return {
        "loans": int(len(selected)),
        "defaults": int(selected["loan_status"].sum()),
        "default_rate_percent": round(float(selected["loan_status"].mean()) * 100, 2),
        "average_loan": round(float(selected["loan_amnt"].mean())),
    }
