"""Write the explanation for one applicant.

There are two writers:
1. The language model (Claude), if an API key is set.
2. The simple writer, which fills fixed sentences. It works without internet.

If the language model fails, or its text does not pass the checks,
the app uses the simple writer.
"""
import json
import os
from datetime import date, datetime
from pathlib import Path
from string import Template

import anthropic

from helpers.checks import run_all_checks

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
EXPLANATION_PROMPT = "explanation_v1.txt"
MEMO_TEMPLATE = "credit_memo_v1.txt"
LOG_FILE = PROJECT_FOLDER / "logs" / "llm_log.jsonl"

# You can choose another model with the environment variable LLM_MODEL
LLM_MODEL = os.environ.get("LLM_MODEL", "claude-opus-5-6")

NEXT_STEPS = {
    "Approve": "Your loan is approved for the next step.",
    "Review": "Your application needs a review by a loan officer.",
    "Decline": "Your application is declined. You can ask for a person to check this decision.",
}


def read_prompt(file_name):
    """Read one text file from the prompts folder."""
    path = PROJECT_FOLDER / "prompts" / file_name
    return path.read_text(encoding="utf-8")


def llm_is_ready():
    """The language model is used only if an API key is set."""
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def choose_reasons(assessment):
    """Take up to 4 factors that explain the decision."""
    if assessment["decision"] == "Approve":
        needed_direction = "lowers risk"
    else:
        needed_direction = "raises risk"

    chosen = []
    for item in assessment["top_factors"]:
        if item["direction"] == needed_direction:
            chosen.append(item)
    return chosen[:4]


def write_simple_sentence(item):
    """Write one sentence for one factor."""
    factor = item["factor"]
    value = item["value"]
    if item["direction"] == "raises risk":
        effect = "This raises the risk."
    else:
        effect = "This lowers the risk."

    if factor == "Income":
        return f"Your income is {value}. {effect}"
    if factor == "Loan amount":
        return f"You ask for a loan of {value}. {effect}"
    if factor == "Loan-to-income":
        return f"The loan is {value} of your income for one year. {effect}"
    if factor == "Years in work":
        return f"Your time in work: {value}. {effect}"
    if factor == "Home ownership":
        return f"Your type of home: {value}. {effect}"
    if factor == "Loan reason":
        return f"Your reason for the loan: {value}. {effect}"
    if factor == "Default before":
        if value == "Yes":
            return f"You have a past default on file. {effect}"
        return f"You have no past default on file. {effect}"
    raise ValueError("Unknown factor: " + factor)


def write_simple_explanation(assessment):
    """Fill fixed sentences with the facts. No language model is used."""
    next_step = NEXT_STEPS[assessment["decision"]]
    summary = f"{next_step} The model gives a probability of default of {assessment['pd_text']}."

    # The safety rule can send a low-risk loan to review. Then we say it clearly.
    reasons = []
    for item in choose_reasons(assessment):
        reasons.append({"factor": item["factor"], "text": write_simple_sentence(item)})
    return {"summary": summary, "reasons": reasons}


def make_facts(assessment):
    """The facts for the language model. Age is not in the list, so it cannot be used."""
    factors = []
    for item in assessment["top_factors"]:
        factors.append({
            "factor": item["factor"],
            "value": item["value"],
            "direction": item["direction"],
        })
    return {
        "decision": assessment["decision"],
        "probability_of_default": assessment["pd_text"],
        "top_factors": factors,
    }


