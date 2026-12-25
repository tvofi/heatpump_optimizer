# ciproxy-job-d12-combi-0b8e18b7-p1: combi no-worse, part 1 of 0..4

head=0b8e18b7f78343829731034c3a0913feca3e3bd9
harness=91d79c7303568b6f4ad44f7bff0228a95a8e42c2
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c (default MAIN of run.sh)
command: ROWS=combi.json bash d12_no_worse/run.sh 0b8e18b7f78343829731034c3a0913feca3e3bd9 1/5 python3
rc=0
seconds=7500
cpu: Intel(R) Xeon(R) Processor @ 2.30GHz, 4 cores

Planned commands (each with rc):
- git fetch --unshallow --tags origin; fetch of main and the four handoff-wip refs: done
- git cat-file -t 0b8e18b7f78343829731034c3a0913feca3e3bd9: commit
- detached checkout of harness 91d79c7303568b6f4ad44f7bff0228a95a8e42c2: rc 0
- d12_no_worse/run.sh 0b8e18b7f78343829731034c3a0913feca3e3bd9 1/5 python3 (ROWS=combi.json): rc 0

Summary counters from out-1/compare.txt and the run log:
- WORSE: 4
- WORSE ON THE HEAD'S YARDSTICK ALONE: 0
- LEANS WORSE, WITHIN THE NOISE: 5
- DEARER, BUT MAIN'S PLAN LEAVES HOT WATER SHORT: 35
- HOT WATER SHORTER, ROOM COLDER OR STORE HOTTER THAN ITS LIMIT: 0
- ONLY THE HEAD FAILS: 0
- ONLY MAIN FAILS: 0
- BOTH FAIL: 0
- INCOMPLETE: 0
- NOT PLAYED: 0
- not worse: {'equal': 68, 'better': 4} of 116 rows

Notes:
- The four WORSE rows are the ones the compare script flags on the plan and day-after yardstick. They are reported as the script measured them; this seat did not triage them.
- No FAIL, Traceback, Error or MISMATCH line appears in the run log.
- Output: d12_no_worse/out-1/ holds compare.txt (205 lines), figures.jsonl (116), listed.jsonl (88), listed.json.

VERDICT: PASS
