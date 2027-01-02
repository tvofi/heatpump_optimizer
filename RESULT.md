Fix done: 184677f31dbce576b86acf026dfabba5255db63c

# fix-r13-learner-laws

Code: `refs/heads/handoff-wip/r13-learner-laws`. Body and title: `BODY.md`, `TITLE.txt` here. Base: main at `33fe6194ce` (measured against `4989674191b5`; the two differ in one file under `tools/ci`).

**Open before the pull request: `prepr.sh` did not run.** The session's permission check refused the command that ran it with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, so it was not tried again in another form. Run on their own instead: the scoped gate, `ci_predict.py`, `policy_lint.mjs --pr-body` (0 errors; the red history was not read here), `structure.py`, `closure.py no-copies`, the mutation table. Someone with the right has to run `prepr.sh` on this head.

**Ten of the eleven findings are repaired; D7-s3-04 (#5399) is met in part.** One threshold for the start counter and the booked heat harms one kind of house or another: a pump that runs part of a cycle or under half a minimum entered too high would book no heat, or a standby not learned yet would count as starts (live review L4). What was harmless is unified; the body names the rest and does not close the issue.

The group has no `fitness` entry in the roster; its one `carry` is answered below.

## Checks at this head

- The scoped gate ran whole at `4c0dd1585a`: every script green but `doc_claims.py` (three docstring sentences over the ratchet's 40 words) and `typing_ruler.py` (one value read as Any). This head adds the repairs: those sentences, one annotation, its pin.
- Run again at this head, all green: `doc_claims.py`, `typing_ruler.py`, `entities.py` (3534 checks), `features_model.py`, `features_surface.py`, `guard_pins.py` (1248), `structure.py`, `closure.py no-copies`, `mutation_table.py --scope changed --max 0`, `ci_predict.py`.
- The revert proof (`BODY.md`, "Mutation proof") at this head: PROOF.
- The null control at `4c0dd1585a`: 0 of 9228 learned values differ from main.
- Architecture score at `4c0dd1585a`: dS +0.0007.
- No run of the lead's servers is used here; theirs was of `d9b0998dd0`.

- Documents read against the change (`fix-review.md` step 19 on main): the drift alarm, the automatic rollback, the learned maximum, the tanks' decay. `docs/how-it-works.md` is corrected here; README, `docs/`, strings, services and blueprints hold no other sentence the change makes false.
- Main has moved once more, to `054dccdb97` (policy and seat tools only). It is not merged in; `git merge-tree` finds no conflict.

## The live review

L1 to L5, L7 to L10, C1 and C2 are repaired, each with a check; the reviewers' probes were run again (tables in `BODY.md`; those of L1 to L9 before the repair of C1 and C2). C1: an hour is dark by the measured sun, or, with none measured, by the sun being down at home. The check hands the real settlement a home without a sun source at noon. C2: leaving or coming home starts the drift watch anew. L6 (a stove's decay time in `room_source.py`) is outside this change and is in the body's forward-carry. For L7 the stored top is kept until two runs draw more; the proof for a new top stays at 48 runs, since 12 mild half-hours are the evidence L5 refuses.

## What else changed after the first seat

- The drift alarm counted promises over a stove, a boost or an open window; they are left out.
- `tests/replay.py` has an arm for joined tanks. It fails with main's code and passes here.
- The daily driving score uses the same day rule as the other counts (found by listing the package's day comparisons).
- All modules read elapsed time from `drift`; `HOUSE_LOSS_MIN_DELTA` stands in `const.py` beside its siblings.
- The group's checks stand in `tests/features_model.py`, their home script by `features_freeze.py`.

## For the orchestrator

- Sibling faults named, not touched, all on main too: S1 `thermal_learning.py`, `_async_learn_house` (the house loss learner takes an unknown sun as dark; its own rule is the neighbour's, R13-SEAM-LEARN-EVIDENCE); S2 `tariff.py`, `PeakTracker` (month close); S3 `dhw_draws.py`, `DrawStats.fold` (draw count). All three are in the body's forward-carry.
- U1 (a standby at or over the entered minimum reads as running) is known limit 7; it was not followed into the booked heat.
- The roster's carry of 2 January, three points. (1) A commuter's promises: fixed here (C2). (2) Clock set back: carried, `tariff.py` to R13-HONEST-SAVING and `dhw_draws.py` to R13-SEAM-LEARN-EVIDENCE. (3) The join: the owner named for the stored leads and pending rows is R13-NUMBER-DOOR; its version stands and this branch's check must still pass. The same check of theirs will refuse the hand-written reads in `drift.py`, `DriftDays.from_dict`, if it merges first. The humidity rule, rescue record, grid fee and four goldens of that point are not in this diff: dismissed here.
- Carries to R13-SEAM-LEARN-EVIDENCE in `BODY.md`: "Known limits" 1 to 7 and the forward-carry. They are not in the roster: this seat may not push there.
- The pins were measured with one test section run alone, not with the whole script; each pin says so.
- The five small repairs merged with this branch without a conflict when tried at about 20:40Z. Only `tests/structure_budgets.json` and `tests/closures.json` are joined by the merge driver, so the gate has to run again after a merge.
- No budget is raised against main. No golden file moved (`env_drift.py --all`), so neither claim file is touched.
- The comms script's `init` stopped before its first line because the log was long; the heartbeat worked from `hb` on.
