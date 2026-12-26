# RESULT: batchf-65b93716-replay-pair

head=65b937161fa9c94ff484f9861ea13514bf45b741
target=65b937161fa9c94ff484f9861ea13514bf45b741
main=659aa761a9d82437857193287e2270798c9fe431
tree=433050d8f6c5f4e7a32707b2012508e35aea6c66

batchf-1 rc=1 (1766 s, logs/000.log)
main-1 rc=1 (1730 s, logs/001.log)
batchf-2: NOT RUN to its end yet: running for 3 min, last line: -- replay install-away.json
main-2: NOT RUN
batchf-3: NOT RUN
main-3: NOT RUN

    FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1233 over its budget 1065 | loop_cpu_ratio 0.3906 over its budget 0.2503]
    
    -- graded synthetic-dhw-only.json
    graded on the job's rulers: ref_ms 26.29 (class ref28), loop_ref_ms 83.17
    FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.708 over its budget 2.708 | loop_cpu_ratio 0.2916 over its budget 0.1838]
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    the last lines:
    |   ok   synthetic-dhw-only.json: the replay ran to the end (confirmation)
    |   48 cycles over 84 entities in 11.8 s; cost {'cpu_ratio': 2.7085, 'peak_kib': 1989.5, 'loop_cpu_ratio': 0.2916, 'timed': 23, 'traced': 24, 'ref_ms': 27.178722000000377, 'loop_ref_ms': 83.16796900000023}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 26.29 (class None), loop_ref_ms 83.17
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1233 over its budget 1065 | loop_cpu_ratio 0.3906 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 26.29 (class ref28), loop_ref_ms 83.17
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.708 over its budget 2.708 | loop_cpu_ratio 0.2916 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 1766.1 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
    FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1078 over its budget 1065 | loop_cpu_ratio 0.3966 over its budget 0.2503]
    
    -- graded synthetic-dhw-only.json
    graded on the job's rulers: ref_ms 27.64 (class ref28), loop_ref_ms 86.6
    FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.59 over its budget 2.708 | loop_cpu_ratio 0.2977 over its budget 0.1838]
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    the last lines:
    |   ok   synthetic-dhw-only.json: the replay ran to the end (confirmation)
    |   48 cycles over 84 entities in 11.7 s; cost {'cpu_ratio': 3.5899, 'peak_kib': 1988.9, 'loop_cpu_ratio': 0.381, 'timed': 23, 'traced': 24, 'ref_ms': 21.24893399999994, 'loop_ref_ms': 67.65933400000002}
    | 
    | -- graded install-away.json
    |   graded on the job's rulers: ref_ms 27.64 (class None), loop_ref_ms 86.6
    |   ok   install-away.json: at least one cycle and one entity
    |   ok   install-away.json: finite
    |   ok   install-away.json: unit
    |   ok   install-away.json: state_class
    |   ok   install-away.json: no_default
    |   ok   install-away.json: agreement
    |   ok   install-away.json: cycle
    |   ok   install-away.json: not_frozen
    |   ok   install-away.json: away
    |   FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1078 over its budget 1065 | loop_cpu_ratio 0.3966 over its budget 0.2503]
    | 
    | -- graded synthetic-dhw-only.json
    |   graded on the job's rulers: ref_ms 27.64 (class ref28), loop_ref_ms 86.6
    |   ok   synthetic-dhw-only.json: at least one cycle and one entity
    |   ok   synthetic-dhw-only.json: finite
    |   ok   synthetic-dhw-only.json: unit
    |   ok   synthetic-dhw-only.json: state_class
    |   ok   synthetic-dhw-only.json: no_default
    |   ok   synthetic-dhw-only.json: agreement
    |   ok   synthetic-dhw-only.json: cycle
    |   ok   synthetic-dhw-only.json: not_frozen
    |   ok   synthetic-dhw-only.json: away
    |   FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.59 over its budget 2.708 | loop_cpu_ratio 0.2977 over its budget 0.1838]
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle cpu
    |   ok   synthetic-dhw-only.json: the cpu arm doubles the whole span cpu_ratio times
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle memory
    |   ok   synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop
    |   ok   synthetic-dhw-only.json: the loop arm doubles the whole span loop_cpu_ratio times
    |   ok   AWAY_COVERED names committed fixtures
    |   ok   the doubled-cost arms are skipped on committed fixtures only, never all
    | 
    | replay lane wall time 1728.3 s
    |   ok   lane wall time within the pull-request replay job's headroom
    | 
    | 2 of 233 replay checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: batchf-1 rc=1: FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1233 over its budget 1065 | loop_cpu_ratio 0.3906 over its budget 0.2503]
REASON: main-1 rc=1: FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1078 over its budget 1065 | loop_cpu_ratio 0.3966 over its budget 0.2503]
VERDICT: INCOMPLETE
