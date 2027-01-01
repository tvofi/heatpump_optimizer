# verify-D5-9

30 votes: 27 verify, 3 weaken, 0 refute, 0 unresolved. Of the 153 rows the finder calls false, 145 stand under this seat's own predicates, 8 do not.

Run from the baseline tree's root, each in under a minute:

    PYTHONPATH=tests/hastub:tests:custom_components:tools/ci python3 $HOME/verify-D5-9/v2_units.py [--reword]
    PYTHONPATH=tests/hastub:tests:custom_components python3 $HOME/verify-D5-9/v2_disputed.py
    PYTHONPATH=tests/hastub:tests:custom_components python3 $HOME/verify-D5-9/v2_miss.py
    python3 $HOME/verify-D5-9/v2_long_sentences.py [--split20]

Helper agents gathered line references for the units; the predicates, runs and votes are this seat's.

## D5-s9-01: weaken (low)

- Claimed 63, reproduced 63, mine 59
- Method: V1: ledger_m4.py re-run, 63 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 59 of 63; the unit's text and code read by this seat or a helper, judged here
- Attacks: 59 of 63 stand. Not counted: #332bc83d51 (formula equals dhw_mixed_litres on the default store, effectiveness 1.0; control at 0.8 differs, v2_disputed.py); #b225d829bd (the constant named is the sentence's subject; its producers do write literals); #9ef8e795a6 (past tense about the old service); #e48af5a8d6 (the row faults the census as one-sided and shows no sensor that breaks the sentence). Weakest counted: #abd1b16ab7 (the key holds the name and the file), #46fb1c30fb ('the shape of'), #ecff227b3f. Perturbation --perturb tests/entities.py: 63 to 0 (total 153 to 90); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-02: verify (low)

- Claimed 18, reproduced 18, mine 18
- Method: V1: ledger_m4.py re-run, 18 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 18 of 18; the unit's text and code read by this seat or a helper, judged here
- Attacks: 18 of 18 stand. Weakest: #0e3298ac0d and #7bbe82a672 give the order of unit() and the solve wrongly with no effect on the value; #da36e81566 says README for docs/how-it-works.md; #ca5b558692 does not name its two sites, and optimizer.py:5320 passes the matrix positionally. Perturbation --perturb tests/stress.py: 18 to 0 (total 153 to 135); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-03: verify (low)

- Claimed 13, reproduced 13, mine 13
- Method: V1: ledger_m4.py re-run, 13 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 13 of 13; the unit's text and code read by this seat or a helper, judged here
- Attacks: 13 of 13 stand. All are labels of check blocks that name a case the block lacks; #762e24594c (the case is at line 1351, under another label) and #8c294e4cfd are the weakest. #a74a4cb924 is more than wording: setup_check.py:1363-1370 falls back to vs_ok = True as valve_store.wood_valve_position does not exist, so that check tests nothing (lead for D3). Perturbation --perturb tests/setup_check.py: 13 to 0 (total 153 to 140); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-04: weaken (low)

- Claimed 10, reproduced 10, mine 9
- Method: V1: ledger_m4.py re-run, 10 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 9 of 10; the unit's text and code read by this seat or a helper, judged here
- Attacks: 9 of 10 stand. #309f8aea81 is refuted: the finder says the file never calls M.houses(), but setup_outcomes.py:3707 does, with M = generality_matrix (1 call by ast, v2_disputed.py). Weakest counted: #c3cc28dbcf ('reached houses' may mean breadth rows). Perturbation --perturb tests/setup_outcomes.py: 10 to 0 (total 153 to 143); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-05: verify (low)

- Claimed 7, reproduced 7, mine 7
- Method: V1: ledger_m4.py re-run, 7 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 7 of 7; the unit's text and code read by this seat or a helper, judged here
- Attacks: 7 of 7 stand. #d6408b221a is false only to the letter: hastub is mounted too, yet harness still is not. Perturbation --perturb tests/ha_contract.py: 7 to 0 (total 153 to 146); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-06: weaken (low)

- Claimed 5, reproduced 5, mine 2
- Method: V1: ledger_m4.py re-run, 5 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 2 of 5; the unit's text and code read by this seat or a helper, judged here
- Attacks: 2 of 5 stand. Refuted by running the fixture (v2_disputed.py): #cd3b68e112 and #f254bcb8a2, as tests/features.py:66353 passes _r11ar_window(0, 3) for the null arm, and the pump stays on with it and goes off with the default window (control); #08d7ac8cee, as the cycle drives only the write half: sensor.outdoor reads -5.0 and the coordinator still holds outdoor_temperature=5.0, and frost_hold.py:106 latches on an unread sensor, as the comment says. Perturbation --perturb tests/plants.py: 5 to 0 (total 153 to 148); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-07: verify (low)

