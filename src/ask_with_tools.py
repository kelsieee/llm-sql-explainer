import json
import anthropic
from dotenv import load_dotenv
from tools import get_table_columns

load_dotenv()

# w6:  (the loop) contains the code where the assistant can call tools and get results back, then continue the conversation with those results.

client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

TOOLS = [{
    "name": "get_table_columns",
    "description": "Return the column names and types of a table in the Chinook SQLite database.",
    "input_schema": {
        "type": "object",
        "properties": {"table": {"type": "string", "description": "Table name, e.g. Album"}},
        "required": ["table"],
    },
}]
RUN = {"get_table_columns": get_table_columns}

def ask_with_tools(question: str, system: str = "", client=client) -> str:
    messages = [{"role": "user", "content": question}]
    for _ in range(5):  # safety limit so it can never loop forever
        response = client.messages.create(
            model=MODEL, max_tokens=4000, system=system, tools=TOOLS, messages=messages
        )
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                print("tool call:", block.name, block.input)
                result = RUN[block.name](**block.input)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": results})
    return "stopped: too many tool calls"

if __name__ == "__main__":
    print(ask_with_tools("What columns does the Album table have, and what does each probably store?"))