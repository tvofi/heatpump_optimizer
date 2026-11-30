Fix review: merge 4151765d639ac303f45936af57d264898978e0bf

bus-nonce: 71009abced5c7758793373e0f2e3b254
pending-ci: gate

## Scope

Round 1 review of PR #3977 (R11-D3-PINS-solver part 1), from a detached worktree at 4151765d639ac303f45936af57d264898978e0bf. The diff is tests-only: 96 pins in `tests/guard_pins.py` (blocks A..E), 90 `killed_by` ledger rows, the proof specs and runner under `dev/audit/rounds/round11/D3/pins-solver/`, and the delivery row. Nothing under `custom_components/` changes, and neither does `VERSION`, the manifest or `RELEASE_NOTES.md` (`ev/prod-diff.txt` is empty).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 4151765d63` exits 0, so it merges cleanly (`ev/merge-tree.txt`).
- RESULT spec fidelity: all 96 entries of A..E.json apply exactly the judge's recorded `patch` from `JUDGE.json` at a826f55f8c (old->new replace equals the spec's new), and every key is `verified` there. 0 mismatches (`ev/spec-vs-judge.txt`).
- RESULT mutation proof (step 1), re-run at the head with `bash dev/audit/rounds/round11/D3/pins-solver/run.sh` through `mutant_run.py` in archive copies: 96 KILLED, 5 `SURVIVED NULL`, rc=0, 12m40s (`ev/run-sh.txt`).
- RESULT own mutants: four mutants of my own, in shapes the judge did not use, all KILLED with a surviving NULL: `_savings_percentage` upper clip 100->101; `_pin_on_power` floor 0.1->0.2; the eco/normal edge `< 0.4` -> `< 0.41`; `_pin_on_power` with `min(floor, upper)` dropped (`ev/own-spec.json`, `ev/own-mutants.txt`).
- RESULT ledger (step 14): I drove three anchors with `tests/mutation_table.py --anchor ... --scripts tests/guard_pins.py` from the head worktree. `_safety_release_steps GUARD_OFF e1c03d20` printed `PIN RE-VERIFICATION: 1 reproduced` and killed. `_savings_percentage CLAMP_DROP 6d06f326` killed. `DhwPlanner._apply_dhw_min_run CMP_BOUND 219aebba` killed one site and `LIVES` on the other, which matches the body's reason for giving df4de55e no row (`ev/anchor-sample.txt`). All 90 new rows have `killed_by: tests/guard_pins.py`, and each row's `old` line occurs verbatim in its file at the head (`ev/ledger-old-text.txt`). `completeness_problems` prints `[] []`.
- RESULT group arithmetic (step 8), re-derived from `D3-FOLD.json` at e8aefbb452 (sha1 25231ce4..., which matches the body): the group has 131 keys, which split exactly into 96 specs, 34 not built and 1 non-finding, with no overlap and nothing missing (`ev/group-arith.txt`).
- RESULT after-edges: I checked the 34 "not built" keys with `d3_fnstate.functions` from the e8aefbb452 export, comparing each predecessor's merge base with origin/main against its tip. All 34 enclosing functions are rewritten by the predecessor the body names (8b7a4d2e18 and dcc5352d11). None of the 96 built keys sits in a function either predecessor rewrites (`ev/between.txt`).
- RESULT finder's harness (step 2): the judge's probe `probe_6309f3e4a0a6c45f.py` from a826f55f8c, run at the merge base 7a9d34db47 and at the head, prints the same RESULT lines at both ends (baseline 0.1 kW, mutant 0.0 kW, `null_delta_kw=0.0000`). It is flat by construction, since the probe mutates in memory and this diff changes no production line. Its companion is the pin's FAIL under the patch, which is the KILLED line above (`ev/finder-probe-6309f3e4.txt`). I ran only this one probe, not the other 95.
- RESULT null control (step 3): the unpatched head prints `ALL 251 GUARD PIN CHECKS PASSED` (`ev/guard_pins-head.txt`). The five NULL mutants survive.
- RESULT figures re-taken at the head: `STRUCTURE RATCHET PASSED`; ledger `[] []`; `env_drift.py --claims-only <merge base>` ok (now at merge base 7a9d34db47 after the main merge, not da9dee36 as the body quotes) (`ev/figures.txt`). Also `ALL 2821 ENTITY CHECKS PASSED`, `ALL 445 checks PASSED` (doc_claims), and `closure.py select` printing `MODE: SCOPED -- 3 script(s) run, 33 scoped out.`
- Not verified: the body's "every key's own `<key8>` check is among the FAIL lines, and no check outside the five blocks failed" per patch. `mutant_run.py` reports KILLED/SURVIVED only, so I confirmed the kills but not the FAIL-line attribution table.
- Pin quality: I read blocks A and B in full. Each pin calls the production function on a constructed input, asserts a literal outcome with a null arm, and never re-implements a production formula. `_solver_safe` maps an exception to False, so a crash cannot pass.
- Claims (step 4): no golden or claim file is touched.
- Carry (step 10): #3920 (the group's issue) and #3755 are open. The carries to #3920 are the part-2 split that ADR-011 decision 6 names, which is the split-part exception in `fixer.md`. carry_audit at the head: 7 routed, 0 unrouted.
- CI: polled `merge_train.py classify --pr 3977` from 03:30 to 04:01Z; every run printed `WAIT 4151765d639ac303f45936af57d264898978e0bf pending: gate red: none` (`ev/classify-log.txt`); `tests / closures` and `tests / coverage` were still in progress, hence `pending-ci: gate`.
- Red checks (step 11): owed-reds is `ev/owed-reds.txt`. `gate` read failure only with `FAIL run(s) [46346883251] at this head are still being judged; their gate decides`. `tests / nightly-status` failure is not in the owed-reds set, so it is not answered. Live state: `ev/check-runs.txt` and `ev/classify-log.txt`.

## Findings

- Follow-up: the 34 findings deferred behind open predecessors (`handoff/r11-seam-cycle-reporting`, `handoff/r11-outside-start-approach`) are part 2 of this group, to be derived from the landed text. Four are medium. Carry: #3920
- Follow-up: five anchors keep a surviving twin `CMP_BOUND` site (df4de55e, f077d8a9, 01e740ed, 2aff1f5c, 000221f3), so they have no ledger row. I confirmed one (219aebba `LIVES`). Each owes a kill or a triage. Carry: #3920
- Follow-up: the `_power_fraction` modulation-band float edge (`p_max - p_min >= 0.1` reads false for a nominal 0.1 kW band such as 0.5..0.6 kW) is a measured product behaviour, not pinned here. Carry: #3755
- Follow-up: `D3-wave-47430bf93e309e76` is a non-finding at this base (patch text absent), returned to the judge's record. Carry: #3755

## Notes

- Note: body: `## Figures` quotes `env_drift.py --claims-only da9dee36...`, the merge base before the orchestrator's main merge. At this head the merge base is 7a9d34db47, and the check is ok there too.
- Note: body: the FAIL-line attribution table is the fixer's. This review re-proved the kills, not which check names failed under each patch.
