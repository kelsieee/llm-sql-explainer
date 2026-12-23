# llm-sql-explainer

![CI](https://github.com/kelsieee/llm-sql-explainer/actions/workflows/ci.yml/badge.svg)

**Live demo:** [llm-sql-explainer-01.streamlit.app](https://llm-sql-explainer-01.streamlit.app) (the free server sleeps when idle, so the first request can take up to a minute)

Explains PL/SQL procedures in plain English as validated JSON (summary, inputs, outputs, risks), using the Anthropic API. Includes a FastAPI endpoint, a small Streamlit page, a Docker image and tests.

> Do not paste confidential or client code into it. The code is sent to an external AI service. All sample code in this repo is invented.

## How it fits together

```
Streamlit page  ->  FastAPI  POST /explain  ->  explain_json  ->  llm_client  ->  Anthropic API
                    (size + rate limits)        (Pydantic check,   (retries, logging,
                                                 one retry)         cost, timeout)
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r ui/requirements.txt
cp .env.example .env        # then put your key in .env (ANTHROPIC_API_KEY=..., no quotes)
```

Run the API and the page (two terminals):

```bash
PYTHONPATH=src uvicorn app.main:app
streamlit run ui/streamlit_app.py
```

Run the tests (no API key or network needed, the model is faked):

```bash
python -m pytest -v
```

Run in Docker:

```bash
docker build -t llm-sql-explainer .
docker run --rm -p 8000:8000 --env-file .env llm-sql-explainer
```

## API

`POST /explain` with `{"code": "<PL/SQL>"}` returns:

```json
{
  "summary": "...",
  "inputs": ["..."],
  "outputs": ["..."],
  "risks": ["..."]
}
```

| Status | Meaning |
|---|---|
| 200 | Explanation returned |
| 413 | Input longer than 20,000 characters |
| 422 | Empty or malformed input |
| 429 | Too many requests (rate limit, set with `RATE_LIMIT_PER_MIN`) |
| 502 | The model did not return valid JSON after one retry |

`GET /health` returns `{"status": "ok"}`.

## Files

| File | What it does | Uses `llm_client`? |
|---|---|---|
| `app/main.py` | FastAPI app: limits, `/explain`, `/health` | yes, via `explain_json` |
| `ui/streamlit_app.py` | Small web page that calls the API | no, it calls the API |
| `src/llm_client.py` | The wrapper: retries with backoff, request id, latency, tokens, cost, cache support, async twin | the wrapper itself |
| `src/explain_json.py` | Asks for JSON, validates it with Pydantic, retries once | yes |
| `src/schemas.py` | The `Explanation` shape | n/a |
| `src/limits.py` | Input size check and a sliding-window rate limiter | n/a |
| `src/ask.py`, `src/run_variants.py` | Basic question and the prompt comparison script | yes |
| `src/ask_with_tools.py`, `src/tools.py` | Tool use: the model asks for real table columns from a sample database | no, direct SDK |
| `src/stream_demo.py` | Streaming demo | no, direct SDK |
| `src/async_demo.py` | 10 calls one by one vs 5 at a time | yes |
| `src/cache_demo.py` | Prompt caching cost demo | yes |
| `src/batch_demo.py` | Batch API demo | no, batches are a separate API |
| `tests/` | 18 pytest tests using a fake client | n/a |

The wrapper covers single-turn and JSON calls. Streaming, the tool loop and batches call the SDK directly.

## Results

- **Prompts:** 5 prompt variants compared on one sample procedure; the structured prompt won. See `docs/prompt-experiments.md`.
- **Async:** 10 calls took 9.1 s one by one and 2.1 s at 5 at a time, for the same cost.
- **Prompt caching:** about 49% cheaper over 3 calls with a 5,664-token prompt; cached reads were about 86% cheaper.
- **Batch API:** about half the price, but 74.6 s instead of 2.1 s (cost calculated at the documented 50% discount, not read from an invoice).
- **Cost per explanation:** roughly a tenth of a cent on Claude Haiku 5.5.

Details and caveats are in `docs/design.md`.

## Known limits

- The rate limiter is in memory: it resets on restart and is not shared between copies of the app.
- Prompt comparison used one sample procedure and 5 variants, so it is a small experiment, not a benchmark.
- Explanations come from a language model and can be wrong. Pydantic checks the shape of the answer, not whether it is true.
- Sample data: the Chinook database (downloaded by `scripts/setup_sample_db.py`) and an invented PL/SQL procedure.