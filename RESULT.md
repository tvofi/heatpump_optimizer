# ciproxy-d2-abl-cycle2: D2 ablation `cycle2` (stopped)

VERDICT: INCOMPLETE (stopped)

- command: `bash d2_late/run.sh abl python3 C 3 a8 a9` (detached; the driver's completion marker was written, exit code not recorded in the log)
- head: c158aae3f4da39f8004b8ca97910cedf7f108eb4 (detached)
- python: 3.14.7; numpy: 2.5.5
- output on this ref: d2_late/out/cyc-base.jsonl (base arm, cycle rows); d2_late/out/abl-a8.txt is empty; d2_late/out/run.log is empty
- the ablation arms a8 and a9 produced no output before the STOP order; the run's exit code was not captured, so no PASS or FAIL is claimed
- the run was ended by the orchestrator's STOP after its completion marker appeared
