# Dashboard: Bank Credit Risk Monitor

This is a Streamlit dashboard for a bank. It shows the risk of all past loans, and it helps to decide on a new applicant.

![First page of the dashboard](../images/dashboard.png)

**Live version:** [Open the dashboard](https://bank-credit-risk-monitor.streamlit.app)

## How to open it on your computer

You need Python 3.12. Run these lines in the main folder of the project:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The dashboard opens in your browser at http://localhost:8501.

## Files

| File | What it is |
|---|---|
| [app.py](../app.py) | The dashboard: all pages |
| [helpers/theme.py](../helpers/theme.py) | Colours, page style and number cards |
| [helpers/charts.py](../helpers/charts.py) | The charts |
| [helpers/dashboard_data.py](../helpers/dashboard_data.py) | Filters, totals and tables |
| [dashboard_data.csv](dashboard_data.csv) | Data for the dashboard. The story notebook makes this file |
| [credit_risk_story.ipynb](credit_risk_story.ipynb) | The story in charts, with explanations and checks |
| [outputs/](outputs) | The 11 story charts as PNG pictures and HTML pages |

## Pages

| Page | What it shows |
|---|---|
| **Portfolio Overview** | Money lent, defaults, decisions, loan-to-income, home ownership, loan reason and lender grade |
| **Customer Profile** | Income group, age group, past default, and home with income |
| **Risk Matrix** | Four heat maps. Each one shows two facts together |
| **Lending Decisions** | Move the PD limit and see the cost of mistakes. Also: Approve, Review and Decline |
| **Model Performance** | Scores of the five models, calibration, SHAP, fairness and the seven checks |
| **Loan Application** | A form for one applicant. It gives the PD, the decision, the SHAP reasons, an explanation and a credit memo |
| **Ask the Data** | Questions about the loans, with an API key or with simple boxes |

**PD** means probability of default: the chance that a loan is not paid back.

## Filters

| Filter | Choices |
|---|---|
| Measure in the charts | Default rate, number of loans, money lent, money in default, average PD |
| Loan-to-income | 5 groups |
| Home ownership | Rent, Mortgage, Own, Other |
| Income group | 5 groups |
| Age group | 4 groups |
| Lender grade | A to G |
| Loan reason | 6 reasons |
| Past default | No, Yes |
| Decision | Approve, Review, Decline |

There is no date or map filter, because the data has no dates and no places.

## How to use it

- **Click a bar or a cell** to filter the other charts. Click it again to remove the filter.
- **Choose more than one value** in a filter to see them together.
- **Clear all filters** goes back to all loans.
- **Point at a chart** to see the exact numbers.
- **Show tables** changes the charts into tables.

## Good to know

- Each bar chart has two bars. For the default rate, the dark bar is the real default rate and the light bar is the average PD from the model. The PD does not use the lender grade. So the two bars are very different for the grades D to G.
- The Lending Decisions page uses all 32,409 loans. Each PD comes from a model that did not see that loan (5-fold prediction).
- The Model Performance page uses the 6,482 test loans, like the model notebook. The filters do not change this page. So "Cost Saved" is 66.94% on one page and 69.1% on the other.
- The PD limit slider uses only the PD. The Loan Application page also sends loans above 30% of income to review.
- "Expected Loss" is the PD multiplied by the loan amount. It assumes that the bank gets nothing back after a default.
