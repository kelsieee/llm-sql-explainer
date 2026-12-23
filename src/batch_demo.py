import time

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from async_demo import QUESTIONS          # the same 10 questions as before
from llm_client import MODEL, estimate_cost

client = anthropic.Anthropic()

def run_batch():
    t0 = time.perf_counter()

    # 1. hand over all 10 requests in one parcel
    batch = client.messages.batches.create(
        requests=[
            Request(
                custom_id=f"q{i}",                      # our label for matching answers later
                params=MessageCreateParamsNonStreaming(
                    model=MODEL,
                    max_tokens=1500,
                    messages=[{"role": "user", "content": q}],
                ),
            )
            for i, q in enumerate(QUESTIONS)
        ]
    )
    print("created", batch.id)

    # 2. ask "done yet?" every 10 seconds
    while True:
        batch = client.messages.batches.retrieve(batch.id)
        if batch.processing_status == "ended":
            break
        print("still processing...")
        time.sleep(10)
    seconds = time.perf_counter() - t0

    # 3. collect the answers and add up the tokens
    ok = in_tok = out_tok = 0
    for item in client.messages.batches.results(batch.id):
        if item.result.type == "succeeded":
            ok += 1
            usage = item.result.message.usage
            in_tok += usage.input_tokens
            out_tok += usage.output_tokens
        else:
            print("not ok:", item.custom_id, item.result.type)

    normal = estimate_cost(in_tok, out_tok)
    print(f"batch: {ok}/{len(QUESTIONS)} ok, {seconds:.1f}s total, "
          f"${normal * 0.5:.5f} (half of the normal ${normal:.5f})")

if __name__ == "__main__":
    run_batch()