import asyncio
import time

from llm_client import acall_llm, call_llm

TOPICS = [
    "a primary key", "a foreign key", "an index", "a view", "a trigger",
    "a cursor", "a sequence", "a synonym", "a materialized view", "a transaction",
]
QUESTIONS = [f"In one sentence, what is {t} in a database?" for t in TOPICS]

def run_sequential():
    return [call_llm(q, max_tokens=1500) for q in QUESTIONS]

async def run_concurrent(concurrency: int = 5):
    sem = asyncio.Semaphore(concurrency)

    async def one(q):
        async with sem:
            return await asyncio.wait_for(acall_llm(q, max_tokens=1500), timeout=60)

    return await asyncio.gather(*(one(q) for q in QUESTIONS), return_exceptions=True)

def summarize(label, results, seconds):
    ok = [r for r in results if not isinstance(r, Exception)]
    cost = sum(r.cost_usd for r in ok)
    print(f"{label}: {len(ok)}/{len(results)} ok, {seconds:.1f}s total, ${cost:.5f}")

if __name__ == "__main__":
    t0 = time.perf_counter()
    seq = run_sequential()
    summarize("sequential", seq, time.perf_counter() - t0)

    t0 = time.perf_counter()
    conc = asyncio.run(run_concurrent())
    summarize("concurrent", conc, time.perf_counter() - t0)