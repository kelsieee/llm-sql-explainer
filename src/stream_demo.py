from pathlib import Path
from ask import client, MODEL

"""
w6: stream: shows the answer word by word
client.messages.stream(...) replaces client.messages.create(...). The with block opens the connection and closes it for you.
"""

def stream_answer(question: str, system: str = "") -> str:
    with client.messages.stream(
        model=MODEL,
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": question}],
    ) as stream:
        for text in stream.text_stream: 
            """stream.text_stream gives you small pieces of text as they arrive. 
            The hidden thinking tokens are skipped, so you only see the visible answer."""
            print(text, end="", flush=True)
            """
            If you want to see the hidden thinking tokens, use stream.content_stream instead.
            Those are the same blocks that will be in stream.get_final_message().content.
            print(..., end="", flush=True) prints each piece immediately, with no newline between pieces.
            """
        final = stream.get_final_message()
        """
        get_final_message() returns the complete message at the end, so you still get the token counts.
        """
    print()
    print("tokens in/out:", final.usage.input_tokens, final.usage.output_tokens)
    return "".join(b.text for b in final.content if b.type == "text")

if __name__ == "__main__":
    code = Path("samples/give_raise.sql").read_text()
    stream_answer("Explain this PL/SQL procedure:\n\n" + code, "Explain PL/SQL to a beginner. Keep it under 120 words.")