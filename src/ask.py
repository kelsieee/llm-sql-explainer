import os
import anthropic
from dotenv import load_dotenv
# w5 - basic send a question, get text back function
"""
ask.py has an ask(question, system) function. It sends the question and system prompt to Claude through the Anthropic client
 (key loaded from .env), prints the token counts, and returns just the text of the answer. Other files reuse its client and MODEL.
"""
load_dotenv()  # reads ANTHROPIC_API_KEY from .env in this folder

client = anthropic.Anthropic()  # finds the key in the environment automatically
MODEL = "claude-haiku-5-5"


def ask(question: str, system: str = "") -> str:
    message = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": question}],
    )
    print("tokens in/out:", message.usage.input_tokens, message.usage.output_tokens)
    if message.stop_reason == "max_tokens":
        print("WARNING: answer was cut off, raise max_tokens")
    return "".join(b.text for b in message.content if b.type == "text")


if __name__ == "__main__":
    answer = ask(
        "Explain this SQL in plain English: SELECT dept, COUNT(*) FROM employees GROUP BY dept",
        system="You explain SQL to beginners in two short sentences.",
    )
    print(answer)