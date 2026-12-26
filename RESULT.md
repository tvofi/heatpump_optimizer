# RESULT: batch-g-replay-29f5879b

head=29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d
target=29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f
tree=775ed8940baec38cfdb66d21c9b1e8377bddaa04

replay-29f5879b rc=1 (1927 s, logs/000.log)
replay-abdbc164 rc=1 (1901 s, logs/001.log)

    FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1169 over its budget 1065 | loop_cpu_ratio 0.4361 over its budget 0.2503]
    
    -- graded synthetic-dhw-only.json
    graded on the job's rulers: ref_ms 28.57 (class ref28), loop_ref_ms 84.11
    FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.078 over its budget 2.708 | loop_cpu_ratio 0.3402 over its budget 0.1838]
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    the last lines:
    |   ok   synthetic-dhw-only.json: the replay ran to the end (confirmation)
    |   48 cycles over 84 entities in 13.3 s; cost {'cpu_ratio': 3.0776, 'peak_kib': 1988.2, 'loop_cpu_ratio': 0.3419, 'timed': 23, 'traced': 24, 'ref_ms': 27.699988000000175, 'loop_ref_ms': 83.68994099999993}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 28.57 (class None), loop_ref_ms 84.11
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1169 over its budget 1065 | loop_cpu_ratio 0.4361 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 28.57 (class ref28), loop_ref_ms 84.11
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.078 over its budget 2.708 | loop_cpu_ratio 0.3402 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 1927.1 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
    FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1188 over its budget 1065 | loop_cpu_ratio 0.441 over its budget 0.2503]
    
    -- graded synthetic-dhw-only.json
    graded on the job's rulers: ref_ms 27.72 (class ref28), loop_ref_ms 83.98
    FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.922 over its budget 2.708 | loop_cpu_ratio 0.3294 over its budget 0.1838]
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    the last lines:
    |   ok   synthetic-dhw-only.json: the replay ran to the end (confirmation)
    |   48 cycles over 84 entities in 13.2 s; cost {'cpu_ratio': 2.9222, 'peak_kib': 1987.4, 'loop_cpu_ratio': 0.3294, 'timed': 23, 'traced': 24, 'ref_ms': 28.479471000000256, 'loop_ref_ms': 83.97769799999999}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 27.72 (class None), loop_ref_ms 83.98
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1188 over its budget 1065 | loop_cpu_ratio 0.441 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 27.72 (class ref28), loop_ref_ms 83.98
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.922 over its budget 2.708 | loop_cpu_ratio 0.3294 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 1898.9 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: replay-29f5879b rc=1: FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1169 over its budget 1065 | loop_cpu_ratio 0.4361 over its budget 0.2503]
REASON: replay-abdbc164 rc=1: FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1188 over its budget 1065 | loop_cpu_ratio 0.441 over its budget 0.2503]
VERDICT: INCOMPLETE
