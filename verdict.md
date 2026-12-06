Fix review: merge 193d246640fefe2ab68d15b04cf1ee7c5e526cfb

bus-nonce: 7d09cae7438896a95aae5380222ac1d9

## Summary

Round 1 (first review, full scope). Test-only PR: two new checks in `tests/finite_boundary.py` plus four `killed_by` ledger rows for `store.py`; no production line changes (the three-dot diff touches no `custom_components/` or `www/` path), so no D12 combination matrix is reached.

Note: stale-body: the body's `## Head` section carries a second line naming 0534580f81 (an earlier commit of this branch) next to the merge base; the head it states, and the one I measured, is 193d246640fefe2ab68d15b04cf1ee7c5e526cfb.

## Evidence

- RESULT mutation proof at head (`mutant_run.py --spec ev/fb.json --cmd 'python3 tests/finite_boundary.py'`): SURVIVED NULL, KILLED poisoned_int_bound, KILLED bound_instants_len, KILLED parses_len (ev/mut_head.txt).
- RESULT same spec at the base 0718b3c629's test file (store.py byte-identical to head): SURVIVED NULL, SURVIVED poisoned_int_bound, SURVIVED bound_instants_len, KILLED parses_len (ev/mut_base.txt). The two new kills come from this diff's checks; the drained `_parses` kill was already earned by an existing check, as its ledger row records.
- RESULT both new mutants applied at once: finite_boundary.py fails exactly the two new checks, for the stated reason (int ABSURD kept as 1000000000000000; 16-char stamp 2030-01-01T00:00 left unbounded), "2 of 129 FINITE BOUNDARY CHECKS FAILED" rc=1 (ev/named.txt).
- RESULT drained pin `_fields GUARD_OFF 710abac2` re-run with `--cmd 'python3 tests/debug_collect.py'`: SURVIVED NULL, KILLED fields_guard_off (ev/mut_fields.txt).
- RESULT figure "store.py unpinned sites 4 -> 0": re-derived via `mutation_table.unpinned_sites(load_budgets(), inventory())` filtered to store.py: 4 at the base (the four anchors), 0 at the head.
- RESULT vacuous probe (proto/vacuous-probe): VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (ev/vp.txt).
- RESULT `python3 tests/structure.py` at head: STRUCTURE RATCHET PASSED.
- RESULT `git merge-tree --write-tree origin/main 193d246640fefe2ab68d15b04cf1ee7c5e526cfb`: rc 0, merges cleanly.
- RESULT VERSION, manifest.json and RELEASE_NOTES.md untouched by the three-dot diff; no golden or claim file touched (env_drift step not reached).
- RESULT `merge_train.py classify 193d246640fefe2ab68d15b04cf1ee7c5e526cfb --pr 4151`: GREEN 193d246640fefe2ab68d15b04cf1ee7c5e526cfb pending: none red: none. The packet's `tests / nightly-status` failure is not in `owed-reds`, so owes no answer.
- Role contract current: `git diff merge-base...origin/main -- dev/governance/roles/` empty.
- Not re-derived: the body's scoped-gate counts (doc_claims 449, entities 2896); CI's gate is green at this head and is cited instead.
- Forward-carry: body states none; nothing carried owed (test-only pin, no later-stage finding).

## Findings

none
