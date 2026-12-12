Fix review: merge a3a70ea5fcffa68aebbfbd3ee74e28732168c709

bus-nonce: 5c498de9552b3d010f47e020d8d1812e
pending-ci: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / browser, tests / coverage, tests / closures

Round 2. The scope is the delta over the reviewed head 260e570ed12dd76ce9d0f8de87184ea4ee3f9d7e (the packet's `## Review scope: delta`).

## Evidence

- RESULT: `review_carry.py 260e570ed1 a3a70ea5f` prints FRESH-REVIEW. The branch's own delta is one commit, 98f82f7ee, which touches only `tests/card.mjs` and `tests/features_surface.py`. The rest of the delta is two merges: 52b44c5b1 (98f82f7e into the branch) and a3a70ea5f (main dc0facb, an automatic merge). There is no production delta, so the scope is not widened. (ev/review_carry.txt, ev/delta_98f82f7e.diff)
- RESULT: the previous block is resolved. Its class was `class-open: axis the card language unenumerated (e.g. fi, nb, da)`. At this head `tests/card.mjs` reads its languages from `Object.keys(STRINGS)`, which gives en, sv, de, fi, nb and da, with a floor of at least 6. `features_surface.py` globs `translations/*.json`, which holds da, de, en, fi, nb and sv, also with a floor of at least 6. The run's output has 48 card rows (7 error answers × 6 languages + 6 null controls), which matches the body's figure. The surface run reads `ALL 651 FEATURE CHECKS (surface) PASSED`, which also matches the body. (ev/card_head_full.txt, ev/fs_head.txt, ev/fs_catalogue_rows.txt)
- RESULT: the reviewer's mutants on the language axis, each reverted afterwards (ev/mutants.txt):
  - M1: in the card, `fi` alone shows the server's `first.error`. At the head, the fi refusal rows FAIL. With the previous round's list `["en","sv","de"]` put back, `ALL CARD CHECKS PASSED`. The control therefore shows that the delta's enumeration earns these rows.
  - M2: `nb.json` drops `exceptions.simulate_plan_no_plan`. Result: `1 of 651 FEATURE CHECKS (surface) FAILED`, on the no_plan row.
  - M3: `da` is filtered out of the card enumeration. The floor row `the refused-simulation rows run in every STRINGS language` FAILs.
- RESULT: `vacuous_probe.py --head a3a70ea5f --base dc0facbae7` prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`. (ev/vacuous_probe.txt)
- RESULT: `git diff dc0facbae7...a3a70ea5f` does not touch VERSION, manifest.json, RELEASE_NOTES.md or tests/golden/. (ev/version_check.txt)
- RESULT: `GOLDEN_MODE=drift env_drift.py --all` at the head prints `NO UNCLAIMED DRIFT: 56` and `NO STALE FIXTURE: 56`, rc=0. (ev/env_drift_full.txt)
- RESULT: `git merge-tree --write-tree origin/main a3a70ea5f` exits 0, with origin/main at dc0facbae7. The head is current with main and merges cleanly. (ev/merge_tree.txt)
- RESULT: the body's `## Head` names a3a70ea5fcffa68aebbfbd3ee74e28732168c709, which is the head that was measured.
- Mutation-ledger delta: services.py BOOLOP 81143c85 is retired and BOOLOP fb39dd91 is pinned to `tests/features_surface.py`. This follows the rewritten line `"error" in answer`. The previous round's M1 showed it killed.
- CI: `merge_train.py classify a3a70ea5f --pr 4237` printed `WAIT a3a70ea5fcffa68aebbfbd3ee74e28732168c709 pending: gate red: none` on every poll from 12:52 to 13:25 UTC (ev/classify.log). There are no reds, so none is owed an answer. Still running at return: the contexts named on the pending-ci line. ev/checks.txt holds the check-runs listing.
