"""Bank Credit Risk Monitor: a dashboard for a bank that gives loans.

Pages:
1. Portfolio Overview   the main numbers of all loans
2. Customer Profile     which customers default more often
3. Risk Matrix          two risks together
4. Lending Decisions    choose a PD limit and see the cost
5. Model Performance    how good the model is
6. Loan Application     form -> PD -> SHAP chart -> explanation -> credit memo
7. Ask the Data         questions in plain English

Start it with:  streamlit run app.py
"""
import anthropic
import pandas as pd
import streamlit as st

from helpers import charts, dashboard_data, theme
from helpers.dashboard_data import FILTERS, MEASURES
from helpers.explainer import explain, llm_is_ready, make_memo, write_simple_explanation
from helpers.portfolio import get_filter_choices, load_portfolio, query_portfolio
from helpers.portfolio_chat import ask_portfolio
from helpers.risk_model import assess_applicant, load_model, make_applicant

st.set_page_config(page_title="Bank Credit Risk Monitor", page_icon="🏦", layout="wide", initial_sidebar_state="auto")

PAGE_NOTES = {
    "Portfolio Overview": "The main numbers of the loan book. Simulated data",
    "Customer Profile": "Which customers default more often",
    "Risk Matrix": "Two risks together. Darker means higher",
    "Lending Decisions": "Choose a PD limit and see what the mistakes cost",
    "Model Performance": "Fixed results from 6,482 test loans",
    "Loan Application": "Check one applicant before giving credit. Simulated data: do not use for real decisions",
    "Ask the Data": "Questions about the loan book",
}

HOME_CHOICES = ["Rent", "Mortgage", "Own", "Other"]
REASON_CHOICES = ["Education", "Medical", "Venture", "Personal", "Debt consolidation", "Home improvement"]


# ---------- 1. Load the files ----------
# Streamlit runs this file again after every click.
# The cache keeps the data in memory, so each file loads only once.

@st.cache_resource
def get_model():
    return load_model()


@st.cache_data
def get_loans():
    return dashboard_data.load_loans()


@st.cache_data
def get_portfolio():
    return load_portfolio()


@st.cache_data
def get_model_tables():
    return dashboard_data.load_model_tables()


# ---------- 2. Filters ----------
# Streamlit keeps each filter in st.session_state, for example "filter_home".

def prepare_filters():
    """Create the empty filters. Also keep them when the user opens another page."""
    if "click_count" not in st.session_state:
        st.session_state["click_count"] = 0
    if "measure" not in st.session_state:
        st.session_state["measure"] = "Default rate"
    if "limit" not in st.session_state:
        st.session_state["limit"] = 16

    # Streamlit forgets a value when its box is not on the page.
    # Saving the value again on every run keeps it.
    st.session_state["measure"] = st.session_state["measure"]
    st.session_state["limit"] = st.session_state["limit"]
    for name in FILTERS:
        st.session_state["filter_" + name] = st.session_state.get("filter_" + name, [])


def get_chosen():
    """Return the chosen values of every filter."""
    chosen = {}
    for name in FILTERS:
        chosen[name] = st.session_state["filter_" + name]
    return chosen


def clear_filters():
    """Remove all filters."""
    for name in FILTERS:
        st.session_state["filter_" + name] = []


def use_click(chart_key, filter_names):
    """Change the filters after a click on a bar or a cell. A second click removes the filter."""
    # Every chart key ends with the click number. An old number means this click was already used.
    if not chart_key.endswith(f"_{st.session_state['click_count']}"):
        return

    points = st.session_state[chart_key]["selection"]["points"]
    # A new number gives the chart a new key, so Streamlit forgets the old click
    st.session_state["click_count"] += 1
    if len(points) == 0:
        return

    clicked_values = points[0]["customdata"]
    is_already_chosen = True
    for name, value in zip(filter_names, clicked_values):
        if value not in st.session_state["filter_" + name]:
            is_already_chosen = False

    for name, value in zip(filter_names, clicked_values):
        old_values = st.session_state["filter_" + name]
        if is_already_chosen:
            st.session_state["filter_" + name] = [item for item in old_values if item != value]
        elif len(filter_names) == 1:
            st.session_state["filter_" + name] = old_values + [value]
        else:
            st.session_state["filter_" + name] = [value]