- Claimed 4, reproduced 4, mine 4
- Method: V1: ledger_m4.py re-run, 4 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 4 of 4; the unit's text and code read by this seat or a helper, judged here
- Attacks: 4 of 4 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/nightly_ha.py: 4 to 0 (total 153 to 149); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-08: verify (low)

- Claimed 4, reproduced 4, mine 4
- Method: V1: ledger_m4.py re-run, 4 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 4 of 4; the unit's text and code read by this seat or a helper, judged here
- Attacks: 4 of 4 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/nightly_status.py: 4 to 0 (total 153 to 149); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-09: verify (low)

- Claimed 3, reproduced 3, mine 3
- Method: V1: ledger_m4.py re-run, 3 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 3 of 3; the unit's text and code read by this seat or a helper, judged here
- Attacks: 3 of 3 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb custom_components/heatpump_optimizer/ledger.py: 3 to 0 (total 153 to 150); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of production code, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-10: verify (low)

- Claimed 3, reproduced 3, mine 3
- Method: V1: ledger_m4.py re-run, 3 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 3 of 3; the unit's text and code read by this seat or a helper, judged here
- Attacks: 3 of 3 stand. #986cfe509a is behaviour as well: read_state raises AttributeError on a JSON list, where its docstring promises None (lead for the lane's owner; the file is the repository's own cache). Perturbation --perturb tests/lane_skip.py: 3 to 0 (total 153 to 150); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-11: verify (low)

- Claimed 3, reproduced 3, mine 3
- Method: V1: ledger_m4.py re-run, 3 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 3 of 3; the unit's text and code read by this seat or a helper, judged here
- Attacks: 3 of 3 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/profiles.py: 3 to 0 (total 153 to 150); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-12: verify (low)

- Claimed 2, reproduced 2, mine 2
- Method: V1: ledger_m4.py re-run, 2 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 2 of 2; the unit's text and code read by this seat or a helper, judged here
- Attacks: 2 of 2 stand. #aec121417f is weak: the stub's client stores the reference and hands it to async_get_clientsession, which this script stubs. Perturbation --perturb tests/open_meteo.py: 2 to 0 (total 153 to 151); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-13: verify (low)

- Claimed 2, reproduced 2, mine 2
- Method: V1: ledger_m4.py re-run, 2 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 2 of 2; the unit's text and code read by this seat or a helper, judged here
- Attacks: 2 of 2 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/wood_advisor.py: 2 to 0 (total 153 to 151); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-14: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb custom_components/heatpump_optimizer/learner_progress.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of production code, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-15: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb custom_components/heatpump_optimizer/learning_freeze.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of production code, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-16: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb custom_components/heatpump_optimizer/legionella.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of production code, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-17: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/ha_floor.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-18: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/harness.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-19: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/harness_headers.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-20: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stands; the append precedes both refusals, so a rejected call is recorded. Fails only if 'accepted' is read as 'received'. Perturbation --perturb tests/hastub/homeassistant/components/ai_task.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-21: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/hastub/homeassistant/components/sensor.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-22: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/hastub/homeassistant/helpers/entity.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-23: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/hastub/homeassistant/util/dt.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-24: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/layout.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-25: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stands; lines 386-396 of the same file carry the re-derived 1.03 %, so the two comments contradict each other. Perturbation --perturb tests/optimality.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-26: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/physics_metamorphic.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-27: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/solar_alignment.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-28: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stands: the chatter check goes through issue(), and the script exits 1 on any issue. Perturbation --perturb tests/validate.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-29: verify (low)

- Claimed 1, reproduced 1, mine 1
- Method: V1: ledger_m4.py re-run, 1 units, equal to the claim (load1 1.81, thread_factor 1.00), semantic.py 20 of 20; V2: v2_units.py, own comment reader and a predicate per unit, 1 of 1; the unit's text and code read by this seat or a helper, judged here
- Attacks: 1 of 1 stand; no reasonable reading of the sentence beside its code saves it. Perturbation --perturb tests/worker_deadlines.py: 1 to 0 (total 153 to 152); mine --reword: 0. It is weak evidence by itself: it deletes the quoted words, so the count rests on the recorded rows and not on the code; hence the predicate per unit. Severity: no effect in the house; a developer is misled when editing. Overlap with another id: none in this unit.
- Reach: not a run-time path: comment text of the test suite, met by a developer only
- Class: N-comment-style; seam rule: partly: it replays the rows recorded in rows.jsonl and finds no new one; 3 of 30 drawn `true` rows of the ledger are false or unsupported, so the class is wider than the list
- Metric: units of the file whose quoted phrase stands in a comment or docstring while this seat's own predicate over the code (executed value, ast count or pattern over code-only text) contradicts it

