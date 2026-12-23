import logging
import time
from dataclasses import dataclass

import anthropic
from dotenv import load_dotenv
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)
#this file is a wrapper around the anthropic client, with retries, logging, and cost estimation. It defines call_llm() and acall_llm() functions that return an LLMResult object with the text, token counts, latency, cost, and request ID.
#takes text from ask.py, explain_json.py, and ask_with_tools.py and refactors them to use this common client wrapper. It also adds async support.

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("llm_client")

MODEL = "claude-haiku-5-5"
PRICE_PER_MILLION = {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01}

def estimate_cost(input_tokens, output_tokens, cache_write_tokens=0, cache_read_tokens=0):
    p = PRICE_PER_MILLION
    return (
        input_tokens * p["input"]
        + output_tokens * p["output"]
        + cache_write_tokens * p["cache_write"]
        + cache_read_tokens * p["cache_read"]
    ) / 1_000_000

RETRYABLE = (
    anthropic.RateLimitError,
    anthropic.APIConnectionError,   # includes timeouts
    anthropic.InternalServerError,  # 5xx errors, including "overloaded"
)

_client = anthropic.Anthropic(max_retries=0, timeout=60.0)
_async_client = anthropic.AsyncAnthropic(max_retries=0, timeout=60.0) #async twin
#   max_retries=0 → the library does NOT retry; tenacity does, so it's logged
#   timeout=60    → give up on a call after 60 seconds


@dataclass #container for everything a call returns : text , input_tokens, output_tokens, latency_s, cost_usd, request_id. dataclass is a decorator that automatically generates init, repr, eq, and other methods for the class based on its fields.
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float
    request_id: str | None
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0
    

@retry(
    retry=retry_if_exception_type(RETRYABLE),
    wait=wait_random_exponential(multiplier=1, max=20),
    stop=stop_after_attempt(4),
    before_sleep=before_sleep_log(log, logging.WARNING),
    reraise=True,
)
def _create(client, **kwargs):
    return client.messages.create(**kwargs) #sends a request to the model with the given parameters (model, max_tokens, system, messages, etc.) and returns the response. 
#turns the response object from the anthropic client.

@retry(
    retry=retry_if_exception_type(RETRYABLE),
    wait=wait_random_exponential(multiplier=1, max=20),
    stop=stop_after_attempt(4),
    before_sleep=before_sleep_log(log, logging.WARNING),
    reraise=True,
)
async def _acreate(client, **kwargs):
    return await client.messages.create(**kwargs)

# ── 7. Turn Claude's reply into an LLMResult (python object. not json. ) ─────────────
def _build_result(response, latency):
    text = "".join(b.text for b in response.content if b.type == "text")
    usage = response.usage
    write = getattr(usage, "cache_creation_input_tokens", 0) or 0
    read = getattr(usage, "cache_read_input_tokens", 0) or 0
    cost = estimate_cost(usage.input_tokens, usage.output_tokens, write, read)
    request_id = getattr(response, "_request_id", None)
    log.info(
        "request_id=%s latency=%.2fs in=%d out=%d cache_write=%d cache_read=%d cost=$%.5f stop=%s",
        request_id, latency, usage.input_tokens, usage.output_tokens,
        write, read, cost, response.stop_reason,
    )
    if response.stop_reason == "max_tokens":
        log.warning("answer was cut off, raise max_tokens")
    return LLMResult(
        text=text,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        latency_s=latency,
        cost_usd=cost,
        request_id=request_id,
        cache_write_tokens=write,
        cache_read_tokens=read,
    )

def _system_blocks(system, cache_system):
    # caching needs the system prompt as a block with a cache_control marker
    if cache_system and system:
        return [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
    return system
#call_llm starts a timer, calls _create() to send the request to the model, and then calls _build_result() to turn the response into an LLMResult object. It returns that object. acall_llm does the same thing asynchronously.
def call_llm(question: str = "", system: str = "", max_tokens: int = 4000, client=_client,
             cache_system: bool = False, messages=None) -> LLMResult:
    start = time.perf_counter()
    response = _create(
        client,
        model=MODEL,
        max_tokens=max_tokens,
        system=_system_blocks(system, cache_system),
        messages=messages or [{"role": "user", "content": question}],
    )
    return _build_result(response, time.perf_counter() - start)

async def acall_llm(question: str = "", system: str = "", max_tokens: int = 4000, client=_async_client,
                    cache_system: bool = False, messages=None) -> LLMResult:
    start = time.perf_counter()
    response = await _acreate(
        client,
        model=MODEL,
        max_tokens=max_tokens,
        system=_system_blocks(system, cache_system),
        messages=messages or [{"role": "user", "content": question}],
    )
    return _build_result(response, time.perf_counter() - start)