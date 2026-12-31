# Model

**Notebook:** [credit_risk_model.ipynb](../credit_risk_model.ipynb) | **See it live:** [Model Performance page](https://bank-credit-risk-monitor.streamlit.app)

![Model Performance page of the dashboard](../images/model_performance.png)

## Five models

All models were trained on 25,927 loans and tested on 6,482 other loans.

| Model | ROC-AUC | PR-AUC | KS | Brier |
|---|---|---|---|---|
| 1. Logistic regression, with grade | 0.8705 | 0.6968 | 0.5904 | 0.1443 |
| 2. Gradient boosting, with grade | 0.9486 | 0.9072 | 0.7602 | 0.0504 |
| 3. Logistic regression, no grade | 0.8193 | 0.6322 | 0.4904 | 0.1698 |
| 4. Gradient boosting, no grade | 0.9058 | 0.8201 | 0.6360 | 0.0821 |
| **5. App model** | **0.9041** | **0.8140** | **0.6361** | **0.0840** |

Higher is better for the first three scores. Lower is better for Brier.

**Why is model 2 not used?** It needs the lender's grade and interest rate. A new applicant does not have them yet. The app model also leaves out age and credit history.

## From PD to a decision

**PD** means probability of default: the chance that a loan is not paid back.

| Decision | Rule | Share of test loans | Real default rate |
|---|---|---|---|
| Approve | PD below 16% | 63.01% | 5.36% |
| Review | PD from 16% to 50%, or loan above 30% of income | 24.16% | 27.59% |
| Decline | PD of 50% or more | 12.84% | 92.19% |

The 16% limit has the lowest cost on the training loans. The cost rule is: a missed default costs 5, and a stopped good loan costs 1. The 5 is an assumption from the project instructions.

## Seven checks

| Model test | Result | Needed |
|---|---|---|
| Same score on different parts of the data (standard deviation) | 0.005 | below 0.01 |
| Overfitting: training AUC minus test AUC | 0.0267 | below 0.03 |
| Biggest gap between PD and real default rate | 0.0455 | below 0.05 |
| Cost at 16% against cost at 50% | 2,193 and 3,320 | lower |
| Stability (PSI) | 0.0031 | below 0.1 |
| Lowest approval rate / highest approval rate, by age | 0.86 | at least 0.8 |
| Reasons that make sense (SHAP) | 5 of 5 | all |

## Files

| File | What it is |
|---|---|
| [credit_risk_model.joblib](credit_risk_model.joblib) | The saved app model |
| [model_info.json](model_info.json) | Limits and main numbers of the app model |
| [model_scores.csv](model_scores.csv) | Scores of the five models |
| [model_checks.csv](model_checks.csv) | Results of the seven checks |
| [calibration.csv](calibration.csv) | PD against the real default rate |
| [decisions.csv](decisions.csv) | Approve, Review and Decline on the test loans |
| [limits.csv](limits.csv) | Cost for different PD limits |
| [fairness.csv](fairness.csv) | Approval rate by age group |
| [shap_importance.csv](shap_importance.csv) | Importance of each fact |
| [loan_scores.csv](loan_scores.csv) | PD and decision for all 32,409 loans |