# ---------- 3. White boxes ----------

def show_chart_box(box_name, title, note, figure, table, filter_names=None):
    """Show one chart in a white box, or its table if "Show tables" is on."""
    with st.container(key="box_" + box_name):
        theme.show_box_title(title, note)
        if st.session_state.get("show_tables", False):
            st.dataframe(table, hide_index=True, height="stretch")
        elif filter_names is None:
            st.plotly_chart(figure, key="chart_" + box_name, height="stretch", config={"displayModeBar": False})
        else:
            chart_key = f"chart_{box_name}_{st.session_state['click_count']}"
            st.plotly_chart(
                figure, key=chart_key, height="stretch", config={"displayModeBar": False},
                on_select=use_click_of(chart_key, filter_names), selection_mode="points",
            )


def use_click_of(chart_key, filter_names):
    """Make the function that Streamlit runs after a click on this chart."""
    def run_after_click():
        use_click(chart_key, filter_names)
    return run_after_click


def tidy_table(table, names):
    """Sort the groups, put the chosen measure first and write clear column names."""
    table = table.copy()
    for name in reversed(names):
        order = FILTERS[name]["values"]
        table["order"] = table[name].astype(str).map(order.index)
        table = table.sort_values("order", kind="stable")

    measure = st.session_state["measure"]
    other_measures = [column for column in MEASURES if column != measure]
    table = table[names + [measure] + other_measures].round(2)
    return table.rename(columns={name: FILTERS[name]["title"] for name in names})


def show_bars(loans, chosen, name, horizontal=False):
    """Show a bar chart for one filter column."""
    measure = st.session_state["measure"]
    title = f"{measure} by {FILTERS[name]['title'].lower()}"
    figure = charts.draw_bars(loans, chosen, name, measure, horizontal)
    table = dashboard_data.make_group_table(dashboard_data.filter_loans(loans, chosen, skip=[name]), [name])
    show_chart_box(name, title, "", figure, tidy_table(table, [name]), [name])


def show_heat_map(loans, chosen, row_name, column_name):
    """Show a heat map for two filter columns."""
    measure = st.session_state["measure"]
    title = f"{FILTERS[row_name]['title']} and {FILTERS[column_name]['title'].lower()}"
    figure = charts.draw_heat_map(loans, chosen, row_name, column_name, measure)
    selected = dashboard_data.filter_loans(loans, chosen, skip=[row_name, column_name])
    table = dashboard_data.make_group_table(selected, [row_name, column_name])
    show_chart_box(f"{row_name}_{column_name}", title, measure.lower(), figure, tidy_table(table, [row_name, column_name]), [row_name, column_name])


def show_top_cards(cards):
    """First row: two big dark cards and two white cards."""
    columns = st.columns([1.35, 1.35, 1, 1])
    for position, card in enumerate(cards):
        with columns[position]:
            theme.show_card(card, look="dark" if position < 2 else "")


# ---------- 4. Right panel ----------

def show_filter_panel(loans, with_limit=False):
    """Show the measure, the filters and the riskiest groups."""
    with st.container(key="panel_measure"):
        if with_limit:
            st.slider("PD limit (%)", min_value=1, max_value=90, key="limit")
        st.selectbox("Measure in the charts", MEASURES, key="measure")

    with st.container(key="panel_filters"):
        theme.show_pill("Filters")
        for name, item in FILTERS.items():
            label_column, box_column = st.columns([1, 1.5])
            with label_column:
                st.markdown(f'<div class="filter-name">{item["title"]}</div>', unsafe_allow_html=True)
            with box_column:
                st.multiselect(item["title"], item["values"], key="filter_" + name, placeholder="All", label_visibility="collapsed")
        st.button("Clear all filters", on_click=clear_filters, width="stretch", type="primary")
        st.toggle("Show tables", key="show_tables")

    if not with_limit:
        selected = dashboard_data.filter_loans(loans, get_chosen())
        with st.container(key="panel_risky"):
            theme.show_pill("Riskiest groups")
            rows = []
            if len(selected) > 0:
                for row in dashboard_data.get_risky_groups(selected).to_dict("records"):
                    rows.append([f"{row['Default rate']:.1f}%", row["group"], f"{row['Number of loans']:,}"])
            if rows:
                theme.show_list(rows)
            st.caption("Only groups with 100 loans or more")


