# Prompt experiments: PL/SQL explainer

**Task:** explain `samples/give_raise.sql` (invented code) for a reader.
**Model:** claude-haiku-5-5. Same code each time; only the system prompt changes.
**Raw outputs:** `results/run2.txt`

| Version | What changed | Tokens in/out | Quality (1-5) | Notes |
|---|---|---|---|---|
| 01_bare | "Explain this code." No role, no format | 270 / 1864 | 4 | Walks through line by line. Thorough but long, and the risks are buried at the end. |
| 02_beginner | Beginner audience, under 120 words | 293 / 251 | 3 | Followed the word limit and is easy to read. Mentions no risks because I didn't ask. |
| 03_structured | Senior Oracle developer role, 4 headings (Purpose, Inputs, Outputs, Risks) | 305 / 1971 | 5 | Best coverage. Finds the NULL percent wiping every salary, the lost update, the COMMIT inside the procedure and the row-by-row slowness. Easy to scan. |
| 04_short | Same as 03 plus a 150-word limit | 326 / 1370 | 4 | Kept the four headings and the main risks, in about a third of the length. Dropped the fix snippets and the NULL-wipe detail. |
| 05_bugs_only | Role plus "list only bugs and performance risks" | 295 / 1499 | 4 | Longest risk list, but some items are a stretch (ORA-01555, missing index). Needs a human to filter. |

## Result

**Winner: 03_structured.** Fixed headings plus an expert role gave the most complete and most scannable answer. It was the only version that explained that a NULL `p_percent` wipes every salary (05 only noted it isn't validated. If the reader is short on time, 04_short is the runner-up: it keeps the structure and the main risks at a fraction of the length.

**What I learned**
- A role plus an output format changed the answer more than anything else.
- A length limit works (02 and 04), but it costs detail.
- Asking only for bugs (05) produces more findings, but some are speculative.
- "Tokens out" includes hidden thinking tokens, so it doesn't match the visible length. The same prompt also varies between runs (01 was 1474 on run 1 and 1864 on run 2).

**Next**
- Score the answers against a checklist of known bugs in `give_raise.sql`, instead of my own 1-5 score.
- Try few-shot: give one example explanation and see if the style sticks.
- Re-run each prompt 3 times to see how much it varies.