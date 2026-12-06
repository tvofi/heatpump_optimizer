Fix review: merge 8324e8ed857ba6a0270568c02a73d322b227d347

bus-nonce: fa23338d46b8247029dcdffaef2d82af

Round 1 (first review, full scope). Test-only PR: pins all six RATCHETED diagnosis.py sites; no production, VERSION, manifest, notes-heading, golden or claim-file line changes.

## Evidence

- RESULT mutation proof (step 1): each of the six mutants applied by hand at the head, one at a time, fails exactly its named check for the stated reason (ev/mutants.txt). 106 GUARD_OFF publishes contributions {'outdoor_temp': +-inf}; 109 GUARD_OFF gives 2 simulate_step calls at 0.0; 109 CMP_BOUND gives 1 call at 1e-9; 119 CMP_BOUND drops the 0.005 K shift; each prints `1 of 69 FEATURE CHECKS (MODEL SEAM) FAILED`. 100 and 142 GUARD_OFF fail tests/typing_ruler.py (arg-type +1, index +5).
- RESULT reverted tests: with tests/features_model.py at the merge base, all four new-check mutants survive (`ALL 66 FEATURE CHECKS (MODEL SEAM) PASSED`), so the kills are earned by the added checks (ev/base_test_survival.txt).
- RESULT null control: unmutated head `ALL 69 FEATURE CHECKS (MODEL SEAM) PASSED`.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures re-derived at merge base 4ef23b9b35 and head (ev/figures_base.txt, ev/figures_head.txt): unpinned GUARD_OFF 4 -> 0, CMP_BOUND 2 -> 0; all sites 14 at both (GUARD_OFF 8, RETURN_DEL 4, CMP_BOUND 2); other operators 0. `STRUCTURE RATCHET PASSED` at head.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict.
- RESULT CI: `GREEN 8324e8ed857ba6a0270568c02a73d322b227d347 pending: none red: none` (classify rc 0, ev/classify.txt). The one failing run, tests / nightly-status, is not in the owed-reds set, so no Red checks answer is owed. Gate, entities and mutation lanes cited from CI, not re-run.
- RESULT D12: no custom_components/ or www/ line changes; no combination matrix owed. One-seam class (one module's mutant inventory); the enumeration rule is mutation_table.py's inventory, which returns 0 unpinned at head.
- RESULT kernels: diff touches no custom_components/ file, so the --kernels run is not owed.
- Note: stale-body: the body's Head section names merge base 8a9c9a5e54 and a 9860abfc line, while the merge base measured here is 4ef23b9b35; every figure re-derived at 4ef23b9b35 matches the body's.
