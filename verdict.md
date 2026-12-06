Fix review: merge da532560fbe7d9efd70d86b608021580ad994aad

bus-nonce: 33a69a74f5ff0fe237345480ce516caa

## Scope

Round 2, a delta review over the reviewed head fe8ebad638b159b1b0170d478760f46cd7433e1f (review packet `## Review scope: delta`). The delta, `git diff fe8ebad638 da532560fb`: four `import_arm_self_test` rows in `tools/pr/ci_predict.py` (no code line), and carry 4 in `tools/pr/prepr.sh` `fill_red` (two code lines, a comment, three self-test rows). The two merge commits fd64ee092c and da532560fb merge the branch's own commits; `git diff 754e443c59 da532560fb` over tools/ dev/ tests/ custom_components/ is empty. No production (`custom_components/`) path is in the delta, so the review is not widened.

## Previous verdict's block: resolved

- M2 (`or pkg in tracked` dropped, `tools/pr/ci_predict.py:141`): now killed. `ci_predict self-test: 1 failed`, rc 1, `FAIL a package's `from datetime import x` draws no edge to its own datetime.py` (ev/mut_M2_pkg_guard.txt).
- M3 (`(*SEARCH, own)` -> `(own, *SEARCH)`): now killed. `ci_predict self-test: 1 failed`, rc 1, `FAIL a name both a SEARCH root and the own directory resolve takes the SEARCH root's` (ev/mut_M3_own_first.txt).
- Each row fails for the reason the fix states: the package row asserts no edge from a package's `from datetime import`, and the order row asserts the `tests/` module wins over the sibling. The two new null rows fail under M1 (own root removed: `search = SEARCH`): `12 failed` with `null control: the same directory with no __init__.py is a script's own root` and `null control: with no SEARCH candidate the own directory resolves it` among them (ev/mut_M1_own_root_removed.txt). So the rows do not pass when the root they guard is missing.

## Findings

- No D12 axis is reached: the diff touches no `custom_components/**` or `www/**` file (tools/, dev/, tests/closures.json only); vacuous_probe reads 0 changed production files. Carry: dismissed: no production path in the diff, D12 not reached

## Evidence

- RESULT head: `python3 -I tools/pr/ci_predict.py --self-test` -> `ci_predict self-test: 0 failed` rc=0 (ev/cipredict_selftest_head.txt).
- RESULT carry 4 mutants (ev/fill_red_harness.txt; `fill_red` extracted from each copy of `tools/pr/prepr.sh` and driven by the self-test rows' fixtures on a 3-site key file): head reads 2 lines, rc 0, count 1, and rc 3 on a second run (idempotent). P1, the guard back to `*mutation*)`: rc 3 for 0, count 0. P2, the line back to ``- `mutation` at``: 1 of 2 lines, count 0. The fe8ebad638 copy reads 1, rc 3, count 0. This matches the body's hand-run figures for carry 4.
- RESULT head: `bash tools/pr/prepr.sh --self-test` -> `607 passed, 0 failed` rc=0 (ev/prepr_selftest_head.txt), carry 4's rows `ok` among them; this matches the body's 607.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` rc=0 (ev/vacuous_probe.txt).
- CI: `merge_train.py classify da532560fbe7d9efd70d86b608021580ad994aad --pr 4111` -> `GREEN da532560fbe7d9efd70d86b608021580ad994aad pending: none red: none` rc 0 (ev/classify.txt). The live PR head read by REST is da532560fbe7d9efd70d86b608021580ad994aad. No red, so no `## Red checks` answer is owed. The body's `## Red checks` entries describe cancelled runs that have since been re-run green.
- Merge: `git merge-tree --write-tree origin/main da532560fb` exit 0; stderr `LEDGER-MERGE: resolved tests/closures.json`, no conflict.
- Role contract current: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty. VERSION, manifest and the notes heading are not in the diff; no claim or golden file is in the diff.
- review_packet render refused `head-ready` because classify read through GraphQL was unreadable at render; classify run directly reads GREEN as above.
- Not re-run in this round: figures outside the delta (ancestry_tip_runs network figures, the round-1 diff-mutant table, bus.sh self-test). The body says they were taken before the delta, and the delta touches neither bus.sh nor those harnesses. They were verified in round 1 as far as that verdict states.
