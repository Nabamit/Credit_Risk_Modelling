"""Check the Streamlit dashboard: every page opens, and the cards show the correct numbers.

AppTest runs app.py without a browser.
"""
import re

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from helpers import dashboard_data

PAGES = [
    "Portfolio Overview", "Customer Profile", "Risk Matrix", "Lending Decisions",
    "Model Performance", "Loan Application", "Ask the Data",
]


def open_app():
    """Start the dashboard on the first page."""
    app = AppTest.from_file("../app.py", default_timeout=60)
    app.run()
    return app


def read_cards(app):
    """Return the number cards of the page: {name: value}."""
    cards = {}
    for text in app.markdown:
        if 'class="name"' in text.value:
            name = re.search(r'class="name">(.*?)</div>', text.value).group(1)
            value = re.search(r'class="value">(.*?)</div>', text.value).group(1)
            cards[name] = value
    return cards


@pytest.fixture(scope="module")
def loans():
    return dashboard_data.load_loans()


@pytest.mark.parametrize("page", PAGES)
def test_page_opens_without_error(page):
    app = open_app()
    app.sidebar.radio(key="page").set_value(page).run()
    assert not app.exception
    assert len(read_cards(app)) >= 4


def test_dashboard_file_matches_clean_data(loans):
    clean = pd.read_csv("Clean_Data/credit_risk_clean.csv")
    assert len(loans) == len(clean)
    assert loans["loan_amount"].sum() == clean["loan_amnt"].sum()
    assert loans["is_default"].sum() == clean["loan_status"].sum()


def test_cards_without_filters(loans):
    cards = read_cards(open_app())
    assert cards["Loans"] == f"{len(loans):,}"
    assert cards["Money Lent"] == f"{loans['loan_amount'].sum():,}"
    assert cards["Default Rate"] == f"{loans['is_default'].mean() * 100:.2f}%"


def test_filters_change_the_cards_and_clear_resets_them(loans):
    app = open_app()
    app.multiselect(key="filter_home").set_value(["Rent"]).run()
    app.multiselect(key="filter_grade").set_value(["D", "E"]).run()
    selected = loans[(loans["home"] == "Rent") & (loans["grade"].isin(["D", "E"]))]
    cards = read_cards(app)
    assert cards["Loans"] == f"{len(selected):,}"
    assert cards["Defaults"] == f"{selected['is_default'].sum():,}"

    # The filters stay when the user opens another page
    app.sidebar.radio(key="page").set_value("Customer Profile").run()
    assert read_cards(app)["Loans"] == f"{len(selected):,}"

    for button in app.button:
        if button.label == "Clear all filters":
            button.click().run()
            break
    assert read_cards(app)["Loans"] == f"{len(loans):,}"


def test_pd_limit_changes_the_cost(loans):
    app = open_app()
    app.sidebar.radio(key="page").set_value("Lending Decisions").run()
    app.slider(key="limit").set_value(50).run()
    is_stopped = loans["pd"] >= 0.50
    missed = ((loans["is_default"] == 1) & ~is_stopped).sum()
    good_stopped = ((loans["is_default"] == 0) & is_stopped).sum()
    assert read_cards(app)["Cost of Mistakes"] == f"{missed * 5 + good_stopped:,}"


def test_risky_applicant_is_declined():
    app = open_app()
    app.sidebar.radio(key="page").set_value("Loan Application").run()
    app.number_input[0].set_value(30000)
    app.number_input[1].set_value(11000)
    for radio in app.radio:
        if radio.label == "Did the applicant default before?":
            radio.set_value("Yes")
    app.button[0].click().run()
    assert not app.exception
    assert read_cards(app)["Decision"] == "Decline"


def test_filters_without_loans_show_a_message():
    app = open_app()
    app.multiselect(key="filter_home").set_value(["Own"]).run()
    app.multiselect(key="filter_decision").set_value(["Approve"]).run()
    app.multiselect(key="filter_loan_to_income").set_value(["Above 40%"]).run()
    assert not app.exception
    assert "No loans match" in app.warning[0].value