# ---------- 5. Pages ----------

def get_loan_cards(loans, all_loans):
    """Make the six number cards of the first three pages."""
    totals = dashboard_data.get_totals(loans)
    share = totals["Number of loans"] / len(all_loans) * 100
    money_share = totals["Money in default"] / totals["Money lent"] * 100
    average_loan = totals["Money lent"] / totals["Number of loans"]
    all_rate = dashboard_data.get_totals(all_loans)["Default rate"]
    return [
        {"name": "Money Lent", "value": f"{totals['Money lent']:,}", "note": f"Average loan {average_loan:,.0f}", "icon": "account_balance"},
        {"name": "Money in Default", "value": f"{totals['Money in default']:,}", "note": f"{money_share:.2f}% of the money lent", "icon": "money_off"},
        {"name": "Loans", "value": f"{totals['Number of loans']:,}", "note": f"{share:.2f}% of all loans", "icon": "description"},
        {"name": "Default Rate", "value": f"{totals['Default rate']:.2f}%", "note": f"All loans: {all_rate:.2f}%", "icon": "percent"},
        {"name": "Defaults", "value": f"{totals['Defaults']:,}", "note": "Loans not paid back", "icon": "warning"},
        {"name": "Average PD", "value": f"{totals['Average PD']:.2f}%", "note": "Predicted by the model", "icon": "monitoring"},
    ]


def show_decision_ring(loans):
    """Show how many loans are approved, reviewed and declined."""
    names = list(theme.DECISION_COLOURS)
    counts = []
    for name in names:
        counts.append(int((loans["decision"] == name).sum()))

    biggest = counts.index(max(counts))
    share = counts[biggest] / len(loans) * 100
    with st.container(key="box_ring"):
        theme.show_box_title("Loans by Decision")
        if st.session_state.get("show_tables", False):
            st.dataframe(pd.DataFrame({"Decision": names, "Loans": counts}), hide_index=True)
        else:
            theme.show_ring(names, counts, list(theme.DECISION_COLOURS.values()), f"{share:.1f}%", names[biggest], f"{counts[biggest]:,} loans")


def show_portfolio_page(loans, chosen):
    selected = dashboard_data.filter_loans(loans, chosen)
    cards = get_loan_cards(selected, loans)
    show_top_cards(cards[:4])

    left, middle, right = st.columns([1.35, 0.85, 1.75])
    with left:
        show_decision_ring(selected)
    with middle:
        theme.show_card(cards[4], look="tall")
        theme.show_card(cards[5], look="tall")
    with right:
        show_bars(loans, chosen, "loan_to_income")

    left, middle, right = st.columns([1, 1.2, 1.35])
    with left:
        show_bars(loans, chosen, "home")
    with middle:
        show_bars(loans, chosen, "loan_reason", horizontal=True)
    with right:
        show_bars(loans, chosen, "grade")


def show_customer_page(loans, chosen):
    cards = get_loan_cards(dashboard_data.filter_loans(loans, chosen), loans)
    show_top_cards(cards[:4])

    left, middle, right = st.columns([1.6, 0.85, 1.6])
    with left:
        show_bars(loans, chosen, "income_group")
    with middle:
        theme.show_card(cards[4], look="tall")
        theme.show_card(cards[5], look="tall")
    with right:
        show_bars(loans, chosen, "age_group")

    left, right = st.columns([1, 1.6])
    with left:
        show_bars(loans, chosen, "default_before")
    with right:
        show_heat_map(loans, chosen, "home", "income_group")


