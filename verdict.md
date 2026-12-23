Fix review: merge bd5117ce666415f8c24a7d0e7f935cf86ccf7a31

Fourth review round of this PR: the repair over `a1f7a189d9`, and the resolutions of that merge over `dd75ca236c`. No finding blocks.

Read at the handoff `dc5608aab3`, and it holds for the PR head `bd5117ce66`. `f418850148`, which merged the handoff into the PR branch, has the handoff's exact tree. `bd5117ce66` is byte-identical to git's own merge of that with main `d5d04e266d` (tree `91232bdf39`), and it is the merged tree tested below. `review_carry.py` prints FRESH-REVIEW because `f418850148` is not a merge of main; the equal trees settle it.

Scope: the head also carries the unmerged batch below it (`8eddad6c23`: #4859, #4871, #4842 and others). Those pull requests were not reviewed here.

## Earlier findings

- `verdict/4854`, block 1 (stress unmeasured): resolved. `probe/r12-stress-main-r2` measures `dd75ca236c` against main over six runs, three per tree, and reads HOST on both graded rows: sweep median 65.42 inside main's 65.33 to 65.95, shoulder/tariff+pv+cycle 294.1 inside 286.3 to 296.3. All six runs passed. It is not a reading of `dc5608aab3`. It is six runs where that dispatch asked for 12 paired runs, and the shoulder row is above main in all three pairs.
- `verdict/4854`, its finding on `review_packet.py render`: not in this diff, still open. Carry: dismissed: an instrument matter already reported to the orchestrator
- `probe/pre-4854-a1f7a189`, block 1 (`product_reads.py --self-test`): resolved. 87 arms pass at the head and on the merged tree. With the two module names removed it fails.
- `probe/pre-4854-a1f7a189`, block 2 (class ratchet): resolved. On the merged tree `P11` reads 19 of 19 and `N-swallowed-failure` 54 of 54, and `class_ratchet.py` exits 0 with every class at its record. At the head alone `N-swallowed-failure` reads 56, main's own count before #4874, as the body states.

## Findings, none blocking

- Note: instrument: the `P11` counter does not see a record made inside a called method. A false record planted in `_actuate_plan` reads 20 written inline and 19 written as a one-line method (`ev/p11_plant.log`). This diff's own drop from 20 to 19 has that shape. I do not read it as gaming: `step_pending` holds the tail's own answer, two duplicate writers became one, and a new check drives an unavailable valve through it. Carry: dismissed: a gap in the class instrument, reported here to the orchestrator
- Note: test-gap: no check pins the stamp `held.step_cut = step` in `_step_writes`, a line this round reshapes. With it deleted, `features_actuation.py`, `features_plan.py` and `features.py` stay green (the one `features.py` failure is #363's `recorded_at`, because my copy had no `.git`), and the probe then re-cuts and runs the tail every minute. The three scripts gained no check on it here, so I infer the gap predates this round; I did not run the mutant at the base. Head and base behave the same: one tail and one re-cut per step when healthy, a retry each minute while a write is owed (`ev/probe_step_cut.log`). `ci_predict.py` lists no unpinned site there. Carry: dismissed: older than this diff and its behaviour is unchanged
- Note: score: the whole pull request reads dS -0.0057, WORSENS, on `coord_footprint` 2514 to 2524. This round reads +0.0006. Both match the body, which gives the reason, and no budget is raised. Carry: dismissed: disclosed in the body with its reason
- Note: root-cause-unanswered does not apply to the one red at `bd5117ce66`, `tests / mutation`: it refuses 162 added sites without a ledger row, and the body's `## Unpinned sites` lists every line it names. None is on this pull request's own diff against `8eddad6c23`. They are the batch's, and the lane stays red until those pins land. Carry: dismissed: each site belongs to the batch pull request that adds it, as the body states

## Evidence

- Merge `a1f7a189d9`: two hand-resolved conflicts. The `pump_arbiter.py` import keeps both sides' names. In `tests/entities.py` only entries for handlers no longer logging that way are gone, and `entities.py` passes.
- At the head, all passing: `features.py` 6487, `entities.py` 3272, `features_model.py` 411, `features_plan.py` 373, `features_actuation.py` 225, `features_cycle.py` 9, `dst_checks.py` 161, `structure.py`, the freeze check and the claims check. `suites_head.txt` shows `dst_checks.py` at rc=1: I first ran it without the `HASTUB_TZ` it needs. Run as `features.py` runs it, it passes at the head and raises the stated `AttributeError` at `a1f7a189d9`.
- On the merged tree, all passing: `features_model.py`, `features_actuation.py`, `dst_checks.py`, `structure.py`, `class_ratchet.py`, the `product_reads.py` self-test and the claims check.
- Reviewer's mutants, each on a copy of the head: 7 of 8 killed by the script tried, and the inert edit stays green. The survivor is the test-gap note.
- The first reviewer's drop-out probe, unmodified: both kinds answer [False, True] and send once at the next boundary. Both nulls answer [True] and send 0.
- `ci_predict.py --only mutation` against `8eddad6c23` predicts nothing. The two deleted ledger rows name lines that no longer exist.
- `VERSION`, the manifest, the notes, `tests/golden`, `dev`, `.github`, `tests/closures.json` and `tests/structure_budgets.json` are untouched by this round.
- Not run here: the stress sweep, the golden drift run, the finders' harnesses, `arch_score.py` and the mutation table. CI at `bd5117ce66`, read 2026-12-23T16:29Z: 11 checks succeeded, 8 skipped, 1 failed (above), 22 not concluded (`ev/ci_checks.tsv`). Pending-ci: `gate`.
