"""Charts of the dashboard. Every function returns a Plotly figure."""
import plotly.graph_objects as go

from helpers.dashboard_data import FILTERS, PERCENT_MEASURES, filter_loans, make_group_table
from helpers.theme import DARK_GREEN, GOLD, GREEN, GREY, LINE_GREY, PALE_GREEN, TEXT

# Light green to dark green, for the heat maps
HEAT_COLOURS = [(240, 247, 236), (160, 205, 140), (16, 124, 15), (8, 63, 6)]

# Each measure shows two bars: a light bar and a dark bar next to it
BAR_PAIRS = {
    "Default rate": ["Average PD", "Default rate"],
    "Average PD": ["Average PD", "Default rate"],
    "Number of loans": ["Number of loans", "Defaults"],
    "Money lent": ["Money lent", "Money in default"],
    "Money in default": ["Money lent", "Money in default"],
}


def finish_figure(figure, left=8, bottom=4, top=8):
    """Give every chart the same clean look."""
    figure.update_layout(
        margin=dict(l=left, r=8, t=top, b=bottom),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Source Sans, Segoe UI, sans-serif", size=12, color=TEXT),
        showlegend=False,
        dragmode=False,
        clickmode="event+select",
        hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#8fbd8f"),
        barcornerradius=1,
        uniformtext=dict(minsize=11, mode="show"),
    )
    figure.update_xaxes(automargin=True, gridcolor=LINE_GREY, zeroline=False, fixedrange=True)
    figure.update_yaxes(automargin=True, gridcolor=LINE_GREY, zeroline=False, fixedrange=True)
    return figure


def format_value(value, measure):
    """Write a number in a short way: 21.9%, 145.1M, 52K or 803."""
    if measure in PERCENT_MEASURES:
        return f"{value:.1f}%"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 10_000:
        return f"{value / 1_000:.0f}K"
    return f"{value:,.0f}"


def make_hover_text(row, title):
    """Write the exact numbers that appear when the mouse is on a bar."""
    return (
        f"<b>{title}</b><br>"
        f"Default rate: {row['Default rate']:.2f}%<br>"
        f"Average PD: {row['Average PD']:.2f}%<br>"
        f"Loans: {row['Number of loans']:,.0f}<br>"
        f"Defaults: {row['Defaults']:,.0f}<br>"
        f"Money lent: {row['Money lent']:,.0f}<br>"
        f"Money in default: {row['Money in default']:,.0f}"
    )


def draw_bars(loans, chosen, name, measure, horizontal=False):
    """Draw a light bar and a dark bar for each group. A click on a bar changes the filter."""
    # The chart does not use its own filter. So the other bars stay on the page.
    table = make_group_table(filter_loans(loans, chosen, skip=[name]), [name])
    table = table.set_index(name)

    labels = []
    hovers = []
    opacities = []
    for label in FILTERS[name]["values"]:
        if label in table.index:
            labels.append(label)
            hovers.append(make_hover_text(table.loc[label].astype(object), label))
            is_faded = len(chosen[name]) > 0 and label not in chosen[name]
            opacities.append(0.25 if is_faded else 1)

    figure = go.Figure()
    for bar_measure, colour in zip(BAR_PAIRS[measure], [PALE_GREEN, GREEN]):
        values = [table.loc[label, bar_measure] for label in labels]
        # Only the dark bar has a number, so the chart stays easy to read
        texts = None
        if colour == GREEN:
            texts = [format_value(value, bar_measure) for value in values]
        figure.add_bar(
            name=bar_measure,
            x=values if horizontal else labels,
            y=labels if horizontal else values,
            orientation="h" if horizontal else "v",
            marker=dict(color=colour, opacity=opacities),
            text=texts,
            textposition="outside",
            textangle=0,
            constraintext="none",
            cliponaxis=False,
            customdata=[[label] for label in labels],
            hovertext=hovers,
            hoverinfo="text",
            # Our own faded colour shows the choice, so Plotly must not change the bars
            selected=dict(marker=dict(opacity=1)),
            unselected=dict(marker=dict(opacity=1)),
        )
    finish_figure(figure, top=26)
    figure.update_layout(
        barmode="group", bargap=0.35, bargroupgap=0.08, showlegend=True,
        legend=dict(orientation="h", x=1, xanchor="right", y=1.0, yanchor="bottom", font_size=10, traceorder="reversed", itemwidth=30),
    )

    unit = "%" if measure in PERCENT_MEASURES else ""
    if horizontal:
        # Extra space on the right for the numbers
        highest = max(table[BAR_PAIRS[measure]].max())
        figure.update_xaxes(ticksuffix=unit, nticks=4, showgrid=False, range=[0, highest * 1.4])
        figure.update_yaxes(autorange="reversed", type="category", showgrid=False)
    else:
        figure.update_yaxes(ticksuffix=unit, nticks=5)
        figure.update_xaxes(type="category", tickangle=0)
    return figure


