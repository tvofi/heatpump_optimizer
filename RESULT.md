VERDICT: INCOMPLETE (run B at origin/main has not finished; run A finished with rc=1)

Batch F replay comparison, ciproxy-batchf2-2dffeb3f-replay. Decision: whether batch F's cycle replay is no worse than main's.

head:   2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
main:   fa4cebecc866c65898c444af7b823637e8886d04
environment: python 3.13 venv; pip install --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt (pip rc=0); PYTHONPATH=tests/hastub; HPO_JOB_GRADES=nothing; python3 tests/replay.py
processor: Intel(R) Xeon(R) Processor @ 2.10GHz, nproc=4

Commands:
  pip install (CI pins)                 pip rc=0
  python3 tests/replay.py @ 2dffeb3f   rc=1  (2 of 233 replay checks FAILED)
  python3 tests/replay.py @ origin/main NOT RUN YET

FAIL lines (with the 3 lines after each):
    | FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1201 over its budget 1065 | loop_cpu_ratio 0.3804 over its budget 0.2503]
    |
    | -- graded synthetic-dhw-only.json
    | graded on the job's rulers: ref_ms 30.89 (class ref31), loop_ref_ms 101.6
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.757 over its budget 2.708 | loop_cpu_ratio 0.2864 over its budget 0.1838]
    | ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    | ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    | ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory

Printed cost lines, run A (replay.py prints no table; these are its cost lines as printed):
    | install-away.json: 16 cycles over 85 entities in 2089.4 s; cost {'cpu_ratio': 1201.1135, 'peak_kib': 3298.4, 'loop_cpu_ratio': 0.3856, 'timed': 7, 'traced': 8, 'ref_ms': 30.322179000000006, 'loop_ref_ms': 100.17598100000002}
    | synthetic-dhw-only.json: 48 cycles over 84 entities in 14.3 s; cost {'cpu_ratio': 2.7452, 'peak_kib': 1987.5, 'loop_cpu_ratio': 0.2848, 'timed': 23, 'traced': 24, 'ref_ms': 32.05354299999996, 'loop_ref_ms': 105.27165999999966}
    | synthetic-dhw-only.json confirmation re-measure: 48 cycles over 84 entities in 13.7 s; cost {'cpu_ratio': 2.7569, 'peak_kib': 1987.9, 'loop_cpu_ratio': 0.2878, 'timed': 23, 'traced': 24, 'ref_ms': 30.893666000000763, 'loop_ref_ms': 101.07813400000154}
replay lane wall time 2186.0 s

Last 40 lines of logs/A.log:
    |   48 cycles over 84 entities in 13.7 s; cost {'cpu_ratio': 2.7569, 'peak_kib': 1987.9, 'loop_cpu_ratio': 0.2878, 'timed': 23, 'traced': 24, 'ref_ms': 30.893666000000763, 'loop_ref_ms': 101.07813400000154}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 30.89 (class None), loop_ref_ms 101.6
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1201 over its budget 1065 | loop_cpu_ratio 0.3804 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 30.89 (class ref31), loop_ref_ms 101.6
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.757 over its budget 2.708 | loop_cpu_ratio 0.2864 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 2186.0 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
    | rc=1
