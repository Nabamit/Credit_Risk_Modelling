# Credit Risk Modelling

A lender loses money when borrowers do not pay back their loans. This project studies 32,409 loans. It finds **who defaults more often**, builds a **model** that gives each applicant a risk score, and shows everything in one **Streamlit dashboard** for a bank.

**Tools:** Python, pandas, SciPy, scikit-learn, SHAP, Streamlit, Plotly, Claude API (optional), Kaggle Notebooks

**Live dashboard:** [Open the Bank Credit Risk Monitor](https://bank-credit-risk-monitor.streamlit.app) | [What is on each page](Dashboard/dashboard.md)

The dashboard sleeps when nobody uses it. If you see a sleep page, click the button to wake it up and wait about a minute.

**Report:** [Read the PDF report](Report/credit_risk_report.pdf)

![Demo of the dashboard: filters, clicks, PD limit and a loan application](images/demo.gif)

## Main results

- **21.87%** of loans end in default (7,088 of 32,409). They hold 24.75% of the money lent.
- **Loan size against income** is the strongest sign. Above 30% of income, the default rate jumps from 22.11% to 69.14%.
- **All 2,357 renters** with a loan above 30% of income defaulted. For home owners and people with a mortgage it is only 23.97%.
- The **app model** has a ROC-AUC of **0.904** on 6,482 test loans. It does not use the lender's grade, the interest rate or age.
- With a PD limit of 16%, the cost of mistakes is **69.1% lower** than if every loan is approved. This uses the cost rule in [Step 4](#step-4-build-and-test-the-model).

**PD** means probability of default: the chance that a loan is not paid back.

> The data is simulated. Do not use this project for real credit decisions.

![Default rate by loan-to-income, grade, income and home ownership](images/02_strongest_links.png)

## Questions

1. How big is the default problem?
2. Which facts about the borrower are linked to default?
3. Which facts about the loan are linked to default?
4. Which risks together are the most dangerous?
5. How well does the lender's own grade show the risk?
6. Can a model find risky loans before the lender gives a grade?

## File structure

```
Credit_Risk_Modelling/
├── README.md                             Main page (you are here)
├── LICENSE                               Licence file of this repo
├── credit_risk_model.ipynb               Main notebook: cleaning, EDA, models and model tests
├── app.py                                Streamlit dashboard: Bank Credit Risk Monitor
├── requirements.txt                      Python packages
├── Raw_Data/
│   └── raw_data.md                       Links to the raw data and what it contains
├── Clean_Data/
│   ├── clean_data.md                     What the clean file contains
│   ├── credit_risk_cleaning.ipynb        Cleaning notebook
│   └── credit_risk_clean.csv             Clean data
├── Analysis/
│   ├── analyze_data.md                   Tests used and what they showed
│   └── credit_risk_analysis.ipynb        Analysis notebook
├── Dashboard/
│   ├── dashboard.md                      Pages, filters and how to open it
│   ├── credit_risk_story.ipynb           The story in charts. It makes the dashboard data
│   ├── dashboard_data.csv                Data used by the dashboard
│   └── outputs/                          Every story chart as PNG and HTML
├── Report/
│   └── credit_risk_report.pdf            Full report
├── model/                                Saved model and its result tables
├── helpers/                              Python functions used by the dashboard
├── prompts/                              Prompt files with version numbers
├── tests/                                Tests for numbers, explanations, the model and the dashboard
└── images/                               Pictures used on this page
```

## Step by step

### Step 1. Get the raw data

**Where:** [Raw_Data/raw_data.md](Raw_Data/raw_data.md)

The data is the [Credit Risk Dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) from Kaggle. It has 32,581 loans and 12 columns.

### Step 2. Clean the data

**Where:** [Clean_Data/credit_risk_cleaning.ipynb](Clean_Data/credit_risk_cleaning.ipynb) | **Details:** [Clean_Data/clean_data.md](Clean_Data/clean_data.md)

| Problem | Found | What was done |
|---|---|---|
| Copies of other rows | 165 | Removed |
| Age above 100 | 5 | Removed |
| More than 60 years in work | 2 | Removed |
| Missing years in work | 895 | Kept empty and marked |
| Missing interest rate | 3,116 | Kept empty and marked |
| Wrong loan-to-income ratio | 375 | Calculated again in a new column |

The last problem is important. All 375 loans with a wrong ratio were defaults. So the mistake gave away the answer. This is called a **data leak**. The model uses the new, correct column.

### Step 3. Analyse the data

**Where:** [Analysis/credit_risk_analysis.ipynb](Analysis/credit_risk_analysis.ipynb) | **Details:** [Analysis/analyze_data.md](Analysis/analyze_data.md)

The analysis looks at one column, then two together, then three. It has 11 hypothesis tests with effect sizes.

### Step 4. Build and test the model

**Where:** [credit_risk_model.ipynb](credit_risk_model.ipynb)

Five models were trained on 25,927 loans and tested on 6,482 other loans.

| Model | ROC-AUC | PR-AUC | KS | Brier |
|---|---|---|---|---|
| 1. Logistic regression, with grade | 0.8705 | 0.6968 | 0.5904 | 0.1443 |
| 2. Gradient boosting, with grade | 0.9486 | 0.9072 | 0.7602 | 0.0504 |
| 3. Logistic regression, no grade | 0.8193 | 0.6322 | 0.4904 | 0.1698 |
| 4. Gradient boosting, no grade | 0.9058 | 0.8201 | 0.6360 | 0.0821 |
| **5. App model** | **0.9041** | **0.8140** | **0.6361** | **0.0840** |

Higher is better for the first three scores. Lower is better for Brier.

**Why is model 2 not in the app?** It uses the lender's grade and interest rate. A new applicant does not have them yet. The app model also leaves out age and credit history.

The app gives one of three decisions:

| Decision | Rule | Share of test loans | Real default rate |
|---|---|---|---|
| Approve | PD below 16% | 63.01% | 5.36% |
| Review | PD from 16% to 50%, or loan above 30% of income | 24.16% | 27.59% |
| Decline | PD of 50% or more | 12.84% | 92.19% |

The 16% limit has the lowest cost on the training loans. The cost rule is: a missed default costs 5, and a stopped good loan costs 1. The 5 is an assumption from the project instructions.

| Model test | Result | Needed |
|---|---|---|
| Same score on different parts of the data (standard deviation) | 0.005 | below 0.01 |
| Overfitting: training AUC minus test AUC | 0.0267 | below 0.03 |
| Biggest gap between PD and real default rate | 0.0455 | below 0.05 |
| Cost at 16% against cost at 50% | 2,193 and 3,320 | lower |
| Stability (PSI) | 0.0031 | below 0.1 |
| Lowest approval rate / highest approval rate, by age | 0.86 | at least 0.8 |
| Reasons that make sense (SHAP) | 5 of 5 | all |

![Importance of each fact in the app model](images/shap_importance.png)

### Step 5. Open the dashboard

**Where:** [app.py](app.py) | **Details:** [Dashboard/dashboard.md](Dashboard/dashboard.md)

The dashboard is called **Bank Credit Risk Monitor**. [Open it here](https://bank-credit-risk-monitor.streamlit.app). It has seven pages: Portfolio Overview, Customer Profile, Risk Matrix, Lending Decisions, Model Performance, Loan Application and Ask the Data. A click on a bar or a cell filters the other charts. The notebook [credit_risk_story.ipynb](Dashboard/credit_risk_story.ipynb) makes its data.

![First page of the dashboard](images/dashboard.png)

### Step 6. Check a loan application

**Where:** the page Loan Application | **Prompts:** [prompts/](prompts/README.md)

1. Fill in the form.
2. See the PD and the decision.
3. See the reasons in a SHAP chart.
4. Read the explanation in simple words.
5. Download the credit memo.

The page **Ask the Data** answers questions about all loans.

![Loan application with a high risk](images/loan_application.png)

**The model makes the decision, not the language model.** The language model only writes the text. Before the text is shown, [checks](helpers/checks.py) look for wrong numbers, wrong reasons and forbidden words. If a check fails, the app uses a simple text with fixed sentences. It also does this when there is no API key.

### Step 7. Read the report

**Where:** [Report/credit_risk_report.pdf](Report/credit_risk_report.pdf)

The report tells the full story, from the raw data to the conclusion.

## Results

| Question | Answer |
|---|---|
| 1. How big is the problem? | 21.87% of loans and 24.75% of the money are in default |
| 2. Which borrower facts matter? | Lowest income group (43.32%), renting (31.61%) and a past default (37.86%). Age has almost no link |
| 3. Which loan facts matter? | A loan above 30% of income. The loan reason has a smaller effect: from 14.86% (venture) to 28.68% (debt consolidation) |
| 4. Which risks together? | Renting **and** a loan above 30% of income: all 2,357 loans defaulted |
| 5. Does the lender's grade work? | Yes. The rate goes from 9.96% (A) to 98.44% (G), with a big jump between C (20.76%) and D (59.05%) |
| 6. Can a model find risk without the grade? | Yes. ROC-AUC is 0.904. Without the easy loans (renters above 30%) it is 0.856 |

### Renting and a big loan together

![Default rate by home ownership and loan-to-income](images/04_home_and_ratio.png)

### More risks, more defaults

A loan gets one flag for each risk: renting, a loan above 30% of income, the lowest income group, a past default.

![Default rate by number of risk flags](images/06_risk_flags.png)

### The PD is close to the real default rate

![Model PD against the real default rate](images/08_calibration.png)

## Fairness notes

- The model does not use age. It also does not use credit history, because it can be a hidden sign of age.
- We still compared age groups. The approval rate is 61.29% for ages 20-25 and 71.29% for ages 41 and above. The ratio is 0.86. A common rule asks for at least 0.8.
- Among people who **did pay back**, 74.98% of the youngest group and 84.46% of the oldest group were approved. This is a **gap of 9.48 points**. It was not fixed, only measured.
- The oldest group has only 310 test loans, so its numbers are less certain.
- The data has no gender, race or address. So we **cannot** check fairness for these groups.
- The explanation text may not mention age, gender, race or religion. A test checks this.

![Approval of people who paid back, by age group](images/11_fairness.png)

## Conclusion

The loan size against income is the most important sign, and it is most dangerous for renters. A simple rule "refuse every loan above 30% of income" is too strict, because most home owners in this group pay back. It is better to use the PD: approve low risk, check medium risk by hand, and decline high risk.

## Limits

- **The data is simulated.** A group with exactly 100% defaults is not normal in real life. Real scores would probably be lower.
- **Only given loans are in the data.** People who were refused are missing.
- **There are no dates.** We cannot test the model on later loans.
- **The cost of 5 to 1 is an assumption.** Another cost gives another limit.
- **The results show links, not causes.**
- **The language model was not tested live.** No API key was available. The tests use a fake language model, and the demo shows the simple text.
- The dashboard's Lending Decisions page uses all 32,409 loans, and the model notebook uses 6,482 test loans. So the numbers there are a little different.

## How to run

You need Python 3.12.

```bash
git clone https://github.com/Nabamit/Credit_Risk_Modelling.git
cd Credit_Risk_Modelling
pip install -r requirements.txt
streamlit run app.py
```

The dashboard opens in your browser at http://localhost:8501.

Run the tests:

```bash
pytest tests
```

**Optional:** to let the language model write the explanation, set an API key first. Use `set ANTHROPIC_API_KEY=your-key` in Windows cmd, `$env:ANTHROPIC_API_KEY="your-key"` in PowerShell, or `export ANTHROPIC_API_KEY=your-key` on Mac and Linux. Each explanation then costs a small amount of money.

**Order of the notebooks:** cleaning, analysis, `credit_risk_model.ipynb`, story.

## Data source and licence

- **Data:** [Credit Risk Dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) on Kaggle, shared by laotse. Licence: CC0 (public domain).
- **Code:** see [LICENSE](LICENSE).

## Author

**Nabamit Dutta** | [GitHub](https://github.com/Nabamit)
