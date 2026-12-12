Fix review: merge 7120a89cddeb57a547c86cc87806e170ffe13cf5

bus-nonce: e422dcf91f40eb828625f1fd9cae042e
pending-ci: gate

## Evidence

Round 1 (first review; full scope). Reviewed from a detached worktree at 7120a89cddeb57a547c86cc87806e170ffe13cf5, merge base dc0facbae733e874449a7733d8f349964c8c68a0; `dev/governance/roles/` unchanged on main since the merge base. Tests-only diff (`tests/features_inputs.py`, `dev/programme/delivery/4248.md`): no `custom_components/` or `www/` line, so `--kernels`, the D12 matrix (step 6), step 16 and the architecture score do not apply.

- RESULT step1 mutation: `inputs.py` `InputReading.ok_value` `return self.value if self.ok else None` -> `return self.value`: `tests/features_inputs.py` FAILS the stale check, every one of the eight census keys leaking `('stale', v, v)`, `1 of 60 FEATURE CHECKS (inputs) FAILED` (ev/mutant-features_inputs.txt); restored: `ALL 60 FEATURE CHECKS (inputs) PASSED` (ev/head-features_inputs.txt). Kill is for the stated reason (stale value surfaced as ok_value).
- RESULT step3 null controls: fresh arm green at head and under the mutant (third check). Census null control re-run: `_measured_energy` re-keyed to `CONF_HEAT_ENERGY_ENTITY` -> census precondition FAIL (ev/census-null-energy.txt); my own extra perturbation, `_measured_power` read by `read` instead of `read_power_kw` -> census FAIL (ev/census-null-readkind.txt); `max_age_for` forced to the on-change table (power/energy unbounded) -> census and stale check both FAIL (ev/perturb-unbounded.txt), so an unbounded key cannot pass the block vacuously (unbounded maps to `None`, which the precondition's float test refuses).
- RESULT step6 class: `grep -rn ok_value custom_components/` (excluding pycache) returns `inputs.py:151` plus nine `coordinator.py` sites (5184, 5185, 5191-5193, 6544, 6545, 6551, 6588) = 10 lines, matching the body's figure; every coordinator site is in the census; `dhw`/`buffer` bind `reader.read(CONF_DHW_TEMP_ENTITY)`/`reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)` (coordinator.py:5180-5181). No other production module reads `ok_value`.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- RESULT step4 claims: `env_drift.py --claims-only <merge base>` -> `claims hygiene: ... ok`; no golden or claim file in the diff.
- RESULT step5: `VERSION`, manifest, `RELEASE_NOTES.md` untouched (ev/version-untouched.txt).
- RESULT step13 merge: `git merge-tree --write-tree origin/main <head>` rc 0 (ev/merge-tree.txt).
- RESULT scope: `closure.py select` -> `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (doc_claims, entities, features_inputs), as the body states; `doc_claims.py` `ALL 473 checks PASSED`; `entities.py` `ALL 3073 ENTITY CHECKS PASSED` (ev/scoped-others.txt).
- RESULT step14: `structure.py` -> `STRUCTURE RATCHET PASSED`; no budget, closure, INERT, ledger or golden figure moved.
- RESULT step7: PR head (REST) is 7120a89cddeb57a547c86cc87806e170ffe13cf5, the measured head; the body describes the delivery-row commit over code head ed0a111e25f2.
- RESULT step10: body carries none (own group's item, built here); no carry to check.
- RESULT step11/CI: `merge_train.py classify 7120a89c... --pr 4248` polled 12:43-13:17Z, every line `WAIT 7120a89cddeb57a547c86cc87806e170ffe13cf5 pending: gate red: none` (ev/classify.log); returned with `pending-ci: gate` per the brief. Check runs at 13:18Z (ev/check-runs.txt): `tests / mutation`, `tests / typing`, `tests / browser`, `tests / closure-scope`, `tests / briefs`, `governance / instrument-self-tests` and the rest concluded success; `tests / coverage`, `tests / closures`, `tests / arch-instrument`, `tests / fast (3.14, 1/4, 4/4)` still running; the one `gate` failure is the edit run's deferral to the unfinished code run, which classify reads as a wait. No owed red has concluded red, so no `## Red checks` answer is owed (body: none). Mutation table cited from CI, not re-run.
- review_packet's `head-ready` refusal was a GraphQL 403 in this cloud seat, not a head signal; the head was read over REST.

## Findings

- Observation: the census accepts any `dhw.ok_value`/`buffer.ok_value` line without checking which key `dhw`/`buffer` are bound to; today they bind the census keys (coordinator.py:5180-5181), and a rebinding is a production change reviewed under its own closure. Carry: dismissed: no defect at this head, the bindings name the census keys
