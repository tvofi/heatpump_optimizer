Fix review: merge a91f96af2ebdcb982b15b84495f4b1fcebdb49be

bus-nonce: c1aa062307d54f195340c1abcf7683ef

## Summary

Round 1 (first review, full scope). Test-only PR: three new checks in `tests/features_surface.py`, nine mutation-ledger pins for `custom_components/heatpump_optimizer/services.py`, one delivery line. No `custom_components/` or `www/` line changes, so no production behaviour moves and the goldens are untouched.

## Evidence

- RESULT head: PR head via REST is a91f96af2ebdcb982b15b84495f4b1fcebdb49be, the head measured, which the body names (`ev/HEAD.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main a91f96af2e` rc=0, no conflict; merge base 3f27f27d60.
- RESULT CI: `merge_train.py classify a91f96af2e --pr 4122` prints `GREEN a91f96af2ebdcb982b15b84495f4b1fcebdb49be pending: none red: none` (rc 0) twice (`ev/classify1.txt`, `ev/classify2.txt`). The `gate` and `tests / coverage-ratchet` reds in the body's `## Red checks` were cancelled runs and are green at this head.
- RESULT mutation proof (step 1) at the head, `mutant_run.py --spec ev/spec_new_checks.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`: SURVIVED NULL; KILLED for the three claimed mutants (services.py:184 GUARD_OFF, :654 GUARD_OFF, :1077 BOOLOP) and for three extra reviewer mutants (184 `and`->`or`, 1077 `is None`->`is not None`, 1077 guard forced to `if True:`) (`ev/mutants_head.txt`).
- RESULT same spec at the merge base 3f27f27d60, without the new checks: all six SURVIVED, NULL SURVIVED (`ev/mutants_base.txt`), so every kill comes from the new checks and no pinned test passes with the change reverted.
- RESULT kill reason: under each of the three claimed mutants, exactly 1 of 507 surface checks fails, and it is the check the pin's `reason` names (schema refusal; forwarded fields `calls=[{}, {}, {'return_time': None}, {'return_time': None}]`; apply_topology tank volume) (`ev/reason.txt`).
- RESULT drained pins killed by `tests/typing_ruler.py` (handle_apply_manual_plan RETURN_DEL, handle_apply_topology RETURN_DEL): KILLED, NULL SURVIVED (`ev/drained_typing.txt`).
- RESULT drained pins killed by `tests/features.py` (4: _set_away_requires_a_field RETURN_DEL, handle_apply_schedule GUARD_OFF, handle_run_optimization GUARD_OFF x2): not re-measured here. `mutant_run.py` reported `UNMEASURED NULL` (the unedited tree exited 1 on this host), and a standalone run of the unedited `tests/features.py` passed `timeout 900` with no FAIL line (`ev/drained_features.txt`, `ev/features_null_tail.txt`). These four rest on CI's green `tests / mutation` lane and the box's drain log, per step 11's "cite CI's heavy runs".
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT figures re-derived: services.py UNPINNED per operator, base->head: GUARD_OFF 5->0 (51 listed), RETURN_DEL 3->0 (19), BOOLOP 1->0 (7), CMP_BOUND 0->0 (2), CONST/RAISE_DEL/CLAMP_DROP list none. That is 9->0, matching the body (`ev/unpinned_counts.txt`). `mutation_table.py --normalize` at the head leaves `git status --short` empty (`ev/normalize_status.txt`).
- RESULT step 5: VERSION, manifest, RELEASE_NOTES.md and tests/golden are untouched in the three-dot diff (`ev/version_untouched.txt`, empty).
- RESULT step 4: no golden or claim file moves, so there is no drift to claim.
- RESULT D12 (owner order): the only axis the checks reach is DHW (tank volume configured in data/options/none x call dhw on/off/absent). The six-row table in the body is asserted row by row in the apply_topology check, null control row included. No production line moves, so the other axes are not reached.
- RESULT step 14: the nine new ledger pins are earned. Each named mutant is KILLED at the head; the three hand-recorded ones SURVIVED at the base without the checks.
- RESULT finder's harness: none named. This is a mutation-debt group whose harness is the mutation table, re-run above.
- RESULT owed reds: `merge_train.py owed-reds` set read (`ev/owed_reds.txt`). No red at this head, so no `## Red checks` answer is owed.
