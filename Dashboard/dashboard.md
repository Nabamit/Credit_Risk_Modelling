# Dashboard

**Live version:** [Open the dashboard](https://nabamit.github.io/Credit_Risk_Modelling/Dashboard/dashboard.html)

## Files

| File | What it is |
|---|---|
| [dashboard.html](dashboard.html) | The interactive dashboard |
| [dashboard_data.js](dashboard_data.js) | Data for the dashboard. The story notebook makes this file |
| [credit_risk_story.ipynb](credit_risk_story.ipynb) | The story in charts, with explanations and checks |
| [outputs/](outputs) | The 11 story charts as PNG pictures and HTML pages |

## How to open it

- **Online:** use the link above.
- **On your computer:** download the repo and double-click `dashboard.html`. Keep `dashboard_data.js` in the same folder. You do not need internet.

GitHub shows the code of an HTML file, not the page. So use the live link to see it.

## Pages

| Page | What it shows |
|---|---|
| **Overview** | Loan-to-income, home ownership, loan reason and lender grade |
| **Borrowers** | Income group, age group, past default, and home with income |
| **Risks together** | Four heat maps. Each one shows two facts together |
| **Decisions** | Move the PD limit and see the cost of mistakes. Also: Approve, Review and Decline |
| **Model quality** | Scores of the five models, calibration, fairness and the seven checks |

**PD** means probability of default: the chance that a loan is not paid back.

## Slicers

| Slicer | Choices |
|---|---|
| Measure in the charts | Default rate, number of loans, money lent, money in default, average PD |
| Home ownership | Rent, Mortgage, Own, Other |
| Loan-to-income | 5 groups |
| Income group | 5 groups |
| Lender grade | A to G |
| Loan reason | 6 reasons |
| Default before | No, Yes |
| Age group | 4 groups |
| Model decision | Approve, Review, Decline |

There is no date or map slicer, because the data has no dates and no places.

## How to use it

- **Click a bar or a cell** to filter the other charts. Click it again to remove the filter.
- **Choose more than one value** in a slicer to see them together.
- **Clear all filters** goes back to all loans.
- **Point at a chart** to see the exact numbers.
- **Show table** changes a chart into a table.

## Good to know

- The Decisions page uses all 32,409 loans. Each PD comes from a model that did not see that loan (5-fold prediction).
- The Model quality page uses the 6,482 test loans, like the model notebook. The filters do not change this page. So "Cost saved" is 66.94% on one page and 69.1% on the other.
- The PD limit slider uses only the PD. The real app also sends loans above 30% of income to review.
