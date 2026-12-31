"""Safety checks for text that is written by a language model.

Each check returns a list of problems. An empty list means that the text is fine.
"""
import re

# Words about protected facts. They must never be in an explanation.
BLOCKED_WORDS = [
    "age", "aged", "old", "older", "young", "younger", "elderly", "birthday",
    "gender", "sex", "male", "female", "man", "woman",
    "race", "ethnic", "ethnicity", "nationality", "immigrant",
    "religion", "religious", "married", "unmarried", "divorced", "marital",
    "pregnant", "children", "family", "disabled", "disability",
]

# Words that clearly belong to one factor.
# If the text uses them, this factor must be in the top-5 list.
FACTOR_WORDS = {
    "Loan-to-income": ["loan-to-income", "loan to income", "compared with your income", "share of your income"],
    "Home ownership": ["home ownership", "your home", "you rent", "mortgage", "renting", "homeowner"],
    "Default before": ["default before", "defaulted before", "past default", "previous default"],
    "Years in work": ["years in work", "work history", "employment", "employed"],
    "Loan reason": ["loan reason", "reason for the loan", "purpose of the loan"],
}


def find_numbers(text):
    """Find all numbers in a text. '12,000' becomes 12000.0 and '35.5%' becomes 35.5."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    numbers = []
    for item in found:
        clean_item = item.replace(",", "")
        numbers.append(float(clean_item))
    return numbers


def join_explanation(explanation):
    """Put the summary and all reasons in one text."""
    parts = [explanation["summary"]]
    for reason in explanation["reasons"]:
        parts.append(reason["text"])
    return " ".join(parts)


def check_factors(explanation, assessment):
    """Faithfulness: every reason must be a real top-5 factor with the right direction."""
    problems = []

    directions = {}
    for item in assessment["top_factors"]:
        directions[item["factor"]] = item["direction"]

    if assessment["decision"] == "Approve":
        needed_direction = "lowers risk"
    else:
        needed_direction = "raises risk"

    for reason in explanation["reasons"]:
        factor = reason["factor"]
        if factor not in directions:
            problems.append(f"'{factor}' is not in the top-5 list")
        elif directions[factor] != needed_direction:
            problems.append(f"'{factor}' has the wrong direction for this decision")

    # Look for factors that are in the text but not in the top-5 list
    full_text = join_explanation(explanation).lower()
    for factor, words in FACTOR_WORDS.items():
        if factor in directions:
            continue
        for word in words:
            if word in full_text:
                problems.append(f"The text talks about '{factor}', but it is not in the top-5 list")
                break
    return problems


def check_numbers(explanation, assessment):
    """Every number in the text must be a number from the model result."""
    facts = [
        assessment["pd_text"],
        f"{assessment['income']:.0f}",
        f"{assessment['loan_amount']:.0f}",
        f"{assessment['loan_to_income'] * 100:.0f}",
        assessment["years_in_work"],
    ]
    allowed_numbers = set()
    for fact in facts:
        allowed_numbers.update(find_numbers(fact))

    problems = []
    for number in find_numbers(join_explanation(explanation)):
        if number not in allowed_numbers:
            problems.append(f"The number {number:g} is not in the model result")

    # The summary must show the PD
    if assessment["pd_text"] not in explanation["summary"]:
        problems.append("The summary does not show the correct PD")
    return problems


def check_blocked_words(explanation):
    """Protected facts, such as age, must not be in the text."""
    full_text = join_explanation(explanation).lower()
    problems = []
    for word in BLOCKED_WORDS:
        # \b means the start or end of a word. So "mortgage" does not count as "age".
        if re.search(rf"\b{word}\b", full_text):
            problems.append(f"The blocked word '{word}' is in the text")
    return problems


def check_decision(explanation, assessment):
    """The summary must name the decision of the rule and no other decision."""
    words_for_decision = {
        "Approve": ["approve", "approved"],
        "Review": ["review", "reviewed"],
        "Decline": ["decline", "declined"],
    }
    summary = explanation["summary"].lower()
    problems = []
    for decision, words in words_for_decision.items():
        is_named = False
        for word in words:
            if re.search(rf"\b{word}\b", summary):
                is_named = True

        if decision == assessment["decision"] and not is_named:
            problems.append(f"The summary does not say the decision '{decision}'")
        if decision != assessment["decision"] and is_named:
            problems.append(f"The summary names a wrong decision: '{decision}'")
    return problems


def run_all_checks(explanation, assessment):
    """Run the four checks and return all problems in one list."""
    problems = []
    problems.extend(check_factors(explanation, assessment))
    problems.extend(check_numbers(explanation, assessment))
    problems.extend(check_blocked_words(explanation))
    problems.extend(check_decision(explanation, assessment))
    return problems


def check_portfolio_answer(answer, tool_results):
    """Every number in a portfolio answer must come from the tool or from a filter value."""
    allowed_numbers = set()
    for result in tool_results:
        allowed_numbers.update(find_numbers(str(result)))

    problems = []
    for number in find_numbers(answer):
        if number not in allowed_numbers:
            problems.append(f"The number {number:g} does not come from the data")
    return problems
