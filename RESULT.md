VERDICT: PASS

head=807b05ccdd6c8de95a129b9770be3e6f2cc77482
code=3eb5ad2960dc56051445783769d710d22c740eaf
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
joined=4a44a6f34277cbe03b5208247b718418bf136c6e
Decision: whether houses without a combi store stay identical under batch D2.

Commands (planned, each run once; the script exits non-zero on the first failing step, so RC=0 means every step ran to its end):

1. `bash d2_late/run.sh abl python3 XOS 1 joinb@4a44a6f34277cbe03b5208247b718418bf136c6e condl@3eb5ad2960dc56051445783769d710d22c740eaf new@3eb5ad2960dc56051445783769d710d22c740eaf`
   rc=0. Arms run: base, joinb, condl, new. Outputs: abl-joinb@4a44a6f34277cbe03b5208247b718418bf136c6e.txt, rows-base.jsonl, rows-joinb.jsonl, rows-condl.jsonl, rows-new.jsonl, run-abl.log.
   Per-step seconds were not recorded (the brief does not read times).

Result lines (from the bits step, rows-new against rows-joinb): 163 solves, 15 with a plan that differs. The S rows (831 to 861) show bill, missed and over figures for the two arms. This run's output does not map rows to "house has a combi store", so the decision reading is left to the owner.

FAIL lines: none. Scripts with rc other than 0: none.

Logs carry no host paths (scanned before publish; count left 0).
