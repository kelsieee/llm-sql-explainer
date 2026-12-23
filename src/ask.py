import os
import anthropic
from dotenv import load_dotenv
from llm_client import call_llm, MODEL

# w5 - basic send a question, get text back function
"""
ask.py has an ask(question, system) function. It sends the question and system prompt to Claude through the Anthropic client
 (key loaded from .env), prints the token counts, and returns just the text of the answer. Other files reuse its client and MODEL.
"""
load_dotenv()  # reads ANTHROPIC_API_KEY from .env in this folder

client = anthropic.Anthropic()  # finds the key in the environment automatically


def ask(question: str, system: str = "") -> str:
    result = call_llm(question, system=system)
    return result.text


if __name__ == "__main__":
    answer = ask(
        "Explain this SQL in plain English: SELECT dept, COUNT(*) FROM employees GROUP BY dept",
        system="You explain SQL to beginners in two short sentences.",
    )
    print(answer)