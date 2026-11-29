Records the root cause of the round-11 `ci-red` bottleneck class at dev/audit/rca/R11-CIRED-INHERITED.md. In that class, reviewers were dispatched onto heads whose required red came from main, not from the PR's own diff. Adds the detector dev/audit/rca/inherited_red.py and its evidence under dev/audit/rca/r11-cired-inherited/. This is a record only: no production, test, workflow, instrument or policy file changes.

- **Cause.** A pull_request run tests the head merged into main as main stood when the run was created, and `rerun-failed-jobs` keeps that merge commit. Neither `bus.sh dispatch`'s reviewable-head read (`merge_train.py classify`, card C8) nor the re-run instruments (`ci_rerun.py` RERUN, `ci_pause.py` resume) read which main the run merged. That cost 7 reviewer turns in one 4 h 55 m main red episode. Five heads were dispatched while main was red on the tests/features.py freeze. Four were re-dispatched after a re-run at 01:01Z re-tested red main `b0a4ae22`/`a59a1b0d`, although main had been green since 21:56Z.
- **Process state (c).** Every seat ran the check its contract names, and each unit reads only the head's own check runs.
- **Cost test.** One turn costs 33.3 min on average. The episode rate is 263 min per release cycle, and the long-run census lower bound is 5.7 min per cycle. The detector's standing cost is at most 5.0 min per cycle. Verdict: build both arms (record section 7).
- **Countermeasure, proposal P-R11-CIRED-INHERITED.** It goes to round-end instrument triage under the freeze.
  - Self-repair: a re-run of an `INHERITED tip=green` run becomes a merge of origin/main.
  - Narrow: C8's existing hold also holds an `INHERITED tip=red` head until its predicted unit concludes.
  - No new refusal is added.
- **Detector.** It reads INHERITED on 7 of the 9 inherited dispatches, including both of #3941's (`bae54350` at 20:05:10Z and 01:10:36Z). It reads CLEAR on the repaired head `a86080e7`, on #3940's own red, and on 20 of 20 healthy merge-verdict heads.

## Head

a11ca2b317e45844f1c76e5ea269a1f11ae2f17b (origin/main 1059c04a8b693920217315c9ca6d52fd6fc25990, 2026-11-29T02:50:13Z)

## Mutation proof

The detector's self-test (`python3 -I dev/audit/rca/inherited_red.py --self-test`, 13 checks) went to rc 1 under each of 6 predicate mutants (record section 6):
- `reproduced` returns True.
- The scope miss is ignored.
- Main reads ignore `--at`.
- In-flight head units are not counted.
- `family` keeps the matrix suffix.
- An unreadable base is skipped.

The source was restored after each and is byte-identical (`diff -q`).

## Null control

`bash dev/audit/rca/r11-cired-inherited/replay.sh . dev/audit/rca/r11-cired-inherited/null20.in` reads CLEAR on 20 of 20 merge-verdict dispatches. The record shows each narrowing is necessary:
- Without the scope read, 6 of 20 fire.
- Without reproduction, 2 of 20 fire.

An unread run, scope or log prints UNREAD (rc 2), never CLEAR.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
