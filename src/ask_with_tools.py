import json
import anthropic
from dotenv import load_dotenv
from tools import get_table_columns

load_dotenv()

# w6:  (the loop) contains the code where the assistant can call tools and get results back, then continue the conversation with those results.
"""
nodel decides, your code run. 
"""
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
#tool is the menu of functions the assistant can call, with descriptions and input schemas. The assistant can call them by name, and the loop will run them and return the results.
TOOLS = [{
    "name": "get_table_columns",
    "description": "Return the column names and types of a table in the Chinook SQLite database.",
    "input_schema": {
        "type": "object",
        "properties": {"table": {"type": "string", "description": "Table name, e.g. Album"}},
        "required": ["table"],
    },
}]
#RUN links the tool name to the actual python function that implements it. The loop will call RUN[tool_name](**input) to get the result.
RUN = {"get_table_columns": get_table_columns}

def ask_with_tools(question: str, system: str = "", client=client) -> str:
    messages = [{"role": "user", "content": question}] #starts the conversation with the user question
    for _ in range(5):  # safety limit so it can never loop forever
        #code sends the conversation so far to the model, along with the tools it can call. The model can respond with text or a tool call.
        response = client.messages.create(
            model=MODEL, max_tokens=4000, system=system, tools=TOOLS, messages=messages
        ) 
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        #The model asked for a tool instead. Save its request in the conversation, so it can see it on the next round.
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                print("tool call:", block.name, block.input)
                result = RUN[block.name](**block.input) #get_table_columns(table="Album").since block.name is "get_table_columns" and block.input is {"table": "Album"}
                #result is now {"table": "Album", "columns": [...]}.
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": results})
    return "stopped: too many tool calls"

if __name__ == "__main__":
    print(ask_with_tools("What columns does the Album table have, and what does each probably store?"))