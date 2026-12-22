from pathlib import Path
from pydantic import ValidationError
from ask import client, MODEL
from schemas import Explanation

#w6: asks for that shape, checks it, retries once
"""
explain_json.py asks the model for JSON and checks it against that shape with Pydantic.
If the check fails, it sends the model its own answer plus the error message and asks once more. If that fails too, it raises an error.
"""
SYSTEM = (
    "You explain PL/SQL code. Reply with ONLY a JSON object and no other text, "
    'with exactly these keys: "summary" (string), "inputs" (list of strings), '
    '"outputs" (list of strings), "risks" (list of strings).'
)

def clean(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    return text.strip()

def explain_json(code: str, client=client) -> Explanation:
    messages = [{"role": "user", "content": "Explain this PL/SQL:\n\n" + code}]
    for attempt in range(2):
        response = client.messages.create(
            model=MODEL, max_tokens=4000, system=SYSTEM, messages=messages
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        try:
            return Explanation.model_validate_json(clean(text))
        except ValidationError as e:
            print(f"attempt {attempt + 1} failed validation")
            messages.append({"role": "assistant", "content": text or "(no answer)"})
            messages.append({
                "role": "user",
                "content": f"That was not valid. Error:\n{e}\nReply again with ONLY the corrected JSON.",
            })
    raise ValueError("model did not return valid JSON after 2 attempts")

if __name__ == "__main__":
    code = Path("samples/give_raise.sql").read_text()
    print(explain_json(code).model_dump_json(indent=2))