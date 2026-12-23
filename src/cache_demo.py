from llm_client import call_llm

# Invented style guide, long enough to pass the 512-token minimum. Nothing from work.
RULES = "\n".join(
    f"Rule {i}: When reviewing SQL, check that item {i} of the style checklist is followed, "
    f"including naming, formatting and comments for case {i}."
    for i in range(1, 121)
)
SYSTEM = "You are a careful SQL reviewer. Follow this style guide:\n" + RULES

QUESTIONS = [
    "In one sentence, what is an index?",
    "In one sentence, what is a foreign key?",
    "In one sentence, what is a transaction?",
]

def run(label, cache):
    print(label)
    results = []
    for q in QUESTIONS:
        r = call_llm(q, system=SYSTEM, max_tokens=1500, cache_system=cache)
        total_in = r.input_tokens + r.cache_write_tokens + r.cache_read_tokens
        print(f"  in={r.input_tokens:5d} write={r.cache_write_tokens:5d} "
              f"read={r.cache_read_tokens:5d} total_in={total_in:5d} "
              f"cost=${r.cost_usd:.6f} latency={r.latency_s:.2f}s")
        results.append(r)
    print(f"  TOTAL cost ${sum(r.cost_usd for r in results):.6f}\n")

if __name__ == "__main__":
    run("WITHOUT caching", cache=False)
    run("WITH caching", cache=True)