def get_heat_colour(share):
    """Mix two colours of the scale. share goes from 0 (light) to 1 (dark)."""
    place = min(max(share, 0), 1) * 3
    first = min(int(place), 2)
    part = place - first
    mixed = []
    for start, end in zip(HEAT_COLOURS[first], HEAT_COLOURS[first + 1]):
        mixed.append(round(start + (end - start) * part))
    return f"rgb({mixed[0]},{mixed[1]},{mixed[2]})"


def draw_heat_map(loans, chosen, row_name, column_name, measure):
    """Draw one coloured cell for each pair of groups.

    Each cell is a bar with height 1, because Streamlit can read clicks on bars.
    """
    table = make_group_table(filter_loans(loans, chosen, skip=[row_name, column_name]), [row_name, column_name])
    table = table.set_index([row_name, column_name])
    highest = 100
    if measure not in PERCENT_MEASURES and len(table) > 0:
        highest = max(table[measure].max(), 1)

    row_labels = FILTERS[row_name]["values"]
    column_labels = FILTERS[column_name]["values"]
    figure = go.Figure()

    for row_position, row_label in enumerate(row_labels):
        texts = []
        hovers = []
        colours = []
        text_colours = []
        opacities = []
        for column_label in column_labels:
            if (row_label, column_label) in table.index:
                row = table.loc[(row_label, column_label)].astype(object)
                share = row[measure] / highest
                texts.append(format_value(row[measure], measure))
                hovers.append(make_hover_text(row, f"{row_label} | {column_label}"))
                colours.append(get_heat_colour(share))
                text_colours.append("white" if share > 0.5 else TEXT)
            else:
                texts.append("–")
                hovers.append("No loans")
                colours.append("#f3f5f3")
                text_colours.append(GREY)

            row_is_out = len(chosen[row_name]) > 0 and row_label not in chosen[row_name]
            column_is_out = len(chosen[column_name]) > 0 and column_label not in chosen[column_name]
            opacities.append(0.3 if row_is_out or column_is_out else 1)

        figure.add_bar(
            x=column_labels,
            y=[1] * len(column_labels),
            base=[row_position] * len(column_labels),
            marker=dict(color=colours, opacity=opacities, line=dict(color="white", width=2), cornerradius=3),
            width=1,
            text=texts,
            textposition="inside",
            insidetextanchor="middle",
            textangle=0,
            textfont=dict(color=text_colours, size=12),
            customdata=[[row_label, column_label] for column_label in column_labels],
            hovertext=hovers,
            hoverinfo="text",
            # Without these two lines, Streamlit does not see the click
            selected=dict(marker=dict(opacity=1)),
            unselected=dict(marker=dict(opacity=1)),
        )

    finish_figure(figure)
    figure.update_layout(barmode="overlay")

    # Short labels fit under narrow cells
    short_labels = []
    for label in column_labels:
        short_labels.append(label.replace("Up to ", "≤").replace("Above ", ">").replace(" (lowest)", " low").replace(" (highest)", " high"))
    figure.update_xaxes(type="category", showgrid=False, tickangle=0, tickvals=column_labels, ticktext=short_labels)
    figure.update_yaxes(
        range=[len(row_labels), 0],
        tickvals=[position + 0.5 for position in range(len(row_labels))],
        ticktext=row_labels,
        showgrid=False,
    )
    return figure


def draw_cost_line(limit_table, chosen_limit):
    """Show the cost of mistakes for every PD limit."""
    chosen_row = limit_table[limit_table["PD limit (%)"] == chosen_limit].iloc[0]
    figure = go.Figure()
    figure.add_scatter(
        x=limit_table["PD limit (%)"],
        y=limit_table["Cost of mistakes"],
        mode="lines",
        line=dict(color=GREEN, width=2.5),
        fill="tozeroy",
        fillcolor="rgba(197,225,176,0.45)",
        customdata=limit_table[["Missed defaults", "Good loans stopped"]],
        hovertemplate="<b>PD limit %{x}%</b><br>Cost: %{y:,}<br>Missed defaults: %{customdata[0]:,}<br>Good loans stopped: %{customdata[1]:,}<extra></extra>",
    )
    finish_figure(figure)
    figure.add_vline(x=chosen_limit, line_dash="dash", line_color=GREY, line_width=1.5)
    figure.add_scatter(
        x=[chosen_limit], y=[chosen_row["Cost of mistakes"]], mode="markers",
        marker=dict(color=GOLD, size=13, line=dict(color="white", width=2)), hoverinfo="skip",
    )
    figure.update_layout(hovermode="x")
    figure.update_xaxes(ticksuffix="%", title="PD limit", showgrid=False, range=[0, 90])
    figure.update_yaxes(rangemode="tozero", tickformat=",", nticks=5)
    return figure


