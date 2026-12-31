"""Credit risk app.

Page 1: applicant form -> PD -> SHAP chart -> explanation -> credit memo
Page 2: questions about the loan portfolio

Start it with:  streamlit run app.py
"""
import anthropic
import plotly.graph_objects as go
import streamlit as st

from helpers.explainer import explain, llm_is_ready, make_memo
from helpers.portfolio import get_filter_choices, load_portfolio, query_portfolio
from helpers.portfolio_chat import ask_portfolio
from helpers.risk_model import assess_applicant, load_model, make_applicant

RED = "#dc3c3d"
BLUE = "#2370cd"
DECISION_ICONS = {"Approve": "✅", "Review": "🔎", "Decline": "⛔"}

HOME_CHOICES = ["Rent", "Mortgage", "Own", "Other"]
REASON_CHOICES = ["Education", "Medical", "Venture", "Personal", "Debt consolidation", "Home improvement"]

st.set_page_config(page_title="Credit Risk App", page_icon="🏦", layout="wide")


# Streamlit runs this file again after every click.
# The cache keeps the model and the data in memory, so they load only once.
@st.cache_resource
def get_model():
    return load_model()


@st.cache_data
def get_loans():
    return load_portfolio()


def draw_shap_chart(assessment):
    """Draw one bar for each factor. Red raises the risk and blue lowers it."""
    shap_row = assessment["shap_row"]
    order = shap_row.abs().sort_values().index
    values = shap_row.loc[order]

    colours = []
    for value in values:
        if value > 0:
            colours.append(RED)
        else:
            colours.append(BLUE)

    figure = go.Figure()
    figure.add_bar(
        x=values.values,
        y=values.index,
        orientation="h",
        marker_color=colours,
        text=[f"{value:+.2f}" for value in values],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}: %{x:+.2f}<extra></extra>",
    )
    figure.update_layout(
        height=330,
        margin=dict(l=10, r=40, t=10, b=40),
        xaxis_title="← lowers the risk     |     raises the risk →",
        plot_bgcolor="white",
        showlegend=False,
    )
    figure.update_xaxes(zeroline=True, zerolinecolor="#666666", gridcolor="#e7e7e7")
    return figure


def show_form():
    """Show the form. Return the answers, or None if the button was not clicked."""
    with st.form("applicant_form"):
        st.subheader("1. Applicant")
        income = st.number_input("Income in one year", min_value=4000, max_value=2000000, value=55000, step=1000)
        loan_amount = st.number_input("Loan amount", min_value=500, max_value=35000, value=12000, step=500)
        home = st.selectbox("Home ownership", HOME_CHOICES)
        loan_reason = st.selectbox("Reason for the loan", REASON_CHOICES)
        years_in_work = st.number_input("Years in work", min_value=0, max_value=60, value=4)
        years_unknown = st.checkbox("Years in work are not known")
        default_before = st.radio("Did the applicant default before?", ["No", "Yes"], horizontal=True)
        clicked = st.form_submit_button("Check the application", type="primary", width="stretch")

    if not clicked:
        return None
    if years_unknown:
        years_in_work = None
    return make_applicant(income, years_in_work, loan_amount, home, loan_reason, default_before)


def show_result(result):
    """Show the PD, the decision, the chart, the explanation and the memo button."""
    assessment = result["assessment"]
    explanation = result["explanation"]
    decision = assessment["decision"]

    st.subheader("2. Result")
    column_1, column_2, column_3 = st.columns(3)
    column_1.metric("Probability of default", assessment["pd_text"])
    column_2.metric("Decision", DECISION_ICONS[decision] + " " + decision)
    column_3.metric("Loan-to-income", f"{assessment['loan_to_income'] * 100:.0f}%")

    st.subheader("3. Why? (SHAP chart)")
    st.plotly_chart(draw_shap_chart(assessment), width="stretch")

    st.subheader("4. Explanation")
    st.write(explanation["summary"])
    for reason in explanation["reasons"]:
        st.markdown(f"- **{reason['factor']}:** {reason['text']}")
    if decision == "Review" and assessment["pd"] < result["approve_limit"]:
        st.info("The PD is low, but the loan is above 30% of income. The safety rule sends it to a loan officer.")
    st.caption(f"Written by: {result['writer']}. {result['note']}")

    st.subheader("5. Credit memo")
    st.download_button("Download the memo", data=result["memo"], file_name="credit_memo.txt", mime="text/plain", type="primary")
    with st.expander("Read the memo here"):
        st.code(result["memo"], language=None)


def show_applicant_page():
    """Page 1: check one applicant."""
    model, model_info = get_model()
    left, right = st.columns([1, 2], gap="large")

    with left:
        applicant = show_form()

    if applicant is not None:
        with st.spinner("Checking the application..."):
            assessment = assess_applicant(model, model_info, applicant)
            explanation, writer, note = explain(assessment)
            memo = make_memo(assessment, explanation, writer, model_info)
        # Save the result, so it stays on the page after a click on "Download"
        st.session_state["result"] = {
            "assessment": assessment,
            "explanation": explanation,
            "writer": writer,
            "note": note,
            "memo": memo,
            "approve_limit": model_info["approve_limit"],
        }

    with right:
        if "result" in st.session_state:
            show_result(st.session_state["result"])
        else:
            st.info("Fill in the form and click **Check the application**.")


def show_portfolio_page():
    """Page 2: ask about the portfolio."""
    loans = get_loans()

    st.subheader("Ask a question")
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
                st.warning("The language model is not available now. Please use the filters below.")
    else:
        st.info("Questions in plain English need an API key. The filters below work without a key.")

    st.subheader("Or use the filters")
    labels = {
        "home": "Home ownership",
        "loan_reason": "Loan reason",
        "grade": "Lender grade",
        "default_before": "Default before",
        "income_group": "Income group",
        "loan_to_income_band": "Loan-to-income",
    }
    filters = {}
    columns = st.columns(3)
    for position, filter_name in enumerate(labels):
        choices = ["All"] + get_filter_choices(loans)[filter_name]
        with columns[position % 3]:
            choice = st.selectbox(labels[filter_name], choices)
        if choice != "All":
            filters[filter_name] = choice

    result = query_portfolio(loans, filters)
    if result["loans"] == 0:
        st.warning("No loans match these filters.")
        return

    column_1, column_2, column_3, column_4 = st.columns(4)
    column_1.metric("Loans", f"{result['loans']:,}")
    column_2.metric("Defaults", f"{result['defaults']:,}")
    column_3.metric("Default rate", f"{result['default_rate_percent']:.2f}%")
    column_4.metric("Average loan", f"{result['average_loan']:,}")
    if result["loans"] < 100:
        st.warning("This group is small. The default rate is not very certain.")


st.title("🏦 Credit Risk App")
st.caption("Student project by Nabamit Dutta. The data is simulated. Do not use this app for real decisions.")

applicant_tab, portfolio_tab = st.tabs(["Check an applicant", "Ask about the portfolio"])
with applicant_tab:
    show_applicant_page()
with portfolio_tab:
    show_portfolio_page()
