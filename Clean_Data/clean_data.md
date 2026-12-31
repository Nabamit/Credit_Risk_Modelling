# Clean data

## Files

| File | What it is |
|---|---|
| [credit_risk_cleaning.ipynb](credit_risk_cleaning.ipynb) | The cleaning notebook, with an explanation for every step |
| [credit_risk_clean.csv](credit_risk_clean.csv) | The clean data. All later steps use this file |

## Dataset: credit_risk_clean.csv

| | |
|---|---|
| **Size** | 32,409 rows and 20 columns |
| **One row is** | One loan |
| **Made from** | [The raw data](../Raw_Data/raw_data.md) |

### First 5 rows

| loan_id | person_age | person_income | person_home_ownership | person_emp_length | loan_intent | loan_grade | loan_amnt | loan_int_rate | loan_status | loan_percent_income | cb_person_default_on_file | cb_person_cred_hist_length | emp_length_missing | int_rate_missing | loan_to_income | ratio_mismatch | loan_to_income_band | age_group | income_group |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 21 | 9600 | Own | 5 | Education | B | 1000 | 11.14 | 0 | 0.1 | No | 2 | 0 | 0 | 0.1 | 0 | Up to 10% | 20-25 | Q1 (lowest) |
| 3 | 25 | 9600 | Mortgage | 1 | Medical | C | 5500 | 12.87 | 1 | 0.57 | No | 3 | 0 | 0 | 0.57 | 0 | Above 40% | 20-25 | Q1 (lowest) |
| 4 | 23 | 65500 | Rent | 4 | Medical | C | 35000 | 15.23 | 1 | 0.53 | No | 2 | 0 | 0 | 0.53 | 0 | Above 40% | 20-25 | Q4 |
| 5 | 24 | 54400 | Rent | 8 | Medical | C | 35000 | 14.27 | 1 | 0.55 | Yes | 4 | 0 | 0 | 0.64 | 1 | Above 40% | 20-25 | Q3 |
| 6 | 21 | 9900 | Own | 2 | Venture | A | 2500 | 7.14 | 1 | 0.25 | No | 2 | 0 | 0 | 0.25 | 0 | 21-30% | 20-25 | Q1 (lowest) |

`loan_id` starts at 2 here, because raw row 1 had 123 years in work and was removed.

### Columns

| Column | Type | Missing | Values | Meaning |
|---|---|---|---|---|
| `loan_id` | Whole number | 0 | 2 to 32,581 | Row number in the raw file, starting at 1 |
| `person_age` | Whole number | 0 | 20 to 94 | Age in years |
| `person_income` | Whole number | 0 | 4,000 to 2,039,784 | Income in one year |
| `person_home_ownership` | Text | 0 | Mortgage, Other, Own, Rent | Type of home |
| `person_emp_length` | Whole number | 887 | 0 to 41 | Years in work |
| `loan_intent` | Text | 0 | Debt consolidation, Education, Home improvement, Medical, Personal, Venture | Reason for the loan |
| `loan_grade` | Text | 0 | A, B, C, D, E, F, G | Risk grade from the lender: A is best, G is worst |
| `loan_amnt` | Whole number | 0 | 500 to 35,000 | Money borrowed |
| `loan_int_rate` | Decimal number | 3,094 | 5.42 to 23.22 | Interest rate in percent |
| `loan_status` | Whole number | 0 | 0 to 1 | **Target.** 1 = default, 0 = paid |
| `loan_percent_income` | Decimal number | 0 | 0 to 0.83 | Loan divided by income, as stored in the raw file |
| `cb_person_default_on_file` | Text | 0 | No, Yes | Did the person default before? |
| `cb_person_cred_hist_length` | Whole number | 0 | 2 to 30 | Length of credit history in years |
| `emp_length_missing` | Whole number | 0 | 0 to 1 | 1 = years in work are missing |
| `int_rate_missing` | Whole number | 0 | 0 to 1 | 1 = interest rate is missing |
| `loan_to_income` | Decimal number | 0 | 0 to 0.83 | Loan divided by income, calculated again. **Use this one** |
| `ratio_mismatch` | Whole number | 0 | 0 to 1 | 1 = the stored ratio was wrong |
| `loan_to_income_band` | Text | 0 | Up to 10%, 11-20%, 21-30%, 31-40%, Above 40% | Loan-to-income in 5 groups |
| `age_group` | Text | 0 | 20-25, 26-30, 31-40, 41 and above | Age in 4 groups |
| `income_group` | Text | 0 | Q1 (lowest), Q2, Q3, Q4, Q5 (highest) | Income in 5 groups of about the same size. Q1 is the lowest |

## What was changed

| Problem | Rows | Fix |
|---|---|---|
| Exact copies | 165 | Removed |
| Age above 100 | 5 | Removed. The true age is not known |
| Years in work above 60 | 2 | Removed. The people are 21 and 22 years old |
| Years in work missing | 887 | Kept empty, and marked in `emp_length_missing` |
| Interest rate missing | 3,094 | Kept empty, and marked in `int_rate_missing` |
| Wrong ratio | 374 | New column `loan_to_income` with the correct ratio |
| Labels in capital letters | All | Changed to easy labels, for example `RENT` to `Rent` |

These counts are after the bad rows were removed. So the last three numbers are a little smaller than on the raw data page.

**No missing value was invented.** The model notebook handles missing values later.

**Why does the wrong ratio matter?** All 374 loans with a wrong ratio are defaults. A model could learn the mistake and not the real risk. This is a data leak. So we do not use `loan_percent_income` in the model.

## Check: clean totals against raw totals

| Total | Raw | Removed | Clean |
|---|---|---|---|
| Loans | 32,581 | 172 | 32,409 |
| Defaults | 7,108 | 20 | 7,088 |
| Money lent | 312,431,300 | 1,548,400 | 310,882,900 |

Raw minus removed is equal to clean in every row. The default rate changed only from 21.82% to 21.87%.
