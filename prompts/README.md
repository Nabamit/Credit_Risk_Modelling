# Prompts

Each prompt is a text file. The version number is in the file name.

| File | Used for | Version | Date |
|---|---|---|---|
| [explanation_v1.txt](explanation_v1.txt) | Explains a decision to the applicant | 1 | 2026-12-31 |
| [credit_memo_v1.txt](credit_memo_v1.txt) | Fixed form for the memo. The language model does not change this form | 1 | 2026-12-31 |
| [portfolio_question_v1.txt](portfolio_question_v1.txt) | Answers questions about the portfolio with a tool | 1 | 2026-12-31 |

## How to change a prompt

1. Copy the file and give it the next number, for example `explanation_v2.txt`. Do not change the old file.
2. Change the file name at the top of `helpers/explainer.py` or `helpers/portfolio_chat.py`.
3. Run the tests: `pytest tests`.
4. Add a line to the table above.

The memo shows the prompt version, so you always know which prompt made the text.
