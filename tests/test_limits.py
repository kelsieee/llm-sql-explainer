import pytest
from limits import InputTooLarge, RateLimitExceeded, RateLimiter, check_input_size


def test_accepts_normal_input():
    assert check_input_size("SELECT 1") == "SELECT 1"


def test_rejects_too_long():
    with pytest.raises(InputTooLarge):
        check_input_size("x" * 101, max_chars=100)


def test_rejects_empty():
    with pytest.raises(ValueError):
        check_input_size("   ")


def test_rate_limiter_blocks_then_recovers():
    now = [0.0]                                   # a fake clock we can move by hand
    rl = RateLimiter(max_calls=2, window=60, clock=lambda: now[0])
    rl.check("a")
    rl.check("a")
    with pytest.raises(RateLimitExceeded):
        rl.check("a")                             # third call in the window
    rl.check("b")                                 # another user is not affected
    now[0] = 61
    rl.check("a")                                 # the window has passed