def show_risk_page(loans, chosen):
    cards = get_loan_cards(dashboard_data.filter_loans(loans, chosen), loans)
    show_top_cards(cards[:4])

    left, middle, right = st.columns([1.6, 0.85, 1.6])
    with left:
        show_heat_map(loans, chosen, "home", "loan_to_income")
    with middle:
        theme.show_card(cards[4], look="tall")
        theme.show_card(cards[5], look="tall")
    with right:
        show_heat_map(loans, chosen, "income_group", "loan_to_income")

    left, right = st.columns([1.35, 1])
    with left:
        show_heat_map(loans, chosen, "loan_reason", "grade")
    with right:
        show_heat_map(loans, chosen, "default_before", "grade")


def write_share(part, whole):
    """Write part / whole as a percent. If there is nothing to divide, write a dash."""
    if whole == 0:
        return "–"
    return f"{part / whole * 100:.2f}%"


def show_decision_page(loans, chosen):
    model_info = get_model()[1]
    selected = dashboard_data.filter_loans(loans, chosen)
    totals = dashboard_data.get_totals(selected)
    limit = st.session_state["limit"]
    limit_table = dashboard_data.make_limit_table(selected, model_info)
    row = limit_table[limit_table["PD limit (%)"] == limit].iloc[0]

    good_loans = totals["Number of loans"] - totals["Defaults"]
    defaults_stopped = totals["Defaults"] - row["Missed defaults"]
    cost_of_approving_all = totals["Defaults"] * model_info["cost_missed_default"]
    saved = cost_of_approving_all - row["Cost of mistakes"]

    show_top_cards([
        {"name": "Cost of Mistakes", "value": f"{row['Cost of mistakes']:,}", "note": f"Points, with a PD limit of {limit}%", "icon": "payments"},
        {"name": "Cost Saved", "value": write_share(saved, cost_of_approving_all), "note": "Against approving every loan", "icon": "savings"},
        {"name": "Loans", "value": f"{totals['Number of loans']:,}", "note": write_share(totals["Number of loans"], len(loans)) + " of all loans", "icon": "description"},
        {"name": "Below the Limit", "value": f"{row['Loans below the limit']:,}", "note": write_share(row["Loans below the limit"], totals["Number of loans"]) + " of these loans", "icon": "check_circle"},
    ])

    left, middle, right = st.columns([1.6, 0.85, 1.6])
    with left:
        show_chart_box("cost", "Cost for each PD limit", "default = 5, good loan = 1", charts.draw_cost_line(limit_table, limit), limit_table)
    with middle:
        theme.show_card({"name": "Defaults Stopped", "value": f"{defaults_stopped:,}", "note": write_share(defaults_stopped, totals["Defaults"]) + " of defaults", "icon": "shield"}, look="tall")
        theme.show_card({"name": "Good Loans Stopped", "value": f"{row['Good loans stopped']:,}", "note": write_share(row["Good loans stopped"], good_loans) + " of good loans", "icon": "block"}, look="tall")
    with right:
        pd_table = dashboard_data.make_pd_table(selected)
        show_chart_box("pd_groups", "Loans by predicted PD", "", charts.draw_pd_groups(pd_table), pd_table)

    left, right = st.columns([1, 1.6])
    with left:
        show_bars(loans, chosen, "decision")
    with right:
        show_heat_map(loans, chosen, "decision", "loan_to_income")


