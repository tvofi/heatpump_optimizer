VERDICT: INCOMPLETE

# ciproxy-d2-days17 (interim)

Processor: Intel(R) Xeon(R) Processor @ 2.30GHz, 4 cores, x86_64.
Run: `ROWS=seventeen.json NEXT=all bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "d2 87b3510eb6927ec748bb46a817869c41e98189b0;joinb 24cfe160e6850aa6213e76ff8e1c03743f873e92"`, run detached from a detached checkout of origin/main with the job ref's d12_no_worse directory laid over it. Job ref d8e80ea9d6e9846b25a103c80cbf81c19ac54052 verified; the three named commits present. The job ref has no README.md (the brief asks to read one); the header of run.sh and many.sh was read instead.

Started about 09:57 UTC, 26 Dec 2026. The d2 head finished (its `=== d2 rc 0` line is in console.txt): `EXIT 2`, which is an answer, not a fault. Its tally from out-d2/compare.txt: ROWS 17; HARD POINT WORSE 2; WORSE 0; WORSE ON THE HEAD'S YARDSTICK ALONE 0; LEANS WORSE, WITHIN THE NOISE 5; SUM 17 of 17 rows given. No judgement is made here.

The joinb head is still running at the time of this interim publish. Its out-joinb folder will be published when it finishes. VERDICT stays INCOMPLETE until the whole command has run to its end.

Files: d12_no_worse/out-d2 (whole), ciproxy-d2-days17/console.txt (console text, host paths replaced).
