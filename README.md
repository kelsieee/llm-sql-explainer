# llm-sql-explainer

A small Python project that uses the Anthropic API (Claude) to explain PL/SQL code. I built it to learn how to work with LLMs: calling the API, comparing prompts, tool calling, validated JSON output, streaming and mocked tests.

All sample code is invented, and the sample database is the public Chinook music-store database. No client or employer material is used.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then put your own ANTHROPIC_API_KEY in .env
python scripts/setup_sample_db.py   # downloads the sample database into data/
```

Never commit `.env`. Only `.env.example` is committed.

## What each file does

| File | What it does |
|---|---|
| `src/ask.py` | `ask(question, system)` sends a question and a system prompt to Claude and returns the text. Prints token counts. Other files reuse its `client` and `MODEL`. |
| `src/run_variants.py` | Runs the same PL/SQL sample through every system prompt in `prompts/` so the answers can be compared. |
| `src/tools.py` | `get_table_columns(table)` returns the columns and types of a table in the sample database. Checks the table exists before running a query. |
| `src/ask_with_tools.py` | The tool loop. Claude asks for `get_table_columns`, my code runs it and sends back the result, and Claude writes the final answer. |
| `src/schemas.py` | The Pydantic model for a valid answer: `summary`, `inputs`, `outputs`, `risks`. |
| `src/explain_json.py` | Asks Claude for JSON, validates it against `schemas.py`, and retries once with the error message if it is invalid. |
| `src/stream_demo.py` | Streams the answer to the terminal as it is written. |
| `scripts/setup_sample_db.py` | Downloads the Chinook sample database to `data/chinook.db` (not committed). |
| `samples/give_raise.sql` | An invented PL/SQL procedure used as the test input. |
| `prompts/` | The system prompts compared in the experiment. |
| `docs/prompt-experiments.md` | Results table comparing the prompts, with the winner and what I learned. |
| `docs/how-llms-work.md` | My notes on tokens, context window and temperature. |
| `tests/` | pytest tests. A fake API client is used, so no real calls are made. |

## How to run

```bash
python src/ask.py                  # (import it from other files; see run_variants.py)
python src/run_variants.py         # compare all prompts on the sample code
python src/ask_with_tools.py       # model looks up real table columns with a tool
python src/explain_json.py         # validated JSON explanation of the sample
python src/stream_demo.py          # streamed answer
python -m pytest -v                # run the tests (no API key needed)
```

## Findings

See `docs/prompt-experiments.md`. In short, a role plus a fixed output format changed the answer more than anything else, and a length limit worked but cost detail.

## Limits

- Only tested on one invented PL/SQL sample.
- Quality scores in the experiment were my own judgement, from one run per prompt.
- Pydantic checks the shape of an answer, not whether it is true.