def show_model_page():
    model_info = get_model()[1]
    tables = get_model_tables()
    app_model = tables["model_scores"].iloc[4]

    show_top_cards([
        {"name": "ROC-AUC", "value": f"{app_model['test_auc']:.4f}", "note": "App model. 1 is perfect, 0.5 is guessing", "icon": "speed"},
        {"name": "Cost Saved", "value": f"{model_info['saving_percent']}%", "note": "Against approving every test loan", "icon": "savings"},
        {"name": "PR-AUC", "value": f"{app_model['test_pr_auc']:.4f}", "note": "Guessing gives 0.219", "icon": "target"},
        {"name": "KS", "value": f"{app_model['test_ks']:.4f}", "note": "Gap: good and bad loans", "icon": "compare_arrows"},
    ])

    left, middle, right = st.columns([1.6, 0.85, 1.6])
    with left:
        show_chart_box("models", "ROC-AUC of the five models", "", charts.draw_model_scores(tables["model_scores"]), tables["model_scores"])
    with middle:
        theme.show_card({"name": "Without Easy Loans", "value": f"{model_info['test_auc_without_easy_loans']:.4f}", "note": "ROC-AUC without renters above 30%", "icon": "filter_alt"}, look="tall")
        theme.show_card({"name": "Fairness Gap", "value": f"{model_info['fairness_gap_points']:.2f} pts", "note": "Between age groups", "icon": "balance"}, look="tall")
    with right:
        show_chart_box("calibration", "Predicted PD against real defaults", "- - perfect", charts.draw_calibration(tables["calibration"]), tables["calibration"])

    left, right = st.columns([1.35, 1])
    with left:
        show_chart_box("importance", "Most important facts", "average SHAP value", charts.draw_importance(tables["shap_importance"]), tables["shap_importance"])
    with right:
        show_chart_box("fairness", "Good payers who are approved", "by age", charts.draw_fairness(tables["fairness"]), tables["fairness"])


def show_model_panel():
    """Right panel of the model page: facts and the seven checks."""
    model_info = get_model()[1]
    with st.container(key="panel_facts"):
        theme.show_pill("Model facts")
        theme.show_list([
            [f"{model_info['training_loans']:,}", "Training loans", ""],
            [f"{model_info['test_loans']:,}", "Test loans", ""],
            [f"{model_info['approve_limit']:.0%}", "Approve below this PD", ""],
            [f"{model_info['decline_limit']:.0%}", "Decline from this PD", ""],
            [f"{model_info['loan_to_income_limit']:.0%}", "Review above this loan-to-income", ""],
        ])

    checks = get_model_tables()["model_checks"]
    short_names = ["Same score in 5 parts (std)", "Overfitting gap", "PD gap", "Cost at 16% (50%: 3,320)", "Stability (PSI)", "Approval ratio by age", "SHAP reasons make sense"]
    with st.container(key="panel_checks"):
        theme.show_pill(f"{checks['passed'].sum()} of {len(checks)} checks passed")
        rows = []
        for position, check in checks.iterrows():
            rows.append([check["result"], short_names[position], "✓ pass" if check["passed"] else "✗ fail"])
        theme.show_list(rows)
        st.toggle("Show tables", key="show_tables")
        st.caption("The filters do not change this page.")


# ---------- 6. Loan application ----------

def show_application_form():
    """Show the form. Return the answers, or None if the button was not clicked."""
    with st.container(key="panel_form"):
        theme.show_pill("Applicant")
        with st.form("applicant_form", border=False):
            income = st.number_input("Income in one year", min_value=4000, max_value=2000000, value=55000, step=1000)
            loan_amount = st.number_input("Loan amount", min_value=500, max_value=35000, value=12000, step=500)
            home = st.selectbox("Home ownership", HOME_CHOICES)
            loan_reason = st.selectbox("Reason for the loan", REASON_CHOICES)
            years_in_work = st.number_input("Years in work", min_value=0, max_value=60, value=4)
            years_unknown = st.checkbox("Years in work are not known")
            default_before = st.radio("Did the applicant default before?", ["No", "Yes"], horizontal=True)
            clicked = st.form_submit_button("Check the application", type="primary", width="stretch")

    if years_unknown:
        years_in_work = None
    return clicked, make_applicant(income, years_in_work, loan_amount, home, loan_reason, default_before)


