# ciproxy-d2-days17

Processor: Intel(R) Xeon(R) Processor @ 2.30GHz, 4 cores, x86_64.
Run: `ROWS=seventeen.json NEXT=all bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "d2 87b3510eb6927ec748bb46a817869c41e98189b0;joinb 24cfe160e6850aa6213e76ff8e1c03743f873e92"`, detached, from a detached checkout of origin/main with the job ref's d12_no_worse directory laid over it. Job ref d8e80ea9d6e9846b25a103c80cbf81c19ac54052 verified; the three named commits present. The job ref has no README.md, which the brief asks to read; the headers of run.sh and many.sh were read instead.

Time: started 09:57 UTC, ended 11:36 UTC, 26 Dec 2026 (about 1 h 40 min). The d2 head: `EXIT 2` (solve 380 s for main, head solve in its own stage). The joinb head: `EXIT 2` (main solved in 119 s, head solved in 1661 s).

Tallies, copied from each folder's compare.txt, no judgement made here:
- d2 (out-d2/compare.txt): ROWS 17; HARD POINT WORSE 2; WORSE 0; WORSE ON THE HEAD'S YARDSTICK ALONE 0; LEANS WORSE, WITHIN THE NOISE 5; SUM 17 of 17 rows given; EXIT 2.
- joinb (out-joinb/compare.txt): SUM 17 of 17 rows given; EXIT 2. Its WORSE lines are listed in that file.

Exit 2 of a head is an answer, not a fault. The shell command ran to its end.

Files: d12_no_worse/out-d2 and d12_no_worse/out-joinb (whole), ciproxy-d2-days17/console.txt (console text, host paths replaced).

VERDICT: PASS
