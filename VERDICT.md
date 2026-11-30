Fix review: merge ad6b09cd6581dad2025d0f99dee954d1da710f11

bus-nonce: de0b42fdd49f917c803cdab4c78f5748
pending-ci: gate

Round 1 (first review of this PR; full scope).

## Evidence

- RESULT head: measured ad6b09cd6581dad2025d0f99dee954d1da710f11, the PR's live head at verdict time and the body's `## Head` SHA (`ev/HEAD.txt`).
- RESULT role drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT merge: `git merge-tree --write-tree origin/main ad6b09cd…` exits 0 with no conflict, so there is no claim-file driver marker to read.
- RESULT untouched: the three-dot diff over `custom_components/`, `VERSION` and `RELEASE_NOTES.md` is empty, and no file under `tests/golden/` moved, so there is no fixture drift to claim.
- RESULT spec vs judge: each of the 96 entries in `dev/audit/rounds/round11/D3/pins-solver/{A..E}.json` is the judge's own `patch` from `JUDGE.json` at a826f55f8c (old→new, one occurrence), and every one is verdict `verified`: 96 entries, 0 mismatches (`ev/spec_vs_judge.txt`).
- RESULT partition re-derived: `D3-FOLD.json` at e8aefbb452 gives `R11-D3-PINS-solver` 131 distinct findings. Spec 96 + not-built 34 (parsed from the body) + non-finding 1 = 131, with no overlap, nothing missing and nothing extra. The not-built set is medium 4, low 29, nit 1, which matches the body's "four medium". The non-finding text `f.size < n_steps` has 0 hits under `custom_components/` at the head (`ev/group_count.txt`).
- RESULT mutation proof (the PR's driver): `bash dev/audit/rounds/round11/D3/pins-solver/run.sh` gives 96 `KILLED` and 5 `SURVIVED NULL`, and exits 0 (`ev/mutant_run.log`).
- RESULT mutation proof (my own driver, `git archive` copy per patch, FAIL lines captured): 96 of 96 patches turn `tests/guard_pins.py` to rc=1 with the key's own `R11-D3-PINS-solver <key8>` check among the FAIL lines, and 0 FAIL lines outside the five solver blocks (`ev/own_driver.log`). This confirms the body's "96 of 96" and "no check outside the five blocks".
- RESULT null control: on the unpatched head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 251 GUARD PIN CHECKS PASSED`.
- RESULT ledger rows earned (step 14): at the head, `mutation_table.py --anchor` reproduces the rows for `_power_fraction CMP_BOUND 5c0bd2a0` and `_safety_release_steps GUARD_OFF e1c03d20` (`PIN RE-VERIFICATION: 1 reproduced`). Ablation: with the merge base's `tests/guard_pins.py` (pins removed) in a scratch commit, the `5c0bd2a0` row reads `PIN NOT REPRODUCED … LIVES`, so the row comes from the pins and not from the instrument (`ev/ledger_anchor_spot.txt`, `ev/ledger_ablation.txt`).
- RESULT no-row claim: `classify_space_steps CMP_BOUND 25b0718e` at the head has one site killed and one that `LIVES`, which matches the body's twin-site reason for withholding that row.
- RESULT cheap checks at the head: `tests/structure.py` prints STRUCTURE RATCHET PASSED. Ledger completeness prints `[] []`. `env_drift.py --claims-only <merge base>` is ok. `harness_headers.py` prints ALL 112 PASSED. `closure.py select` prints `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, guard_pins). The `tests/closures.json` delta adds the new `run.sh` to inert reads plus a timing field (`ev/cheap_checks.txt`).
- RESULT pin shape: I read block A. The pins call production (`get_current_action`, `_power_fraction`) on hand-built inputs and assert literal outcomes, with boundary ties and null arms. `_solver_safe` maps an exception to a failed check. None re-implements a production formula.
- Finder's harness: I did not re-run the judge's `rerun.py`/`analyse.py` (out-of-tree export). The diff leaves `custom_components/` unchanged, so the probes read the same at both ends by construction. Their companion (each pin failing under its patch) I re-ran at the head, and the ablation above shows the base side.
- Not re-derived: the body's `d3_fnstate.py` "same 110 changed 18 gone 0 module 3" line and the 90/3/3/1 split from the judge's analyser (export-only instruments, not run). The 90 ledger-row count was not counted independently beyond the 99-file diffstat less 9 non-ledger files = 90 rows, which matches.
- CI: `merge_train.py classify` printed `WAIT … pending: gate red: none` on every run from 15:59 to 16:35 UTC (`ev/classify.log`). `gate` currently reads failure as an interim aggregator: its log says `FAIL run(s) [46454780934] at this head are still being judged; their gate decides` while `tests / closures` is in progress (`ev/gate_interim.txt`). `tests / nightly-status` is red and is not in `owed-reds` (`ev/owed_reds.txt`). The body's `## Red checks` answers the earlier-head reds (`tests / fast (3.14, 2/4)`, `tests / closures` as UNDER-SCOPED-type inert reads, `gate`, `pr-contract`).

## Findings

None of my own. The body's forward-carries (#3920 and #3755) were audited by `carry_audit.py` at the head with 7 routed and 0 unrouted.
