from types import SimpleNamespace as NS

class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(list(kwargs["messages"]))
        return self.replies.pop(0)

def text_reply(text):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=text)])

def tool_reply(tool_id, name, tool_input):
    return NS(
        stop_reason="tool_use",
        content=[NS(type="tool_use", id=tool_id, name=name, input=tool_input)],
    )