VERDICT: PASS

# Job assistant trysteer, seat ciproxy-job-assistant-trysteer-a

Stage: final. Decision: whether the assistant may try a price or comfort weight in its own model.
Main checkout: 659aa761a9d8 (detached). cloud-job from 26f8cffcb6c793db349b66426711978bfeb4d154.
Python: Python 3.14.7. nproc: 4. numpy 2.5.5, scipy 1.18.1, voluptuous 0.16.0.
Command: refit_vs_past.py; suggest_ceiling.py; then per house n in 3 5 1 2 6: sens.py n, then trysteer.py n. judge_try.py NOT RUN (not to be used).

## Script rc (in order)

```
refit rc=0
suggest rc=0
sens 3 rc=0
sens 5 rc=0
sens 1 rc=0
sens 2 rc=0
sens 6 rc=0
try 3 rc=0
try 5 rc=0
try 1 rc=0
try 2 rc=0
try 6 rc=0
```

## Rows per house

- house-1.jsonl: 64 line(s)
- house-2.jsonl: 64 line(s)
- house-3.jsonl: 79 line(s)
- house-5.jsonl: 53 line(s)
- house-6.jsonl: 64 line(s)
- try-1.jsonl: 27 line(s)
- try-2.jsonl: 21 line(s)
- try-3.jsonl: 27 line(s)
- try-5.jsonl: 27 line(s)
- try-6.jsonl: 27 line(s)
- sens-3: NOT RUN
- sens-5: NOT RUN
- sens-1: NOT RUN
- sens-2: NOT RUN
- sens-6: NOT RUN

## Failures (rc other than 0): last 40 stderr lines
