A standing check of the time from a finished solve to its published plan, in real Home Assistant, and the root cause of the no-plan fault that v11.1.1 repairs. It has no product change. Stacked on `fix/r12-hotfix-1111` (#4922) at d9972053b561077eed8f7bcef8b2616d7731f5b2.

**Cause.** The plan was published only when the refresh returned, so anything awaited after the solve held it: the extra price solve (since v4.0.0), and a second solve for a refresh requested during the first (since v6.7.12). **Process state (c)**: the real Home Assistant lane, the checks of #1754 and two class barriers ran and were green; each measured whether work was done, none when the plan came out. The analysis is `dev/audit/rca/R12-no-plan-held-back.md`.

**Countermeasure.** Group A17 in `tests/nightly_ha.py`, the lane that exists: the solver slowed by 6 s, a refresh requested during two solves in a row from the first solve after a restart, the price tiles on. Each finished solve is timed to the state event that shows its plan; the bound is 3 s.

## Head

f6aecade22b9b512e11079d8adbc92270d9b972a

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

## Red checks

No check run was read for this branch: it has no pull request yet.

`tools/pr/prepr.sh`, scoped (its code steps were skipped, as its log says), refuses here on state of the base alone: the structure table, seven stale ledger rows and 14 unpinned sites, which make `mutation` red. The hotfix repairs them in later commits; the same run at its 95d25817 has none of the three. `ci predict` is the cheaper detector for `mutation` and named it; nothing more is owed. This diff holds no production line, so it adds no site and no row.

At the base d9972053 five gate scripts are red, all by the hotfix's own state there; this branch adds none:

- `tests/entities.py`: the same five checks are red on the untouched base and here; the two checks this branch adds are green. `tests/class_ratchet.py`: P11 reads 20 on the untouched base too.
- `tests/features.py` stops on `SolveGate.rerun` on the untouched base too.
- `tests/features_model.py`, `tests/cycle_lane.py`, `tests/structure.py`: this diff is in none of their closures. Not re-run on the base.

Merged onto the hotfix's 631e2c4d (no conflict; none with 95d25817 either), `tests/entities.py` passes all 3358 checks, `tests/class_ratchet.py` is green, and A17 is green in real Home Assistant (0.018, 0.020, 0.015 s). The scoped gate, 38 scripts against `main`, was ended by this seat before its last ones, so `tests/stress.py` and others that this diff does not reach are not run here; every script whose closure holds a file of this diff has run: `class_ratchet`, `config_flow_steps`, `debug_collect`, `doc_claims`, `entities`, `harness_headers`.

In the seat's local runner two checks of other groups are red: `log:no_integration_traceback`, on the unchanged driver at the base too, and `hb:positive_control` on 2025.6.0, which that runner's header names. The image itself was not run: the box has no Docker daemon.

## Unpinned sites

None is of this diff. The 14 are the base's; the hotfix pins each in its ledger commit 6bead8da, after d9972053:

- `custom_components/heatpump_optimizer/coordinator.py:2697` CLAMP_DROP: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/coordinator.py:5531` RETURN_DEL: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/coordinator.py:5591` RETURN_DEL: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:145` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:146` BOOLOP: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:146` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:182` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:197` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:203` BOOLOP: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:203` RETURN_DEL: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:214` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:226` RETURN_DEL: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:232` BOOLOP: pinned by 6bead8da on `fix/r12-hotfix-1111`
- `custom_components/heatpump_optimizer/solve_gate.py:232` GUARD_OFF: pinned by 6bead8da on `fix/r12-hotfix-1111`

## Forward-carry

- An armed heat-loss experiment awaits a step in the shared process worker between a finished solve and its publication, so a card what-if may hold that plan. Read, not measured; it is written down in `dev/audit/rca/R12-no-plan-held-back.md`, class search. Carry: dismissed: an unmeasured observation is not carried

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
