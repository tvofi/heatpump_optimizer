# ciproxy-job-special-days-120-p10 result

Decision: whether D2, P14, P10 or v11.1.1 makes any special day worse than the released version.
This box ran the P10 head only (one box, one head of the four).

- Command: `ROWS=extra.json bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "p10 3e6c2b6c9ff36f67912289961e6e7bf463390bc2"`
- Main (reference): ab7f45c2ad693af71ac60614e56cfc76a5e91581
- Head: 3e6c2b6c9ff36f67912289961e6e7bf463390bc2 (p10)
- Job ref: 8733f482fea6618b0b366a1ac2b10c40a6af326a
- Processor: 4 cores, x86_64, Intel(R) Xeon(R) Processor @ 2.10GHz
- Time taken: 6675 s wall (about 1 h 51 min); main solved in 2223 s (480 lines) and 4018 s (486 lines)
- rc of the command: 0 (`=== p10 rc 0`)
- Head exit: `EXIT 2`, which is an answer and not a fault
- Rows: `SUM 120 of 120 rows given`
- Failure buckets (failed.json): INCOMPLETE, REFUSED, NOT PLAYED, ONLY THE HEAD FAILS, ONLY MAIN FAILS, BOTH FAIL all empty; no FAIL lines in the console
- Console verdict-line counts: LEANS 48, WORSE 80, BETTER 0; `HARD POINT WORSE: 2`

Judgement is not made here. The raw output is in d12_no_worse/out-p10 (console.txt, compare.txt, compare-four.txt, days-head.jsonl, days-main.jsonl, figures.jsonl, listed.jsonl, words.json, the four .gz plan files, and the JSON summaries).
Synthetic houses only.

VERDICT: PASS