def check_application(applicant, use_language_model):
    """Calculate the PD, the decision, the explanation and the memo."""
    model, model_info = get_model()
    assessment = assess_applicant(model, model_info, applicant)
    if use_language_model:
        explanation, writer, note = explain(assessment)
    else:
        explanation = write_simple_explanation(assessment)
        writer = "Simple writer"
        note = "This is an example. Fill in the form to check another applicant."
    memo = make_memo(assessment, explanation, writer, model_info)

    # Save the result, so it stays on the page after a click on "Download"
    st.session_state["result"] = {
        "assessment": assessment, "explanation": explanation, "writer": writer, "note": note, "memo": memo,
    }


def show_application_result(result):
    """Show the numbers, the reasons, the explanation and the memo."""
    model_info = get_model()[1]
    assessment = result["assessment"]
    explanation = result["explanation"]
    decision = assessment["decision"]
    band = dashboard_data.get_income_band(assessment["loan_to_income"])
    similar = query_portfolio(get_portfolio(), {"home": assessment["home"], "loan_to_income_band": band})
    similar_rate = "–"
    if similar["loans"] > 0:
        similar_rate = f"{similar['default_rate_percent']:.2f}%"

    decision_notes = {"Approve": "Low risk", "Review": "A loan officer must check", "Decline": "High risk"}
    decision_icons = {"Approve": "check_circle", "Review": "manage_search", "Decline": "cancel"}
    show_top_cards([
        {"name": "Decision", "value": decision, "note": decision_notes[decision], "icon": decision_icons[decision]},
        {"name": "Loan Amount", "value": f"{assessment['loan_amount']:,.0f}", "note": f"Income {assessment['income']:,.0f} a year", "icon": "payments"},
        {"name": "Loan-to-Income", "value": f"{assessment['loan_to_income'] * 100:.0f}%", "note": "Above 30% needs a review", "icon": "percent"},
        {"name": "Expected Loss", "value": f"{assessment['pd'] * assessment['loan_amount']:,.0f}", "note": "PD × loan, if nothing is recovered", "icon": "trending_down"},
    ])

    left, middle, right = st.columns([1.35, 0.85, 1.75])
    with left:
        with st.container(key="box_applicant_ring"):
            theme.show_box_title("Default Risk (PD)")
            risk = round(assessment["pd"] * 1000)
            theme.show_ring(["Default", "Pay back"], [risk, 1000 - risk], [theme.GOLD, theme.GREEN], assessment["pd_text"], decision, "Decision")
    with middle:
        theme.show_card({"name": "Similar Loans", "value": f"{similar['loans']:,}", "note": f"{assessment['home']}, {band}", "icon": "groups"}, look="tall")
        theme.show_card({"name": "Their Default Rate", "value": similar_rate, "note": "Real past loans", "icon": "history"}, look="tall")
    with right:
        reasons_table = assessment["shap_row"].round(3).reset_index()
        reasons_table.columns = ["Fact", "SHAP value"]
        show_chart_box("reasons", "Why? The reasons (SHAP)", "", charts.draw_reasons(assessment["shap_row"]), reasons_table)

    left, right = st.columns([1.5, 1])
    with left:
        with st.container(key="box_text_explanation"):
            theme.show_box_title("Explanation for the applicant")
            st.write(explanation["summary"])
            for reason in explanation["reasons"]:
                st.markdown(f"- **{reason['factor']}:** {reason['text']}")
            if decision == "Review" and assessment["pd"] < model_info["approve_limit"]:
                st.info("The PD is low, but the loan is above 30% of income. The safety rule sends it to a loan officer.")
            st.caption(f"Written by: {result['writer']}. {result['note']}")
    with right:
        with st.container(key="box_text_memo"):
            theme.show_box_title("Credit memo", "for the loan officer")
            st.write("The memo has the applicant, the PD, the decision, the risks and the explanation.")
            st.download_button("Download the memo", data=result["memo"], file_name="credit_memo.txt", mime="text/plain", type="primary", width="stretch")
            with st.expander("Read the memo here"):
                st.code(result["memo"], language=None)


# ---------- 7. Ask the data ----------

