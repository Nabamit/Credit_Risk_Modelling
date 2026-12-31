# Bank Credit Risk Monitor

A bank loses money when customers do not pay back their loans. This project studies 32,409 loans, finds **who defaults more often**, and **predicts the risk** of a new applicant in a Streamlit dashboard.

### [Open the live dashboard](https://bank-credit-risk-monitor.streamlit.app)

[PDF report](Report/credit_risk_report.pdf) | [Dashboard guide](Dashboard/dashboard.md) | [Model details](model/README.md) | [How to run](#how-to-run)

![Tour of the Streamlit dashboard](images/dashboard_demo.gif)

*The dashboard sleeps when nobody uses it. If you see a sleep page, click the button and wait about a minute.*

## Main results

| Loans | Default rate | Model score (ROC-AUC) | Cost saved |
|---|---|---|---|
| 32,409 | 21.87% | 0.904 | 69.1% |

- **Loan size against income** is the strongest sign. Above 30% of income, the default rate jumps from 22.11% to 69.14%.
- **All 2,357 renters** with a loan above 30% of income defaulted. For owners and people with a mortgage it is 23.97%.
- **Cost saved** compares the model with approving every loan, on 6,482 test loans. It uses an assumed cost of 5 for a missed default and 1 for a stopped good loan.

> The data is simulated. Do not use this project for real credit decisions.

## Architecture

![Architecture: raw data, cleaning, analysis, model and Streamlit dashboard](images/architecture.png)

## Project steps

### 1. Get the dataset

The data is the [Credit Risk Dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) on Kaggle: 32,581 loans and 12 columns. Click **Download** on Kaggle, or use this [direct CSV link](https://raw.githubusercontent.com/Nabamit/Credit_Risk_Modelling/31f98e1/data/credit_risk_dataset.csv). The cleaning notebook loads it for you.

**More:** [Raw_Data/raw_data.md](Raw_Data/raw_data.md)

### 2. Clean the data

172 bad rows were removed: 165 copies, 5 impossible ages and 2 impossible work years. Missing values were marked, not invented. A wrong loan-to-income column was calculated again, because its mistakes gave away the answer.

**More:** [Cleaning notebook](Clean_Data/credit_risk_cleaning.ipynb) | [Clean_Data/clean_data.md](Clean_Data/clean_data.md)

### 3. The dataset after cleaning

The clean file has 32,409 loans and 20 columns. One row is one loan. New columns give the correct loan-to-income, and simple groups for age, income and loan-to-income.

**More:** [Clean CSV file](Clean_Data/credit_risk_clean.csv) | [All columns explained](Clean_Data/clean_data.md#columns)

### 4. Analyse the data

The analysis looks at one column, then two together, then three. It has 11 hypothesis tests. Loan size against income, lender grade, interest rate and income have the strongest links with default. Age has almost none.

**More:** [Analysis notebook](Analysis/credit_risk_analysis.ipynb) | [Analysis/analyze_data.md](Analysis/analyze_data.md) | [Story in charts](Dashboard/credit_risk_story.ipynb)

### 5. Predict the risk

Five models were compared. The chosen model gives a **PD** (probability of default) without the lender's grade or the age. Below 16% is Approve, 16% to 50% is Review, and 50% or more is Decline. A loan above 30% of income also needs a review.

**More:** [Model notebook](credit_risk_model.ipynb) | [model/README.md](model/README.md)

### 6. Use the dashboard

The bank fills in a form and gets the risk, the decision, the reasons (SHAP), a simple explanation and a credit memo. A language model can write the explanation, but it never makes the decision.

**More:** [app.py](app.py) | [Dashboard/dashboard.md](Dashboard/dashboard.md) | [prompts/](prompts/README.md)

## Dashboard pages

| | |
|---|---|
| **Portfolio Overview**<br>The main numbers of all loans | **Customer Profile**<br>Which customers default more often |
| ![Portfolio Overview page](images/portfolio_overview.png) | ![Customer Profile page](images/customer_profile.png) |
| **Risk Matrix**<br>Two risks together | **Lending Decisions**<br>Move the PD limit and see the cost |
| ![Risk Matrix page](images/risk_matrix.png) | ![Lending Decisions page](images/lending_decisions.png) |
| **Model Performance**<br>How good the model is | **Loan Application**<br>Check one new applicant |
| ![Model Performance page](images/model_performance.png) | ![Loan Application page](images/loan_application.png) |

There is one more page, [**Ask the Data**](images/ask_the_data.png), for questions about the loans.

## Folders

| Folder or file | What is inside |
|---|---|
| [Raw_Data/](Raw_Data) | Where the data comes from and what it contains |
| [Clean_Data/](Clean_Data) | Cleaning notebook and clean CSV |
| [Analysis/](Analysis) | Analysis notebook, tests and answers |
| [credit_risk_model.ipynb](credit_risk_model.ipynb) | Main notebook: cleaning, EDA, models and model tests |
| [model/](model) | Saved model and its results |
| [app.py](app.py) | The Streamlit dashboard |
| [helpers/](helpers) | Python functions used by the dashboard |
| [Dashboard/](Dashboard) | Dashboard guide, its data and the story notebook |
| [prompts/](prompts) | Texts for the language model, with version numbers |
| [tests/](tests) | Tests for numbers, explanations, the model and the dashboard |
| [Report/](Report) | PDF report |

## How to run

You need Python 3.12.

```bash
git clone https://github.com/Nabamit/Credit_Risk_Modelling.git
cd Credit_Risk_Modelling
pip install -r requirements.txt
streamlit run app.py
```

Run the tests with `pytest tests`.

**Optional:** set `ANTHROPIC_API_KEY` to let the language model write the explanation. Each explanation then costs a small amount of money. Without a key, the dashboard uses fixed sentences.

## Fairness and limits

- **Age gap:** among people who paid back, 74.98% of ages 20-25 and 84.46% of ages 41 and above were approved. This gap of 9.48 points was measured, not fixed. The model does not use age.
- **Not checked:** the data has no gender, race or address, so fairness for these groups is unknown.
- **Simulated data:** a group with exactly 100% defaults is not normal in real life. Real scores would probably be lower.
- **Missing facts:** there are no dates and no refused applicants in the data.
- **Language model:** it was not tested live, because no API key was available.
- **Two sets of numbers:** the Lending Decisions page uses all loans, and the model results use 6,482 test loans. So "Cost Saved" is 66.94% there and 69.1% here.

## Tools

Python, pandas, SciPy, scikit-learn, SHAP, Plotly, Streamlit, Claude API (optional), Kaggle Notebooks

## Author and licence

**Nabamit Dutta** | [GitHub](https://github.com/Nabamit)

Code: see [LICENSE](LICENSE). Data: CC0 (public domain), shared by laotse on Kaggle.
