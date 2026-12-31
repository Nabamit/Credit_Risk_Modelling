"""Answer a question in plain English about the portfolio.

The language model chooses the filters. Pandas calculates the numbers.
"""
import json

import anthropic

from helpers.checks import check_portfolio_answer
from helpers.explainer import LLM_MODEL, read_prompt
from helpers.portfolio import get_filter_choices, query_portfolio

PORTFOLIO_PROMPT = "portfolio_question_v1.txt"
MOST_ROUNDS = 6


def make_tool(loans):
    """Describe the tool: its name and the filters that the language model can use."""
    properties = {}
    for filter_name, values in get_filter_choices(loans).items():
        properties[filter_name] = {"type": "string", "enum": values}

    return {
        "name": "query_portfolio",
        "description": "Count the loans and defaults that match the filters. Leave out a filter to include all its values.",
        "input_schema": {
            "type": "object",
            "properties": properties,
            "additionalProperties": False,
        },
    }


def ask_portfolio(question, loans, client=None):
    """Return the answer and the list of tool results."""
    if client is None:
        client = anthropic.Anthropic(timeout=60)

    messages = [{"role": "user", "content": question}]
    used_results = []

    for round_number in range(MOST_ROUNDS):
        response = client.messages.create(
            model=LLM_MODEL,
            max_tokens=16000,
            system=read_prompt(PORTFOLIO_PROMPT),
            tools=[make_tool(loans)],
            messages=messages,
            output_config={"effort": "low"},
        )

        # Case 1: the answer is ready
        if response.stop_reason == "end_turn":
            answer = ""
            for block in response.content:
                if block.type == "text":
                    answer = answer + block.text
            problems = check_portfolio_answer(answer, used_results)
            if problems:
                return "The answer did not pass the number check. Please use the filters below.", used_results
            return answer, used_results

        if response.stop_reason != "tool_use":
            return "The language model could not answer. Please use the filters below.", used_results

        # Case 2: the language model asks for numbers. Pandas calculates them.
        tool_answers = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            try:
                result = query_portfolio(loans, block.input)
                used_results.append({"filters": block.input, "result": result})
                tool_answers.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)})
            except ValueError as error:
                tool_answers.append({"type": "tool_result", "tool_use_id": block.id, "content": str(error), "is_error": True})

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_answers})

    return "The question needs too many steps. Please use the filters below.", used_results
