"""Data and calculations of the dashboard."""
import pandas as pd

from helpers.risk_model import PROJECT_FOLDER

DATA_FILE = PROJECT_FOLDER / "Dashboard" / "dashboard_data.csv"
MODEL_FOLDER = PROJECT_FOLDER / "model"

# Each filter: its title and its values in the right order
FILTERS = {
    "loan_to_income": {"title": "Loan-to-income", "values": ["Up to 10%", "11-20%", "21-30%", "31-40%", "Above 40%"]},
    "home": {"title": "Home ownership", "values": ["Rent", "Mortgage", "Own", "Other"]},
    "income_group": {"title": "Income group", "values": ["Q1 (lowest)", "Q2", "Q3", "Q4", "Q5 (highest)"]},
    "age_group": {"title": "Age group", "values": ["20-25", "26-30", "31-40", "41 and above"]},
    "grade": {"title": "Lender grade", "values": ["A", "B", "C", "D", "E", "F", "G"]},
    "loan_reason": {"title": "Loan reason", "values": ["Debt consolidation", "Medical", "Home improvement", "Personal", "Education", "Venture"]},
    "default_before": {"title": "Past default", "values": ["No", "Yes"]},
    "decision": {"title": "Decision", "values": ["Approve", "Review", "Decline"]},
}

MEASURES = ["Default rate", "Number of loans", "Money lent", "Money in default", "Average PD"]
PERCENT_MEASURES = ["Default rate", "Average PD"]


def load_loans():
    """Read the dashboard file. The story notebook makes this file."""
    loans = pd.read_csv(DATA_FILE)
    loans["pd_percent"] = loans["pd"] * 100
    loans["money_in_default"] = loans["loan_amount"] * loans["is_default"]
    return loans


def load_model_tables():
    """Read the result tables of the model notebook."""
    tables = {}
    for name in ["model_scores", "model_checks", "calibration", "fairness", "shap_importance"]:
        tables[name] = pd.read_csv(MODEL_FOLDER / f"{name}.csv")
    return tables


def filter_loans(loans, chosen, skip=()):
    """Keep the loans that match the chosen values. Filters in "skip" are not used."""
    selected = loans
    for name, values in chosen.items():
        if values and name not in skip:
            selected = selected[selected[name].isin(values)]
    return selected


def get_totals(loans):
    """Return the main numbers of a group of loans."""
    totals = {
        "Number of loans": len(loans),
        "Defaults": int(loans["is_default"].sum()),
        "Money lent": int(loans["loan_amount"].sum()),
        "Money in default": int(loans["money_in_default"].sum()),
        "Default rate": 0.0,
        "Average PD": 0.0,
    }
    if len(loans) > 0:
        totals["Default rate"] = loans["is_default"].mean() * 100
        totals["Average PD"] = loans["pd_percent"].mean()
    return totals


def make_group_table(loans, group_columns):
    """Return one row for each group, with all measures."""
    grouped = loans.groupby(group_columns)
    table = pd.DataFrame()
    table["Number of loans"] = grouped["is_default"].count()
    table["Defaults"] = grouped["is_default"].sum()
    table["Default rate"] = grouped["is_default"].mean() * 100
    table["Money lent"] = grouped["loan_amount"].sum()
    table["Money in default"] = grouped["money_in_default"].sum()
    table["Average PD"] = grouped["pd_percent"].mean()
    return table.reset_index()


def get_risky_groups(loans, how_many=5, smallest_group=100):
    """Find the groups with the highest default rate. Very small groups are left out."""
    all_groups = []
    for name, item in FILTERS.items():
        if name == "decision":
            continue
        table = make_group_table(loans, [name])
        table["group"] = item["title"] + ": " + table[name].astype(str)
        all_groups.append(table)

    groups = pd.concat(all_groups)
    groups = groups[groups["Number of loans"] >= smallest_group]
    return groups.sort_values("Default rate", ascending=False).head(how_many)


def make_limit_table(loans, model_info):
    """Count the mistakes and their cost for every PD limit from 1% to 90%."""
    is_default = loans["is_default"] == 1
    rows = []
    for limit in range(1, 91):
        is_stopped = loans["pd_percent"].round(2) >= limit
        missed_defaults = int((~is_stopped & is_default).sum())
        good_loans_stopped = int((is_stopped & ~is_default).sum())
        cost = missed_defaults * model_info["cost_missed_default"] + good_loans_stopped * model_info["cost_stopped_good_loan"]
        rows.append({
            "PD limit (%)": limit,
            "Loans below the limit": int((~is_stopped).sum()),
            "Missed defaults": missed_defaults,
            "Good loans stopped": good_loans_stopped,
            "Cost of mistakes": cost,
        })
    return pd.DataFrame(rows)


def make_pd_table(loans):
    """Count paid and defaulted loans in steps of 10 PD points."""
    rows = []
    for start in range(0, 100, 10):
        end = start + 10
        is_in_group = (loans["pd_percent"] >= start) & (loans["pd_percent"] < end)
        if end == 100:
            is_in_group = loans["pd_percent"] >= start
        group = loans[is_in_group]
        defaults = int(group["is_default"].sum())
        rows.append({"PD": f"{start}-{end}%", "Paid": len(group) - defaults, "Default": defaults})
    return pd.DataFrame(rows)


def get_income_band(loan_to_income):
    """Return the loan-to-income group of one applicant. Example: 0.22 -> "21-30%"."""
    percent = round(loan_to_income * 100)
    if percent <= 10:
        return "Up to 10%"
    if percent <= 20:
        return "11-20%"
    if percent <= 30:
        return "21-30%"
    if percent <= 40:
        return "31-40%"
    return "Above 40%"