def save_to_log(facts, answer, problems):
    """Save the question, the answer and the problems, so that a person can check them later."""
    LOG_FILE.parent.mkdir(exist_ok=True)
    record = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "model": LLM_MODEL,
        "prompt": EXPLANATION_PROMPT,
        "facts": facts,
        "answer": answer,
        "problems": problems,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def ask_llm(assessment, client=None):
    """Ask Claude to write the explanation. The answer is JSON with a fixed form."""
    facts = make_facts(assessment)

    factor_names = []
    for item in facts["top_factors"]:
        factor_names.append(item["factor"])

    # This form allows only the top-5 factors as reasons
    answer_form = {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "reasons": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "factor": {"type": "string", "enum": factor_names},
                        "text": {"type": "string"},
                    },
                    "required": ["factor", "text"],
                    "additionalProperties": False,
                },
            },
        },
        "required": ["summary", "reasons"],
        "additionalProperties": False,
    }

    if client is None:
        client = anthropic.Anthropic(timeout=60)

    response = client.messages.create(
        model=LLM_MODEL,
        max_tokens=16000,
        system=read_prompt(EXPLANATION_PROMPT),
        messages=[{"role": "user", "content": json.dumps(facts, indent=2)}],
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": answer_form},
        },
    )

    # Any other stop reason means that the answer is not complete
    if response.stop_reason != "end_turn":
        raise ValueError("The language model did not finish: " + str(response.stop_reason))

    answer_text = ""
    for block in response.content:
        if block.type == "text":
            answer_text = block.text
    return json.loads(answer_text)


def explain(assessment, client=None):
    """Return the explanation, the name of the writer and a note for the user."""
    simple = write_simple_explanation(assessment)

    if client is None and not llm_is_ready():
        return simple, "Simple writer", "No API key is set, so the app uses fixed sentences."

    try:
        answer = ask_llm(assessment, client)
    except anthropic.AuthenticationError:
        return simple, "Simple writer", "The API key is not correct, so the app uses fixed sentences."
    except anthropic.RateLimitError:
        return simple, "Simple writer", "Too many requests, so the app uses fixed sentences."
    except anthropic.APIStatusError as error:
        return simple, "Simple writer", f"The language model returned error {error.status_code}, so the app uses fixed sentences."
    except anthropic.APIConnectionError:
        return simple, "Simple writer", "There is no connection to the language model, so the app uses fixed sentences."
    except ValueError as error:
        return simple, "Simple writer", f"{error}. The app uses fixed sentences."

    problems = run_all_checks(answer, assessment)
    save_to_log(make_facts(assessment), answer, problems)

    if problems:
        return simple, "Simple writer", "The text of the language model did not pass the checks: " + "; ".join(problems)
    return answer, "Language model (" + LLM_MODEL + ")", "The text passed all checks."


def make_factor_lines(assessment, direction):
    """Write one line for each factor with this direction."""
    lines = []
    for item in assessment["top_factors"]:
        if item["direction"] == direction:
            lines.append(f"- {item['factor']}: {item['value']}")
    if len(lines) == 0:
        lines.append("- None in the top 5 factors")
    return "\n".join(lines)


def make_memo(assessment, explanation, writer, model_info):
    """Fill the fixed memo form. The decision comes from the rule."""
    explanation_lines = [explanation["summary"]]
    for reason in explanation["reasons"]:
        explanation_lines.append("- " + reason["text"])

    template = Template(read_prompt(MEMO_TEMPLATE))
    return template.substitute(
        date=date.today().isoformat(),
        writer=writer,
        prompt_version=EXPLANATION_PROMPT.replace(".txt", ""),
        income=f"{assessment['income']:,.0f}",
        loan_amount=f"{assessment['loan_amount']:,.0f}",
        loan_to_income=f"{assessment['loan_to_income'] * 100:.0f}%",
        home=assessment["home"],
        loan_reason=assessment["loan_reason"],
        years_in_work=assessment["years_in_work"],
        default_before=assessment["default_before"],
        pd=assessment["pd_text"],
        decision=assessment["decision"],
        approve_limit=f"{model_info['approve_limit'] * 100:.0f}%",
        decline_limit=f"{model_info['decline_limit'] * 100:.0f}%",
        ratio_limit=f"{model_info['loan_to_income_limit'] * 100:.0f}%",
        risks=make_factor_lines(assessment, "raises risk"),
        positives=make_factor_lines(assessment, "lowers risk"),
        explanation="\n".join(explanation_lines),
    )
