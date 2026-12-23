# Design notes

## Async vs sync (Haiku 5.5)

Setup: 10 one-sentence database questions through `llm_client` (`src/async_demo.py`).
Concurrent version: `asyncio.gather`, at most 5 calls at once (`Semaphore(5)`), a 60 s timeout on each call.

| Version | Calls ok | Total time | Cost |
|---|---|---|---|
| Sequential | 10/10 | 9.1 s | $0.00029 |
| Concurrent (5 at a time) | 10/10 | 2.1 s | $0.00030 |

- About 4x faster for the same cost. The small cost difference is just the model writing slightly different answers.
- It helps because each call spends nearly all its time waiting on the network. Async lets the other calls use that time.
- It is not a free lunch for rate limits: sending 5 at once uses the allowance faster, which is why the semaphore caps it.
- One failed call does not lose the rest (`return_exceptions=True`).
- Run it with: `python src/async_demo.py`
## Prompt caching (Haiku 5.5)

Setup: one invented 5,664-token style guide as the system prompt, 3 short questions (`src/cache_demo.py`).

| Call | Without caching | With caching |
|---|---|---|
| 1 | $0.000600 | $0.000735 (cache write, 1.25x) |
| 2 | $0.000593 | $0.000084 (cache read) |
| 3 | $0.000595 | $0.000087 (cache read) |
| Total | $0.001788 | $0.000905 (49% cheaper) |

- Call 1 costs about 22% more because writing the cache costs 1.25x the normal input price. It pays for itself from call 2: each cached call was about 86% cheaper.
- Latency did not change in a way I can measure here (0.84 to 1.07 s either way), so I do not claim a speed-up.
- Caching helps only when the same long prefix repeats within about 5 minutes. A prompt under 512 tokens is not cached at all.
- It discounts only the repeated input. Output tokens cost the same.

## Batch API vs async vs sequential (Haiku 5.5)

Same 10 one-sentence questions each time (`src/async_demo.py`, `src/batch_demo.py`).

| Method | Total time | Cost |
|---|---|---|
| Sequential | 9.1 s | $0.00029 |
| Async (5 at a time) | 2.1 s | $0.00030 |
| Batch API | 74.6 s | $0.00014 |

- The batch was about half the price but about 35x slower than async (74.6 s vs 2.1 s).
- Batch cost is calculated from token counts at the documented 50% discount. It was not read from an invoice.
- Rule of thumb: if a person is waiting, use async. If nobody is waiting (nightly jobs, bulk evaluations), use batch.
- Batch results can come back in any order, so every request carries a `custom_id`.
- At 10 tiny questions the saving is a fraction of a cent. It only matters for large jobs.

## Input limits and rate limiting

- Input is refused before any API call if it is empty or longer than 20,000 characters (about 5,000 tokens). This keeps cost bounded and avoids oversized prompts. The API will return 413.
- A per-caller rate limiter allows a fixed number of calls per time window (a sliding window). The API will return 429.
- This is separate from Anthropic's own 429 errors, which `llm_client` retries with backoff.
- Known limit: the rate limiter lives in the program's memory. It resets when the app restarts, and two copies of the app would not share it. A shared store such as Redis would fix that. This is fine for a mini project.
- Both checks are tested with a fake clock, so the tests do not wait.