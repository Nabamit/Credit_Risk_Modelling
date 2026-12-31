# Analysis

**Notebook:** [credit_risk_analysis.ipynb](credit_risk_analysis.ipynb) | **Data:** [credit_risk_clean.csv](../Clean_Data/credit_risk_clean.csv), 32,409 loans

## Questions and answers

| Question | Answer |
|---|---|
| 1. How big is the default problem? | 7,088 of 32,409 loans default (21.87%). They hold 24.75% of the money lent |
| 2. Which facts about the borrower are linked to default? | Low income, renting and a past default. Age has almost no link |
| 3. Which facts about the loan are linked to default? | Loan-to-income above 30%. The loan reason has a smaller effect |
| 4. Which risks together are the most dangerous? | Renting **and** a loan above 30% of income. All 2,357 loans defaulted |
| 5. How well does the lender's own grade show the risk? | Very well. There is a big jump between grade C and grade D |

## What was done

| Part | What it shows | Charts |
|---|---|---|
| One column (univariate) | How the values are spread | Histograms, bar charts |
| Two columns (bivariate) | Default rate for each group | Bar charts, box plots, correlation |
| Three columns (multivariate) | Default rate for two risks together | Heat maps, risk flags |
| Information Value | Which columns separate good and bad loans best | Table |
| Hypothesis tests | If a difference could be only luck | Table |

## Default rate by group

| Fact | Groups |
|---|---|
| Loan-to-income | Up to 10%: 11.55%, 11-20%: 14.96%, 21-30%: 22.11%, 31-40%: 69.14%, above 40%: 74.58% |
| Lender grade | A 9.96%, B 16.32%, C 20.76%, D 59.05%, E 64.49%, F 70.54%, G 98.44% |
| Income group | Q1 (lowest) 43.32%, Q2 23.54%, Q3 18.25%, Q4 14.61%, Q5 (highest) 9.16% |
| Home ownership | Rent 31.61%, Other 31.13%, Mortgage 12.62%, Own 7.49% |
| Default before | Yes 37.86%, No 18.44% |
| Loan reason | Debt consolidation 28.68%, Medical 26.76%, Home improvement 26.15%, Personal 19.89%, Education 17.26%, Venture 14.86% |
| Age group | 20-25: 23.13%, 26-30: 20.90%, 31-40: 20.36%, 41 and above: 21.40% |

Small groups: "Other" home (106 loans), grade F (241) and grade G (64). Their rates are less certain.

## Hypothesis tests

**H0** (null hypothesis) means "there is no link". If the p-value is below 0.05, the difference is probably not luck, and we reject H0. We did 11 tests, so the p-values are corrected with the **Holm** method.

The file is large, so even very small differences have small p-values. The **effect size** shows if a difference is important. For both effect sizes: about 0.1 is small, 0.3 is medium and 0.5 is large.

### Groups and default: chi-square test

**Question:** is the default rate different between the groups? **H0:** default does not depend on the group. **Why this test:** both columns are groups, and every expected count is 5 or more (the lowest is 14.0). **Effect size:** Cramer's V.

| Fact | p-value (Holm) | Effect size | Meaning |
|---|---|---|---|
| Loan-to-income band | below 1e-300 | 0.444 | Medium link |
| Lender grade | below 1e-300 | 0.415 | Medium link |
| Home ownership | below 1e-300 | 0.242 | Small link |
| Default before | 1.7e-227 | 0.179 | Small link |
| Loan reason | 1.9e-109 | 0.127 | Small link |

### Numbers and default: Mann-Whitney U test

**Question:** are the numbers different for paid loans and defaulted loans? **H0:** the values of both groups come from the same distribution. **Why this test:** the numbers do not follow a normal curve, and some incomes are very high. **Effect size:** rank-biserial correlation. A plus sign means that defaulted loans have higher values.

| Fact | p-value (Holm) | Effect size | Meaning |
|---|---|---|---|
| Loan-to-income | below 1e-300 | 0.450 | Medium: defaulted loans are bigger against income |
| Interest rate | below 1e-300 | 0.447 | Medium: defaulted loans have higher rates |
| Income | below 1e-300 | -0.380 | Medium: borrowers who default earn less |
| Years in work | 3.0e-67 | -0.137 | Small: borrowers who default worked for less time |
| Loan amount | 7.4e-52 | 0.118 | Small: defaulted loans are bigger |
| Age | 5.2e-10 | -0.048 | Very small: almost no use |

**Result:** H0 is rejected in all 11 tests. But only loan-to-income, grade, interest rate and income have a medium effect. No effect is large.

## Information Value

Information Value (IV) is a score that banks use to rank columns. Above 0.3 is strong. Below 0.02 is almost no use.

| Column | IV |
|---|---|
| Loan-to-income | 0.955 |
| Lender grade | 0.879 |
| Income group | 0.461 |
| Home ownership | 0.375 |
| Default before | 0.164 |
| Loan reason | 0.096 |
| Age group | 0.005 |

## Risks together

A loan gets one flag for each risk: renting, loan above 30% of income, lowest income group, past default.

| Flags | Loans | Default rate |
|---|---|---|
| 0 | 11,118 | 7.15% |
| 1 | 12,527 | 13.81% |
| 2 | 6,482 | 41.73% |
| 3 | 2,066 | 79.48% |
| 4 | 216 | 100.00% |

## Recommendations

1. Do not give renters a loan above 30% of their income. In this data, all of them defaulted.
2. Check home owners above 30% by hand. Only 23.97% of own and mortgage loans in this group default.
3. Look again at grade D and below. More than half of these loans default.
4. Ask for more proof when years in work are missing. These loans default in 31.68% of cases, against 21.59% for the others.
5. Do not use age.

## Limits

- The data is simulated. Test every rule on real loans first.
- The results show links, not causes.
- Refused applicants are not in the data.
- Tests with interest rate and years in work use only the known values.
