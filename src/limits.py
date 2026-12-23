import time
from collections import deque

MAX_INPUT_CHARS = 20_000          # roughly 5,000 tokens


class InputTooLarge(ValueError):
    pass


class RateLimitExceeded(Exception):
    pass


def check_input_size(text: str, max_chars: int = MAX_INPUT_CHARS) -> str:
    if not text or not text.strip():
        raise ValueError("input is empty")
    if len(text) > max_chars:
        raise InputTooLarge(f"input is {len(text)} characters, limit is {max_chars}")
    return text


class RateLimiter:
    """Allow at most max_calls per `window` seconds for each key (a user, an IP...)."""

    def __init__(self, max_calls: int, window: float, clock=time.monotonic):
        self.max_calls = max_calls
        self.window = window
        self.clock = clock
        self.calls = {}                       # key -> list of recent call times

    def check(self, key: str = "global") -> None:
        now = self.clock()
        recent = self.calls.setdefault(key, deque())
        while recent and now - recent[0] >= self.window:   # forget calls older than the window
            recent.popleft()
        if len(recent) >= self.max_calls:
            raise RateLimitExceeded(f"max {self.max_calls} calls per {self.window:.0f}s")
        recent.append(now)