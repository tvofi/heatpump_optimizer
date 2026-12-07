Fix review: merge ba5686236e4994ebecd376e767c1eaaaca27e4cb

bus-nonce: 25412028f878a8c23efb794095855e46

## Summary

Round 1 review of #4168 (tests-only: 27 new checks in tests/guard_pins.py block G, 25 killed_by ledger rows, spec G.json). No file under custom_components/, VERSION, a manifest, RELEASE_NOTES.md, a golden, a claim file, structure budgets or closures.json is touched at this head, so the D12 combination matrix (owner order, custom_components/** or www/** only) is not reached and the claim/drift and version steps (4, 5) are vacuous.

## Evidence

- RESULT mutation-proof: `bash dev/audit/rounds/round11/D3/pins-solver/run.sh G` at the head -> SURVIVED NULL, KILLED 26 of 26 judged keys, rc=0 (ev/mutation-run-G.txt).
- RESULT null-control: unpatched head `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` -> ALL 485 GUARD PIN CHECKS PASSED (ev/null-control.txt), matching the body.
- RESULT vacuous-probe: VACUOUS-PROBE: PASS, 0 changed production files, rule A 0 B 0 C 0 (ev/vacuous-probe.txt). No pinned test can pass with a fix reverted: there is no production fix; the base-direction screen is the body's (pins absent at the base), not re-run by this seat.
- RESULT ledger: anchor `DhwPlanner._plan_dhw_min_cost CLAMP_DROP a1bf87cc` re-driven with `mutation_table.py --anchor ... --scripts tests/guard_pins.py` -> both sites killed, PIN RE-VERIFICATION 2 reproduced 0 not (ev/anchor-a1bf87cc.txt); `layout_problems`/`completeness_problems` -> [] [] (ev/ledger-completeness.txt). The other 24 rows were not individually re-driven by this seat; CI `tests / mutation` is success at the head.
- RESULT kernels: block G (27 pins, own runner) under `cloud-setup.sh --kernels` -> ran SkylakeX Haswell Sandybridge Nehalem; red on none (ev/kernels-blockG.txt). Done because several pins compare LP outputs exactly (`== 0.1`, `== 0.0`, array_equal).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc=0 against origin/main 578ebe43c3 (ev/merge-tree.txt); head is behind main and merges cleanly.
- RESULT ci: `merge_train.py classify ba5686236e4994ebecd376e767c1eaaaca27e4cb --pr 4168` -> GREEN, pending none, red none (ev/classify.txt). The one failing check run, `tests / nightly-status`, is not in `merge_train.py owed-reds`, so no Red-checks answer is owed; body's `none` stands.
- RESULT head: live PR head (REST pulls/4168) equals ba5686236e4994ebecd376e767c1eaaaca27e4cb; the body's `## Head` names it.
- Pin quality read: each pin calls the production method and asserts a behaviour (None vs plan, argmax step, call count, released ids, neutral dict) with its own null arm; mocks are limited to linprog spies/stubs, _dhw_cop_profile and _safety_release_steps, as the body states.
- Not re-derived by this seat: the finder-probe figures (e.g. b25e80c5 shortfall 0.2711 -> 6.3719), the base screen's 27 SURVIVED + KILLED 24ef8e54, and d3_fnstate's `same 62 changed 66`; they rest on out-of-tree exports this seat did not rebuild. The finder's harness is flat at both ends by construction (no production line changes).
- review_packet render refused `head-ready` because its classify call hit GraphQL (HTTP 403 from this session); classify run directly here read the head GREEN.

## Findings

- Follow-up: anchor `dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 051a1593` keeps two surviving non-judged sites (`horizon = (n_steps)`, and the `dt <= 0`-only variant); each owes a killing check or a survivor_triage record. The body names its control (`mutation_table.py --anchor ... --scripts tests/guard_pins.py`). Carry: #3755
- Follow-up: D3-wave-24ef8e54dad20484 and D3-wave-de02e0a048abc451 are returned to the judge as non-findings at this base. Carry: #3755
