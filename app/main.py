import os

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from explain_json import explain_json
from limits import InputTooLarge, RateLimitExceeded, RateLimiter, check_input_size
from schemas import Explanation

app = FastAPI(title="llm-sql-explainer")
limiter = RateLimiter(max_calls=int(os.getenv("RATE_LIMIT_PER_MIN", "10")), window=60)


class ExplainRequest(BaseModel):
    code: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/explain", response_model=Explanation)
def explain(body: ExplainRequest, request: Request):
    caller = request.client.host if request.client else "unknown"

    try:
        limiter.check(caller)
    except RateLimitExceeded as e:
        raise HTTPException(status_code=429, detail=str(e))

    try:
        code = check_input_size(body.code)
    except InputTooLarge as e:
        raise HTTPException(status_code=413, detail=str(e))
    except ValueError as e:                          # empty input
        raise HTTPException(status_code=422, detail=str(e))

    try:
        return explain_json(code)
    except ValueError:                               # model never returned valid JSON
        raise HTTPException(status_code=502, detail="model did not return valid JSON")