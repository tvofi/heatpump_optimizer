R11-CARRY-MACHINERY-CHECK (loop-study card L3). When a machinery check cannot read its input, it prints `unread` instead of going red, and it escalates to a fail-closed refusal on the third consecutive unread result. Product checks are untouched. The shared counting rule lives in `tools/audit/seat/unread.py`, a library that the two calling programs drive through their self-tests.

- `tests/ci_ratchet.py`: the grade leaves out a push-window run that `_walk` cannot read and prints `::warning::ci-ratchet: unread (n of 3 ...)`. This builds the owner's 11-11 ruling that the ratchet is advisory on push. The grade count is the number of newer completed push runs plus one, so the third consecutive grade over the same unreadable run refuses. `--record` still refuses at once.
- `tools/audit/seat/review_packet.py`: when the head's instrument-self-tests job is still running, the reviewer is dispatched and the packet is marked `introduced-red: pending` (PC-1113-15). The fail-closed read moves to the reviewer's bounded CI wait and to `classify --pr`'s WAIT. A head read that cannot be read is counted per pull request (`unread.tally`, kept in the clone's git directory). It is advisory on the first and second consecutive read and refuses on the third. `previous_verdict` now also finds the previous verdict on the `probe/rev-<pr>-*` refs (`verdict.md`), so a delta re-review is no longer rendered `full` (carry 4).

Carries:
- Carry 0, prelude-cancelled exclusion: already on main (`tests/ci_ratchet.py` `_cut_at_prelude`, self-test check "a run cancelled at its prelude ... (run 43602217369)"). Its owed "advisory on push" arm is built here as L3's first use.
- Carry 1 (L3): built, in the two instruments above. The figure block and self-test scope drift are not built here: neither has a process-input read that fails closed on a running or cancelled job in this diff's reach.
- Carry 2 (PC-1113-15): built (`pending`).
- Carry 3: both candidates are covered. The first one's failure path no longer exists: `merge_train.introduced_at` reads only the head's self-tests job, and reads no merge-base job (`tools/audit/seat/merge_train.py` docstring at `introduced_at`; `review_packet.py` `introduced_reading` docstring: "no merge-base job is read"). Cancelling a superseded main run therefore no longer holds a PR whose merge base is that commit. `cancel_superseded.py main` stays bounded by `MAIN_ROW_MAX = 3`. The second candidate is carry 2.
- Carry 4: built (`probe_tips`, `verdict_text`, `previous_verdict`).

## Head

`6cb92c0abbad46b3cdaf426a1237eed110c483ff` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4026.md`. The authored code head is `26dc8bf513b7815cc67cd9ab824ab1b333257d38`.

`1187cf784022caae23805b51b3c336554742c7b5` merges origin/main `5b5d86ff38` into the authored code head `26dc8bf513b7815cc67cd9ab824ab1b333257d38` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

26dc8bf513b7815cc67cd9ab824ab1b333257d38, merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc; origin/main at 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 (`git merge-tree --write-tree origin/main HEAD`: no conflict), 2026-12-02.

## Mutation proof

Each mutant was applied by hand, its self-test was run, and the file was restored:
- `tests/ci_ratchet.py` `spans = [_unread_left_out(...)]` changed to `spans = [runs[:PUSH_WINDOW]]` (the fix reverted): `python3 -I tests/ci_ratchet.py --self-test` gives 78 checks, 4 failed: "an unreadable run read by its grade 1 prints unread and grades the rest (31)", the same for grade 2, and "an unreadable run read by its grade 3 escalates" and "... grade 6 escalates" (each now refuses with the raw message, not the escalation).
- `unread.py` `count >= ESCALATE_AFTER` changed to `>`: `review_packet.py --self-test` gives 140 checks, 2 failed: "L3: the third consecutive unread introduced-red read escalates, refusing" and "unread: results 1 and 2 pass, the third escalates".
- `review_packet.py` `introduced_reading` returning `unreadable:` in place of `pending:` for a running job: 1 failed: "PC-1113-15: a job still running dispatches, the packet marked `introduced-red: pending`, never read clean".
- `review_packet.py` `verdict_text` without the `verdict.md` fallback: 2 failed: "verdict_text: a verdict ref's VERDICT.md, else a probe ref's verdict.md" and "previous_verdict reads a probe ref's verdict.md naming <rh> ...".

## Null control

- With the fix reverted, an unreadable input in the push window is red at grade 1 (first mutant above). With the fix in place, it prints unread at grades 1 and 2 and is red from grade 3.
- `ci_ratchet` self-test: "null: a record over an unreadable run still refuses at once" and "null: a window whose every run is unread still refuses (nothing graded)" both pass.
- `review_packet` self-test: "fail closed: a job-level cancelled at the head, with no unread count, refuses introduced-red" passes, and a clean read resets the count ("L3: ci_facts counts ... a read resets": counts [1, 2, 1, 0, 1]).
- Carry 4: the census's `verdict_ref_found` arm (the newest head each `verdict/<pr>` tip names) must be found by both copies; see Figures.

## Figures

- `python3 -I tests/ci_ratchet.py --self-test` at the head: 78 checks, 0 failed.
- `python3 -I tools/audit/seat/review_packet.py --self-test` at the head: 140 checks, 0 failed.
- `python3 -I dev/audit/harnesses/probe_verdict_census.py --seat-dir <DIR>/tools/audit/seat --max 20` (harness sha1 78b8a398c720178e7e99bd27ea6db4b72e057b72), run on 2026-12-02 with DIR as a base checkout (95e30c6d40) and then as the head:
  - Both runs list 501 probe refs, 55 of them probe-only.
  - Over the first 20 probe-only members: the base finds 0 and misses 20, and the head finds 20 and misses 0.
  - Null control: the `verdict/<pr>` tip heads score 20 found and 0 missed at both ends.

## Red checks

- `tools/pr/prepr.sh` step `machinery ratchet`, target arm (`FAIL target nonproduction_merges 454 <= 430 + band 5`, measured by `python3 -I tools/audit/machinery_ratchet.py --measure --head origin/main` at 95e30c6d40): this refusal comes from main, not from this diff. Every non-production pull request reads it while main's window is over target, and the orchestrator states that PR #4012's re-anchor clears it. This is not a defect of this pull request, and no cheaper detector is owed.

- `tools/pr/prepr.sh` step `ci predict`, `PREDICT tests / closures SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/audit/seat/unread.py`. This was named rather than repaired (fixer.md step 5): a Linux `./tests/derive_closures.sh --single tests/entities.py` exits 0 and leaves `tests/closures.json` byte-identical, because `unread.py` sits on the inert list that `ci_predict.py --apply-inert` wrote. If CI's `tests / closures` reds on it, `closures-autofix` merges CI's own recording (ci-autofix.md). `tests / closures` is not in the `merge_train.py owed-reds` set.

## Forward-carry

none

## Friction

none

