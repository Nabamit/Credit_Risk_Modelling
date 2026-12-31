# Raw data

This page has links to the raw data. The file itself is not in this folder.

## Dataset: Credit Risk Dataset

| | |
|---|---|
| **Original source** | [Kaggle: Credit Risk Dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset), shared by laotse |
| **Same file on GitHub** | [credit_risk_dataset.csv](https://raw.githubusercontent.com/Nabamit/Credit_Risk_Modelling/31f98e1/data/credit_risk_dataset.csv) (first version of this repo). The cleaning notebook reads this link |
| **Licence** | CC0 (public domain) |
| **Size** | 32,581 rows and 12 columns |
| **One row is** | One loan |

The Kaggle page says that the columns **simulate** credit bureau data. So these are not real customers.

### First 5 rows

| person_age | person_income | person_home_ownership | person_emp_length | loan_intent | loan_grade | loan_amnt | loan_int_rate | loan_status | loan_percent_income | cb_person_default_on_file | cb_person_cred_hist_length |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22 | 59000 | RENT | 123 | PERSONAL | D | 35000 | 16.02 | 1 | 0.59 | Y | 3 |
| 21 | 9600 | OWN | 5 | EDUCATION | B | 1000 | 11.14 | 0 | 0.1 | N | 2 |
| 25 | 9600 | MORTGAGE | 1 | MEDICAL | C | 5500 | 12.87 | 1 | 0.57 | N | 3 |
| 23 | 65500 | RENT | 4 | MEDICAL | C | 35000 | 15.23 | 1 | 0.53 | N | 2 |
| 24 | 54400 | RENT | 8 | MEDICAL | C | 35000 | 14.27 | 1 | 0.55 | Y | 4 |

### Columns

| Column | Type | Missing | Values | Meaning |
|---|---|---|---|---|
| `person_age` | Whole number | 0 | 20 to 144 | Age in years |
| `person_income` | Whole number | 0 | 4,000 to 6,000,000 | Income in one year |
| `person_home_ownership` | Text | 0 | MORTGAGE, OTHER, OWN, RENT | Type of home |
| `person_emp_length` | Whole number | 895 | 0 to 123 | Years in work |
| `loan_intent` | Text | 0 | DEBTCONSOLIDATION, EDUCATION, HOMEIMPROVEMENT, MEDICAL, PERSONAL, VENTURE | Reason for the loan |
| `loan_grade` | Text | 0 | A, B, C, D, E, F, G | Risk grade from the lender: A is best, G is worst |
| `loan_amnt` | Whole number | 0 | 500 to 35,000 | Money borrowed |
| `loan_int_rate` | Decimal number | 3,116 | 5.42 to 23.22 | Interest rate in percent |
| `loan_status` | Whole number | 0 | 0 to 1 | **Target.** 1 = default, 0 = paid |
| `loan_percent_income` | Decimal number | 0 | 0 to 0.83 | Loan divided by income, as stored in the raw file |
| `cb_person_default_on_file` | Text | 0 | N, Y | Did the person default before? |
| `cb_person_cred_hist_length` | Whole number | 0 | 2 to 30 | Length of credit history in years |

### Problems in the raw file

| Problem | Rows |
|---|---|
| Exact copies of other rows | 165 |
| Age above 100 (up to 144) | 5 |
| Years in work above 60 (123) | 2 |
| Years in work missing | 895 |
| Interest rate missing | 3,116 |
| Loan-to-income ratio is wrong | 375 |

The table counts all raw rows. See [clean_data.md](../Clean_Data/clean_data.md) for the fixes.