## D5-s9-30: verify (low)

- Claimed 529, reproduced 529, mine 526
- Method: V1: ledger_m4.py re-run, 529 units in 25 files, equal to the claim (load1 1.81, thread_factor 1.00); V2: v2_long_sentences.py, own parser and splitter, 526 of 4669 blocks in 24 files
- Attacks: Perturbation --perturb-c5: 529 to 0; mine --split20: 0. Null control: two 40-word sentences count 0, one of 41 words counts 1. Leave-one-out: 169 remain without tests/entities.py, which holds 357 (68 %). Splitting also at ; and : leaves 256, so half of them are chains of clauses. Above 60 words: 82. Severity: nothing at run time; a developer reads slower. Overlap: none in this unit; the record itself names D5-k3-128 and D5-k3-158, of another file.
- Reach: not a run-time path: comment text, met by a developer only
- Class: N-comment-style; seam rule: yes: text_ledger units are recounted live over the 80 files of the seat, and 526 by a second parser agrees; files outside the seat are not in it
- Metric: comment blocks and docstrings, read with tokenize and ast, whose longest sentence (ended by . ! ?, a blank line or a list item) has more than 40 words

## Miss rate of seat D5-s9 (30 `true` rows, seed 13)

3 of 30 (10 %) are false or unsupported: 1 false, 2 unsupported. Leads, not findings:

- `tests/stress.py#c3836f962b` (false): "The arm below it is the same attributable"; the arms pass 0.5 and 3.5 MiB.
- `tests/stress.py#1ec8529076` (unsupported): `simulate_steps` is described with two sources; `counting_dhw_step` adds a third.
- `tests/house_plant.py#2bbe194643` (unsupported): the label says the coil lowers the wood tank; its arms compare `dhw` and never the wood tank.

"Four calls per solve" and "unchanged CPU" in `#1ec8529076` were not measured. Sentences that recount past releases (rows 2 and 10) have no check in the tree and are not counted.

```
 1 tests/entities.py#e536318c3e L14686 holds
 2 tests/entities.py#7c862d0af3 L20215 holds
 3 tests/nightly_ha.py#d44a4e9bd8 L1365 holds
 4 tests/nightly_ha.py#eaaad5a722 L1033 holds
 5 tests/stress.py#1ec8529076 L884 unsupported
 6 tests/stress.py#3aac4916f4 L5410 holds
 7 tests/worker_deadlines.py#f8c18fe68d L573 holds
 8 tests/entities.py#895a605ba8 L4465 holds
 9 tests/layout.py#ebf2beba61 L482 holds
10 tests/entities.py#26e1ab98bf L10644 holds
11 tests/nightly_ha.py#f84671d4f0 L2406 holds
12 tests/entities.py#5ff8e2f29b L52101 holds
13 tests/typing_ruler.py#39c4128fe3 L565 holds
14 tests/entities.py#f12ab4bd46 L9845 holds
15 tests/house_plant.py#2bbe194643 L446 unsupported
16 tests/plants.py#4840af4dfc L155 holds
17 tests/entities.py#00e7eb34a6 L4562 holds
18 tests/entities.py#1db5268947 L39269 holds
19 custom_components/heatpump_optimizer/legionella_notices.py#a090dc73b0 L173 holds
20 tests/entities.py#3134511fe4 L52150 holds
21 tests/stress.py#c3836f962b L4977 false
22 tests/entities.py#b34bafa4bd L7866 holds
23 tests/plants.py#ad9ec70369 L1469 holds
24 tests/entities.py#e794ab8c89 L20905 holds
25 custom_components/heatpump_optimizer/ledger.py#1ae2e9c272 L611 holds
26 tests/entities.py#32959c5a25 L41905 holds
27 tests/entities.py#95840f4307 L37198 holds
28 tests/stress.py#39dec0cefa L4035 holds
29 tests/nightly_ha.py#df40874bc3 L1043 holds
30 tests/hastub/homeassistant/config_entries.py#5afba54f8e L215 holds
RESULT c3836f962b_attributable_of_the_two_arms=[0.5, 3.5] MiB (the comment: the same)
RESULT 1ec8529076_third_step_source=1 sites (simulate_dhw_step adds to simulate_steps; the docstring names two)
RESULT 2bbe194643_arms_comparing_wood_tank=0 arms
RESULT miss=3 of 30 rows
RESULT miss_false=1 of 30 rows
RESULT thread_factor=1.00
RESULT load1=0.15
RESULT swapins=0 count
```
