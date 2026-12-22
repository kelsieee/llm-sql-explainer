from types import SimpleNamespace as NS

import anthropic
import httpx
import pytest

import llm_client
from fakes import FakeClient

def ok_reply(text="hi"):
    return NS(
        stop_reason="end_turn",
        content=[NS(type="text", text=text)],
        usage=NS(input_tokens=10, output_tokens=5),
    )

def conn_error():
    return anthropic.APIConnectionError(request=httpx.Request("POST", "https://example.com"))

@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(llm_client._create.retry, "sleep", lambda seconds: None)

def test_retries_then_succeeds():
    fake = FakeClient([conn_error(), conn_error(), ok_reply("hi")])

    result = llm_client.call_llm("hello", client=fake)

    assert result.text == "hi"
    assert len(fake.calls) == 3

def test_gives_up_after_four_attempts():
    fake = FakeClient([conn_error()] * 4)

    with pytest.raises(anthropic.APIConnectionError):
        llm_client.call_llm("hello", client=fake)

    assert len(fake.calls) == 4

def test_does_not_retry_auth_errors():
    response = httpx.Response(401, request=httpx.Request("POST", "https://example.com"))
    err = anthropic.AuthenticationError("bad key", response=response, body=None)
    fake = FakeClient([err, ok_reply()])

    with pytest.raises(anthropic.AuthenticationError):
        llm_client.call_llm("hello", client=fake)

    assert len(fake.calls) == 1

def test_cost_and_usage():
    fake = FakeClient([ok_reply()])

    result = llm_client.call_llm("hello", client=fake)

    assert result.input_tokens == 10
    assert result.cost_usd == pytest.approx((10 * 0.10 + 5 * 0.50) / 1_000_000)