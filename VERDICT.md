Fix review: merge 154661aa3c87ee37673a2d43f55bc8a2974516f8

bus-nonce: a47a2bb12e7ecbc0bfd40ab593c13877
pending-ci: gate

## Evidence

Round 1, full scope (no prior reviewed head). The three-dot diff against merge base a5dbe3d3a0 adds only `dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md` and `dev/programme/delivery/4229.md`. It changes no production, test, claim, golden, budget or closure file. `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched (`git diff --name-only` over those paths prints nothing).

- RESULT step 1 (mutation): the diff writes no production line, so there is no mutant to draw. `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT step 2/3 (finder's harness, null control): none is named. That is correct for an analysis-only diff. The RCA's own control was reproduced, as below.
- RESULT step 4 (claims): neither claim file is in the diff. `env_drift.py --all` was not completed here: it ran past 200 s and was terminated. With no production or fixture change, the diff cannot move a fixture.
- RESULT step 6 / D12: no `custom_components/` or `www/` path, so no D12 axis is reached.
- RESULT step 8, reproduction: `ci_predict.py --base 69dce95ccd` at 0cd09e404c prints `PREDICT tests / closures INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)` and advises `--apply-inert`. At 4c658176d0 it predicts only `governance / wave-script` and no closures red. Both match section 1 (ev/ci_predict_*.txt).
- RESULT step 8, citations at 513331e0b9: `tests/closure.py:2414` reads `committed = table["closures"]`, and 2490-2495 compares `inert_reads` against the recording. `tools/pr/ci_predict.py:283` is `def inert_siblings`. Lines 1577-1578 carry the "leaves INERT through INERT_EXCEPT ... and joins" advice. `tests/entities.py:37708-37709` holds the `_pyc_fns(Path("tools/audit/seat/verify_eight.py"), "worker", "run")` call. `prepr.sh:645-652` names `--apply-inert` as the pre-push repair. The `committed = ...` line is 2414 at that SHA, not 2413, which is within one line.
- RESULT step 8, CI record: #4218 merged at 2026-12-10T11:47:23Z by tvofi at head 4d39fb6a. Job 149018300757 is `tests / closures` failure 09:36:39Z-10:13:38Z, `SCOPE_CASE: full`. Job 149069515100 is `closures-autofix` failure at 10:42Z. Job 149161111451 is a main `tests / closures` failure at d191021e5d. All of these agree with the document.
- RESULT step 13: `git merge-tree --write-tree origin/main <head>` exits 0, so there is no conflict (ev/merge_tree.txt).
- RESULT step 11: the earlier `gate` failure (check 149472179860, 20:06Z) predates the re-run CI on this head. Live classify is quoted under CI below. The body's `## Red checks` names `tests / closures`, `closures-autofix` (inherited from main, repair owned by hotfix #4230) and `pr-contract`.
- RESULT step 10: `## Forward-carry` is n/a. Both of the analysis's findings are proposals for round-end triage under the instrument freeze. The analysis records them in the tree (sections 2 and 4) and no live group owns `inert_siblings`. carry_audit at the head: 1 routed, 0 unrouted.

- CI: classify (`merge_train.py classify <head> --pr 4229`) printed `WAIT 154661aa3c87ee37673a2d43f55bc8a2974516f8 pending: gate red: none` on every poll from 23:23Z to 23:42Z and later. At about 23:50Z the queued checks were `gate`, `arch-score`, `budget-raise-gate` and `tests / closures`. `tests / nightly-status` concluded failure, but it is not in `merge_train.py owed-reds`, so it is neither answered nor a block. This head predates the hotfix #4230 merge (main, 23:12Z, 41b8feb2ae): `tests/closure.py` at the head does not name verify_eight.py. If `tests / closures` records `tests/entities.py` at this head, it may go red on the inherited UNDER-SCOPED. The body's `## Red checks` already answers that, and the relay refuses this verdict over any red.

## Findings

- Not re-derived: some of the RCA's figures were not re-derived under any stated enumerator. These are the count of 31 `INERT_EXCEPT` entries "whose comments cite a CI red", with 13 since 2026-11-01 and 4 in December. My own comment-adjacency count over the 188 `INERT_EXCEPT` entries at 513331e0b9 gave 21 mentioning "CI" and 10 mentioning "red" or a job id, which is a different definition. Also not re-derived: 20 red jobs on 17 PRs, 1147 runner-min, 13.6 ms. These figures are in an analysis document that the body's `## Figures: none` does not cover, so they are paperwork, not a block. Carry: dismissed: paperwork note under C5, the figures are the RCA's own estimates for round-end triage and gate no code
- Note: rca-unlinked: the I2 row in `dev/audit/config/bugclasses.json` does not yet cite this analysis in `rca`. The document states that is the roster's and round-end triage's job. Carry: dismissed: the document itself routes it to round-end triage (section 5)