def show_question_page():
    """Answer questions about the loans, with or without the language model."""
    loans = get_portfolio()
    with st.container(key="box_text_question"):
        theme.show_box_title("Ask in plain English")
        if llm_is_ready():
            question = st.text_input("Example: What is the default rate for renters with debt consolidation loans?")
            if question:
                try:
                    with st.spinner("Looking for the answer..."):
                        answer, tool_results = ask_portfolio(question, loans)
                    st.write(answer)
                    if tool_results:
                        with st.expander("Numbers used for this answer"):
                            st.json(tool_results)
                except anthropic.APIError:
                    st.warning("The language model is not available now. Please use the boxes below.")
        else:
            st.info("Questions in plain English need an API key. The boxes below work without a key.")

    filters = {}
    with st.container(key="box_text_choices"):
        theme.show_box_title("Or build your question", "default rate of loans with...")
        labels = {
            "home": "Home ownership", "loan_reason": "Loan reason", "grade": "Lender grade",
            "default_before": "Default before", "income_group": "Income group", "loan_to_income_band": "Loan-to-income",
        }
        columns = st.columns(3)
        for position, filter_name in enumerate(labels):
            choices = ["All"] + get_filter_choices(loans)[filter_name]
            with columns[position % 3]:
                choice = st.selectbox(labels[filter_name], choices)
            if choice != "All":
                filters[filter_name] = choice

    result = query_portfolio(loans, filters)
    if result["loans"] == 0:
        st.warning("No loans match these choices.")
        return
    show_top_cards([
        {"name": "Default Rate", "value": f"{result['default_rate_percent']:.2f}%", "note": "Loans not paid back", "icon": "percent"},
        {"name": "Loans", "value": f"{result['loans']:,}", "note": "Loans that match", "icon": "description"},
        {"name": "Defaults", "value": f"{result['defaults']:,}", "note": "Loans not paid back", "icon": "warning"},
        {"name": "Average Loan", "value": f"{result['average_loan']:,}", "note": "Money for each loan", "icon": "payments"},
    ])
    if result["loans"] < 100:
        st.warning("This group is small. The default rate is not very certain.")


# ---------- 8. Show the chosen page ----------

def show_menu():
    """Show the side menu and return the chosen page."""
    with st.sidebar:
        st.markdown(
            '<div class="logo"><span class="icon">account_balance</span></div><div class="app-name">Bank Credit<br>Risk Monitor</div><div class="author">by Nabamit Dutta</div>',
            unsafe_allow_html=True,
        )
        page = st.radio("Pages", list(PAGE_NOTES), key="page", label_visibility="collapsed")
    return page


def show_loan_pages(page):
    """Show one of the four pages that use the filters."""
    loans = get_loans()
    main, panel = st.columns([3.25, 1])
    with panel:
        show_filter_panel(loans, with_limit=page == "Lending Decisions")
    with main:
        theme.show_title(page, PAGE_NOTES[page])
        chosen = get_chosen()
        if len(dashboard_data.filter_loans(loans, chosen)) == 0:
            st.warning("No loans match these filters. Remove a filter to see data.")
        elif page == "Portfolio Overview":
            show_portfolio_page(loans, chosen)
        elif page == "Customer Profile":
            show_customer_page(loans, chosen)
        elif page == "Risk Matrix":
            show_risk_page(loans, chosen)
        else:
            show_decision_page(loans, chosen)


def show_app():
    """Run the dashboard."""
    theme.show_style()
    prepare_filters()
    page = show_menu()

    if page == "Model Performance":
        main, panel = st.columns([3.25, 1])
        with main:
            theme.show_title(page, PAGE_NOTES[page])
            show_model_page()
        with panel:
            show_model_panel()

    elif page == "Loan Application":
        main, panel = st.columns([3.25, 1])
        with panel:
            clicked, applicant = show_application_form()
        if clicked or "result" not in st.session_state:
            with st.spinner("Checking the application..."):
                check_application(applicant, use_language_model=clicked)
        with main:
            theme.show_title(page, PAGE_NOTES[page])
            show_application_result(st.session_state["result"])

    elif page == "Ask the Data":
        theme.show_title(page, PAGE_NOTES[page])
        show_question_page()

    else:
        show_loan_pages(page)


show_app()
