# Design notes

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