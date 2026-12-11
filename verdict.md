Fix review: merge 52b44c5b1ec1ab11f350c5e51693a43ea33955ea

bus-nonce: 4a35fc5cf3e64c734a809472a6d02eb0
pending-ci: gate

Round 2 (delta over the reviewed head 260e570ed12dd76ce9d0f8de87184ea4ee3f9d7e; the delta is `tests/card.mjs` and `tests/features_surface.py` only, so the scope is not widened, fix-review.md step 12).

## Findings

- Residual: there is still no committed finder's harness. The round-11 D14 N-untranslated-splice probe is in no tree, and the body discloses this. Carry: dismissed: disclosed in the body's Figures; the card rows apply the finding's rule at both ends

## Notes

- Note: root-cause-unanswered: governance / env-matrix: red at this head in run 48734789518, where the job reports "MUTANTS: the entry point exited 1 on the corpus as it stands" against `baseline refs/remotes/origin/main = 13ff565`. The body's `## Red checks` does not name it. I ran `node tools/policy/policy_lint_envmatrix.mjs` locally at this head against the current main 9fcab2c, and it printed `16 declared outcome(s) held, 0 did not` (rc=0, ev/env_matrix_local.txt). The red follows the baseline, not this diff. Carry: dismissed: baseline-dependent and green against current main; the train re-proves on current main
- Note: root-cause-unanswered: tests / fast (3.14): shard 1/4 is red here (`4 of 3073 ENTITY CHECKS FAILED`). The four failures are the `tests/features.py` freeze and its three null controls. That is the inherited `tests / features` freeze the body's `## Red checks` answers (hotfix #4238), but under a different context name. Main 9fcab2c is red on `tests / fast (3.14, 2/4)` too. Carry: dismissed: inherited from main, answered in substance by the body's Red checks line naming hotfix #4238

## Evidence

- RESULT: the previous block (`class-open: axis the card language unenumerated`) is resolved. The card rows now iterate `Object.keys(STRINGS)`, which reads en,sv,de,fi,nb,da. The service rows read every `translations/*.json`, which is six catalogues. Each side guards its own enumeration with a `>= 6` check.
- RESULT: head `node tests/card.mjs` → `ALL CARD CHECKS PASSED`; `PYTHONPATH=tests/hastub python3 tests/features_surface.py` → `ALL 651 FEATURE CHECKS (surface) PASSED`. That is 650 plus the new enumeration guard. (ev/card_head.txt, ev/fs_head.txt)
- RESULT: delta mutants, each paired with a null control at the reviewed head's test (ev/mutants.txt):
  - D1: the card fix gated off in `da` only (`"error" in first && ACTIVE_LANG !== "da"`). At the head it fails 7 da rows. Under the old en/sv/de loop it passes (rc=0), so the widening is what catches it.
  - D2: the card loop put back to a literal en/sv/de list. This fails `the refused-simulation rows run in every STRINGS language`.
  - D3: `exceptions.simulate_plan_failed` removed from `nb.json`. At the head it fails 2 rows. Under the old en/sv/de tuple it passes (rc=0).
- RESULT: `vacuous_probe.py` → `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: `tests/env_drift.py --all` → `NO UNCLAIMED DRIFT: 56`, `NO STALE FIXTURE: 56` (ev/env_drift.txt). VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ are untouched across the three-dot diff (ev/version_check.txt).
- RESULT: `git merge-tree --write-tree origin/main 52b44c5b1e` → rc=0, so the head merges cleanly (ev/merge_tree.txt).
- RESULT: the review packet's carry_audit reads 3 items, 3 routed, 0 unrouted.
- CI: the packet's `gate` failure (job 149814911979) is provisional. It reads "FAIL run(s) [48734789518, 48734978548] at this head are still being judged; their gate decides". `tests / nightly-status` is red but is not in the `owed-reds` set. The body's `## Red checks` answers the inherited `tests / features` red (hotfix #4238). Classify polling is in ev/classify.log.
- CI: `merge_train.py classify ... --pr 4237` printed `WAIT ... pending: gate red: none` on every poll from 07:34 to 08:20 UTC (ev/classify.log). The review is complete, so I return with `pending-ci: gate`.
