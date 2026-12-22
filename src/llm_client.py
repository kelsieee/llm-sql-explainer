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

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("llm_client")

MODEL = "claude-haiku-5-5"
PRICE_PER_MILLION = {"input": 0.10, "output": 0.50}  # USD, Haiku 5.5, prompts up to 100K tokens

RETRYABLE = (
    anthropic.RateLimitError,
    anthropic.APIConnectionError,   # includes timeouts
    anthropic.InternalServerError,  # 5xx errors, including "overloaded"
)

_client = anthropic.Anthropic(max_retries=0, timeout=60.0)

@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float
    request_id: str | None

def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens * PRICE_PER_MILLION["input"]
        + output_tokens * PRICE_PER_MILLION["output"]
    ) / 1_000_000

@retry(
    retry=retry_if_exception_type(RETRYABLE),
    wait=wait_random_exponential(multiplier=1, max=20),
    stop=stop_after_attempt(4),
    before_sleep=before_sleep_log(log, logging.WARNING),
    reraise=True,
)
def _create(client, **kwargs):
    return client.messages.create(**kwargs)

def call_llm(question: str, system: str = "", max_tokens: int = 4000, client=_client) -> LLMResult:
    start = time.perf_counter()
    response = _create(
        client,
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": question}],
    )
    latency = time.perf_counter() - start

    text = "".join(b.text for b in response.content if b.type == "text")
    usage = response.usage
    cost = estimate_cost(usage.input_tokens, usage.output_tokens)
    request_id = getattr(response, "_request_id", None)

    log.info(
        "request_id=%s latency=%.2fs in=%d out=%d cost=$%.5f stop=%s",
        request_id, latency, usage.input_tokens, usage.output_tokens, cost, response.stop_reason,
    )
    if response.stop_reason == "max_tokens":
        log.warning("answer was cut off, raise max_tokens")

    return LLMResult(text, usage.input_tokens, usage.output_tokens, latency, cost, request_id)