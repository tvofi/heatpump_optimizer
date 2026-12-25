A standing check of the time from a finished solve to its published plan, in real Home Assistant, and the root cause of the no-plan fault that v11.1.1 repairs. It has no product change. Stacked on `fix/r12-hotfix-1111` (#4922): written on d9972053b561077eed8f7bcef8b2616d7731f5b2, then joined with that branch's 95d258172f6954be06457e459bf3642b65434a26, because the push gate refuses the older base for its stale ledger rows. "Base" below is d9972053.

**Cause.** The plan was published only when the refresh returned, so anything awaited after the solve held it: the extra price solve (since v4.0.0), and a second solve for a refresh requested during the first (since v6.7.12). **Process state (c)**: the real Home Assistant lane, the checks of #1754 and two class barriers ran and were green; each measured whether work was done, none when the plan came out. The analysis is `dev/audit/rca/R12-no-plan-held-back.md`.

**Countermeasure.** Group A17 in `tests/nightly_ha.py`, the lane that exists: the solver slowed by 6 s, a refresh requested during two solves in a row from the first solve after a restart, the price tiles on. Each finished solve is timed to the state event that shows its plan; the bound is 3 s.

## Head

e6300cdf374c673ca632c0e1c419d9ae78100651

## Mutation proof

Real Home Assistant 2026.12.3 through `tools/audit/seat/nightly_ha_local.sh`, the same driver on each tree:

| Tree | `pub:quiet` | `before_next_solve` | `before_extra_solve` | `in_time` | Finished solve to plan, s |
|---|---|---|---|---|---|
| v11.1.0 | ok | FAIL | FAIL | FAIL | never, never, 0.026 |
| base, only the re-run inside the refresh put back | ok | FAIL | ok | FAIL | never, never, 0.011 |
| base, only the extra solves put back before publication | ok | ok | FAIL | FAIL | 13.53, 7.779, 0.010 |
| base as it is | ok | ok | ok | ok | 0.013, 0.011, 0.015 |

`tests/entities.py` drives the judgement on seven orders of events in the gate.

The hotfix reviewer's harness, re-run: at v11.1.0 the first plan is out after 2 solves with one request and after 12 with a request in every solve; at the base after 1 in both.

## Null control

- `pub:quiet`, one solve with no request and no extra solve, is green on all four trees.
- `pub:exercised` is red where no request landed or no extra solve ran, so a run that skipped its subject does not pass.
- All A17 checks are green on 2025.6.0, the lane's floor version, too.

## Figures

- Standing cost: 51 s for both arms of A17 in one lane run, 47 s on the floor version. Two versions a night, no pull request waits for it.
- The cost test is in the analysis: 51 min of runner time against 55 min of repair work per 30 days, field cost not counted.

## Raise justification

This diff raises no cap. The five `loop_calls` caps that read as raised against `main` (`tests/cycle_budgets.json`: winter/1z/space 8621 to 21007, winter/1z/dhw 8716 to 21343, winter/2z/dhw 9071 to 22397, heavy_old/shoulder 8709 to 21313, winter/cycle 9071 to 22397) are the raise of #4922, on which this branch is stacked. It is justified and decided there, not here, and this section asks for no approval of it. This branch merges after #4922, and then the five are no longer in its diff.

Payments tried: none by this seat, which has no product change to pay with. #4922 records its own: the payment that avoids the raise, one payload build per cycle, is put off to `fix-r12-class-close-product-p2`.

Measured by `tools/audit/archscore/score.py --diff`: this diff over the hotfix's 95d25817 is dS +0.0000 NULL. The figure below is the whole stack against `main`, all of it the hotfix's (`coord_footprint` 2444 to 2455).

Architecture score: dS -0.0065 WORSENS

## Red checks

No check run was read for this branch: it has no pull request yet. The checks of #4922 itself are that pull request's; `budget-raise-gate` is red there until its raise in `tests/cycle_budgets.json` is approved, and this diff raises nothing.

What this seat ran:

- On this commit joined with the hotfix's 631e2c4d: `tests/entities.py`, all 3358 checks; `tests/class_ratchet.py`, `tests/structure.py` and `tests/harness_headers.py`, green; A17 in real Home Assistant, green (0.018, 0.020, 0.015 s). This head differs from that tree in `tests/features.py`, the hotfix's own later commit, and one row of the analysis.
- On this commit over the base: `config_flow_steps`, `debug_collect` and `doc_claims`, green. With the three above these are all scripts whose closure holds a file of this diff.
- Reds over the base, all repaired by the hotfix's later commits: `tests/features.py` (red on the untouched base too), five checks of `tests/entities.py` (the same five there), `tests/class_ratchet.py` (P11, the same there), `tests/features_model.py`, `tests/cycle_lane.py`, `tests/structure.py` and the ledger.
- Not run at this head: `tests/stress.py`, `tests/features.py` and the other scripts this diff does not reach.

In the seat's local runner two checks of other groups are red: `log:no_integration_traceback`, on the unchanged driver at the base too, and `hb:positive_control` on 2025.6.0, which that runner's header names. The image itself was not run: the box has no Docker daemon.

## Unpinned sites

none

## Forward-carry

- An armed heat-loss experiment awaits a step in the shared process worker between a finished solve and its publication, so a card what-if may hold that plan. Read, not measured; it is written down in `dev/audit/rca/R12-no-plan-held-back.md`, class search. Carry: dismissed: an unmeasured observation is not carried

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
