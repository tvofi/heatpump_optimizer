Fix review: merge cf3b28cd87bfa843bbc669369414179b0d3331a2

bus-nonce: 78392f618b94ed6852b056b3c75cec7f

Round 1 (first review; no `--reviewed-head`). Reviewed from a detached worktree at cf3b28cd87bfa843bbc669369414179b0d3331a2, merge base 3f27f27d600a4427b574d282377658979ecb700f.

## Evidence

- RESULT mutation-proof: `mutant_run.py --spec --copy-tree` at the head with `env PYTHONPATH=tests/hastub python3 tests/frontend.py`: SURVIVED NULL, KILLED L79 GUARD_OFF, L87 BOOLOP, L135 BOOLOP, L189 GUARD_OFF, L123 GUARD_OFF (drained pin) (ev/mutants_frontend_head.txt). With `python3 tests/typing_ruler.py`: SURVIVED NULL, KILLED L91 GUARD_OFF, L34 RETURN_DEL (ev/mutants_typing_head.txt).
- RESULT fix-reverted: the same spec with the merge base's tests/frontend.py: all four new-check mutants SURVIVED (L123 still killed by existing checks, as its drained pin states), so no pinned new check passes with the fix reverted (ev/mutants_frontend_basetests.txt).
- RESULT kill-reason: each mutant applied alone to a `git archive HEAD` copy fails exactly the one check the body and its ledger row name; L123 fails the two existing `.data` fallback checks, matching its drained row's `failed=2` (ev/mutant_reasons.txt).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures: frontend.py UNPINNED rows over every LISTED operator re-derived under the body's rule: base GUARD_OFF 4/13, BOOLOP 2/3, RETURN_DEL 1/1, all others 0 listed -> 7; head 0 (ev/figures_all_ops.txt). Survivor register rows for frontend.py 1 -> 0. `mutation_table.py --normalize` leaves `git status --short` empty. `closure.py select --diff 3f27f27d60`: `MODE: SCOPED -- 3 script(s) run, 37 scoped out`; frontend `ALL FRONTEND CHECKS PASSED`, doc_claims `ALL 449 checks PASSED`, structure `STRUCTURE RATCHET PASSED`; tests/entities.py not re-run locally (heavy, CI's `tests / fast` shards green at this head are cited) (ev/scoped_checks.txt).
- RESULT metric earned (step 14): every new ledger row's movement disappears when its mechanism (the new checks) is removed, shown by the base-tests run above; the drained typing_ruler and L123 pins are killed by existing tests at this head.
- RESULT claims/version: diff touches no production file, golden, claim file, VERSION, manifest or RELEASE_NOTES heading; env_drift not owed.
- RESULT D12 (owner order): no `custom_components/` or `www/` line changes; no D12 axis reachable; null control holds by construction. Kernel matrix not owed (no `custom_components/` diff).
- RESULT class: the class is frontend.py's unpinned mutation sites; the enumeration rule (`--list` over LISTED operators) returns 0 at the head, so no seam is open.
- RESULT merge: `git merge-tree --write-tree origin/main cf3b28cd87bfa843bbc669369414179b0d3331a2` exits 0.
- RESULT CI: `merge_train.py classify cf3b28cd87bfa843bbc669369414179b0d3331a2 --pr 4124` prints `GREEN cf3b28cd87bfa843bbc669369414179b0d3331a2 pending: none red: none` (rc 0) (ev/classify.txt). Live check-runs at the head via REST: 80 runs, none other than success/skipped (ev/checks_live.txt); no red, so no `## Red checks` answer is owed (owed-reds set: ev/owed_reds.txt). The `tests / mutation` lane draws no mutant on a test-only diff; the targeted mutants above stand in for it.
- RESULT harness: the finder's harness is the mutation table's `--list` enumeration plus `mutant_run.py`, both committed instruments; I re-ran them, not the fixer's copies.

## Notes

- Note: stale-body: the `## Head` section carries a second SHA `23b448ed36be11a5889def2dd5fe404b282f4cbd` that is not this head, and the `## Red checks` entries describe a cancelled run's reds that are all green at this head. Carry: dismissed: paperwork, not code; the checks are green and the head is confirmed by the REST API.