def draw_pd_groups(pd_table):
    """Show paid and defaulted loans for each PD group."""
    figure = go.Figure()
    for name, colour in [("Default", GREEN), ("Paid", PALE_GREEN)]:
        figure.add_bar(
            name=name, x=pd_table["PD"], y=pd_table[name], width=0.65,
            marker=dict(color=colour, line=dict(color="white", width=1)),
            hovertemplate="<b>PD %{x}</b><br>" + name + ": %{y:,} loans<extra></extra>",
        )
    finish_figure(figure)
    figure.update_layout(barmode="stack", showlegend=True, legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="top"))
    figure.update_xaxes(type="category", tickangle=0, tickfont_size=10, title="PD (%)", tickvals=pd_table["PD"], ticktext=[label.split("-")[0] + "+" for label in pd_table["PD"]])
    figure.update_yaxes(tickformat=",", nticks=5)
    return figure


def draw_model_scores(scores):
    """Compare the five models. The app model has the main colour."""
    names = []
    for name in scores["model"]:
        names.append(name.replace("Logistic regression", "Logistic").replace("Gradient boosting", "Boosting"))

    figure = go.Figure()
    figure.add_bar(
        x=scores["test_auc"], y=names, orientation="h", width=0.6,
        marker_color=[PALE_GREEN, PALE_GREEN, PALE_GREEN, PALE_GREEN, GREEN],
        text=[f"{value:.4f}" for value in scores["test_auc"]], textposition="outside", cliponaxis=False,
        customdata=scores[["test_pr_auc", "test_ks", "test_brier", "cv_auc"]],
        hovertemplate="<b>%{y}</b><br>ROC-AUC: %{x:.4f}<br>PR-AUC: %{customdata[0]:.4f}<br>KS: %{customdata[1]:.4f}<br>Brier: %{customdata[2]:.4f}<br>5-fold ROC-AUC: %{customdata[3]:.4f}<extra></extra>",
    )
    finish_figure(figure)
    figure.update_xaxes(range=[0, 1.22], tickvals=[0, 0.25, 0.5, 0.75, 1])
    figure.update_yaxes(autorange="reversed", showgrid=False)
    return figure


def draw_calibration(calibration):
    """Compare the PD of the model with the real default rate."""
    figure = go.Figure()
    figure.add_scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=GREY, dash="dash", width=1.5), hoverinfo="skip")
    figure.add_scatter(
        x=calibration["predicted_pd"] * 100, y=calibration["real_default_rate"] * 100, mode="lines+markers",
        line=dict(color=GREEN, width=2), marker=dict(size=9, line=dict(color="white", width=1.5)),
        hovertemplate="PD from the model: %{x:.2f}%<br>Real default rate: %{y:.2f}%<extra></extra>",
    )
    finish_figure(figure)
    figure.update_xaxes(ticksuffix="%", title="PD from the model", nticks=6)
    figure.update_yaxes(ticksuffix="%", nticks=6)
    return figure


def draw_fairness(fairness):
    """Show how many good payers are approved in each age group."""
    figure = go.Figure()
    figure.add_bar(
        x=fairness["age_group"], y=fairness["approved_if_paid"], width=0.6, marker_color=GREEN,
        text=[f"{value:.1f}%" for value in fairness["approved_if_paid"]], textposition="inside", insidetextfont_color="white", textangle=0,
        customdata=fairness[["approval_rate", "loans"]],
        hovertemplate="<b>%{x}</b><br>Approved, if paid back: %{y:.2f}%<br>Approved, all: %{customdata[0]:.2f}%<br>Test loans: %{customdata[1]:,}<extra></extra>",
    )
    finish_figure(figure)
    figure.update_xaxes(type="category")
    figure.update_yaxes(ticksuffix="%", nticks=5)
    return figure


def draw_importance(importance):
    """Show which facts are the most important for the model."""
    figure = go.Figure()
    figure.add_bar(
        x=importance["importance"], y=importance["factor"], orientation="h", width=0.6, marker_color=GREEN,
        text=[f"{value:.2f}" for value in importance["importance"]], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:.4f}<extra></extra>",
    )
    finish_figure(figure)
    figure.update_xaxes(range=[0, importance["importance"].max() * 1.12], nticks=5)
    figure.update_yaxes(autorange="reversed", showgrid=False)
    return figure


def draw_reasons(shap_row):
    """Show the reasons for one applicant. Gold raises the risk and green lowers it."""
    order = shap_row.abs().sort_values().index
    values = shap_row.loc[order]
    colours = []
    for value in values:
        colours.append(GOLD if value > 0 else GREEN)

    figure = go.Figure()
    figure.add_bar(
        x=values.values, y=values.index, orientation="h", width=0.6, marker_color=colours,
        text=[f"{value:+.2f}" for value in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:+.2f}<extra></extra>",
    )
    finish_figure(figure)
    space = values.abs().max() * 0.25
    figure.update_xaxes(range=[min(values.min(), 0) - space, max(values.max(), 0) + space], title="← lowers the risk  |  raises the risk →", zeroline=True, zerolinecolor=DARK_GREEN)
    figure.update_yaxes(showgrid=False)
    return figure
