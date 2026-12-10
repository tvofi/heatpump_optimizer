Fix review: merge f844ed53172c1c8b6904d083694c1c3f4b21cf15

bus-nonce: 8d58216103b7d5daa9c51e657a448566
pending-ci: tests / closures

## Scope

Round 1 (first review, full scope). Diff `2c2d7a2dc3...f844ed5317`: `dev/audit/config/scopes.json` (D5 glob `dev/audit/harnesses/**` moved from seat s10 to a new s2 entry, steps M1-M4) and `dev/programme/delivery/4209.md`. No `custom_components/`, `www/`, golden, claim file, budget, `VERSION`, manifest or notes heading touched. `dev/governance/roles/` unchanged between the merge base and origin/main.

## Evidence

- RESULT: `check_scopes.py --repo .` at the merge base `2c2d7a2dc3` exits 1 with `over ledger.max_units 4500: s10 holds 4564 units`; at the head it exits 0 (ev/check_scopes_base.txt, ev/check_scopes_head.txt).
- RESULT: the body's per-seat figures were re-derived from the same instrument's output. s10 goes from 445f/4564u to 41f/2472u and s2 from 17f/79u to 421f/2171u, so 404 files and 2092 units move each way. Every other D5 and D6 seat is byte-identical between base and head.
- RESULT: mutation, reverting scopes.json to `c1a4f2e18e^` at the head. `check_scopes.py --repo .` gives rc 1 with the s10 4564 refusal, and `--self-test` gives rc 1 (ev/selftest_revert_mutant.txt).
- RESULT: mutation, dropping the new s2 entry. `check_scopes.py` gives rc 1 with `s9 holds 6268 units`, because the files fall to another seat and still breach the cap. Neither mutant survives.
- RESULT: `check_scopes.py --repo . --self-test` at the base is `SELF-TEST FAILED`. The four live-scope arms the body names read False: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in .claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default invocation exits 0 on the live scopes`. At the head it is `SELF-TEST passed` with rc 0 (ev/selftest_base.txt, ev/selftest_head.txt).
- RESULT: `dev/audit/harnesses/owner_only_channel.py --self-test` exits 1 at the base with `FAIL SCOPES null`, and 0 at the head with `ok SCOPES null` (ev/owner_only_*.txt).
- RESULT: the vacuous probe (`proto/vacuous-probe`) prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT: `git merge-tree --write-tree origin/main f844ed5317` exits 0 against origin/main `44bcd60824`, so it merges cleanly (ev/merge_tree.txt).
- Class: the cap is a per-seat predicate, and at the head every D5 seat is at or below 4500 (highest s7 4445, s5 4423). D6 is unchanged and passes. This is a one-seam class: s10 was the only breaching seat at the base.
- No test or seat brief pins which D5 seat owns `dev/audit/harnesses/**`, checked by a tree search excluding `dev/audit/rounds/`. `.claude/workflows/audit-find.js` BOXES places D5-s2 in B2 `light` and D5-s10 in B12 `light`. Both are compute-class slots, not size slots, so the re-cut leaves box placement valid.
- D12: not reached, because no `custom_components/` or `www/` path is in the diff.
- Finder's harness: none named. The defect's detector is `check_scopes.py` with its self-test, and I re-ran it at both ends above.
- CI: see the `## CI` section.

## CI
- classify was polled from 23:47Z to 00:25Z, at least 60 s apart, and every run returned rc 3 with `WAIT f844ed53172c1c8b6904d083694c1c3f4b21cf15 pending: gate red: none`. The only check still running is `tests / closures`.
- `governance / instrument-self-tests` (the red this hotfix removes) is `completed success` at this head (ev/check_runs.txt).
- `tests / nightly-status` is red at this head. It is not in the set `merge_train.py owed-reds` prints, so no answer is owed and it blocks nothing.
- `gate` reads failure while `tests / closures` is still running. classify reports `gate red: none`, and the relay re-checks the gate before posting.
