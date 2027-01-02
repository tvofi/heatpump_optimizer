INCOMPLETE

Work goes on in the same seat. The code so far is whole and pushed; the final gate has not run on it. STATE.md says what is left.

# fix-r13-learner-laws

Code: `refs/heads/handoff-wip/r13-learner-laws`. Body and title: `BODY.md`, `TITLE.txt` here. Base: main at `4989674191b5`.

**Open before the pull request: `prepr.sh` did not run.** The session's permission check refused the command that ran it with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, so it was not tried again in another form. Run on their own instead: the scoped gate, `ci_predict.py`, `policy_lint.mjs --pr-body` (0 errors; the red history was not read here), `structure.py`, `closure.py no-copies`, the mutation table. Someone with the right has to run `prepr.sh` on this head.

**Ten of the eleven findings are repaired; D7-s3-04 (#5399) is met in part.** One threshold for the start counter and the booked heat harms one kind of house or another: a pump that runs part of a cycle or under half a minimum entered too high would book no heat, or a standby not learned yet would count as starts (live review L4). What was harmless is unified; the body names the rest and does not close the issue.

The group has no `carry` and no `fitness` entry in the roster.

## The live review

L1 to L5 and L7 to L10 are repaired, each with a check; the reviewer's probes were run again (table in `BODY.md`). L6 (a stove's decay time in `room_source.py`) is outside this change and is in the body's forward-carry. For L7 the stored top is kept until two runs draw more; the proof for a new top stays at 48 runs, since 12 mild half-hours are the evidence L5 refuses.

## What else changed after the first seat

- The drift alarm counted promises over a stove, a boost or an open window; they are left out.
- `tests/replay.py` has an arm for joined tanks. It fails with main's code and passes here.
- The daily driving score uses the same day rule as the other counts (found by listing the package's day comparisons).
- All modules read elapsed time from `drift`; `HOUSE_LOSS_MIN_DELTA` stands in `const.py` beside its siblings.
- The group's checks stand in `tests/features_model.py`, their home script by `features_freeze.py`.

## For the orchestrator

- Carries to R13-SEAM-LEARN-EVIDENCE in `BODY.md`: "Known limits" 1 to 6 and the forward-carry. They are not in the roster: this seat may not push there.
- The pins were measured with one test section run alone, not with the whole script; each pin says so.
- The five small repairs merged with this branch without a conflict when tried at about 20:40Z. Only `tests/structure_budgets.json` and `tests/closures.json` are joined by the merge driver, so the gate has to run again after a merge.
- No budget is raised against main. No golden file moved (`env_drift.py --all`), so neither claim file is touched.
- The comms script's `init` stopped before its first line because the log was long; the heartbeat worked from `hb` on.
