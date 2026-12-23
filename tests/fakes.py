from types import SimpleNamespace as NS

class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(list(kwargs["messages"]))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply
"""
I wrote a FakeClient that returns scripted replies, so I can test my tool loop and my JSON retry logic without calling the real API. 
It's deterministic, free and fast, and it lets me force failure cases that the real model rarely produces.
""" 

def text_reply(text):
    return NS(
        stop_reason="end_turn",
        content=[NS(type="text", text=text)],
        usage=NS(input_tokens=10, output_tokens=5),
    )
def tool_reply(tool_id, name, tool_input):
    return NS(
        stop_reason="tool_use",
        content=[NS(type="tool_use", id=tool_id, name=name, input=tool_input)],
    )