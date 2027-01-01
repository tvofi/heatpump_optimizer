Closes #5066

The card's why-now line printed the floor the solve held as "its minimum". With the mold guard on, that floor can be the comfort target while the setting is lower, so the line pointed at the wrong setting. It now reads "..., and its minimum is 21 °C. The mold guard has raised that minimum from 19.5 °C."

- **Source.** `comfort_floor.solve_floor` returns the floor the solve holds together with a per-step record of it (`FloorRaise`): the configured floor, what set the held one, and the room lift's share. It is read from `raised_floor`'s own arrays; nothing downstream computes it again. The lift arithmetic moved there from `optimizer._comfort_bounds`, which paid for the added lines.
- **Payload.** `why_now.channels[].floor` keeps its fields and gains `configured_c` and `raised_by` (`mold_guard`, `forecast_margin`, `room_lift`, `none`), declared in `payload.WhyNowFloor` and described in `docs/dashboard-card.md`. Hot water has neither.
- **Which source is named.** The mold guard where its floor is the higher one. The margin and the lift add up, so the larger is named. A raise the ceiling clips keeps its source.
- **Card.** One sentence per source in all six card languages, only where the setting and the limit read differently. An older integration, an unknown source and a floor nothing raised keep the plain sentence.
- **Not in this change.** No plan value moves, and no golden does.

Other places that show the raised floor:

| place | disposition |
|---|---|
| repair notice "below the comfort floor" (`plan_below_comfort_floor*`, 6 texts) | repaired: it gives a shortfall against the raised floor, which a user reads against the setting. It now says the floor is the minimum temperature, or higher where the mold guard, a room below its target or the margin for forecast error has raised it; `strings.json` and six translations |
| why-now summary line ("stays above 21 °C") | closed: the sentence under it names the source |
| `comfort_floor`, `room_floor`, `later_floor` labels in the card, the Plan Narrative sensor and the narrative text | left: they give no number, and the step does hold the minimum in force |
| what-if view | left: it shows the coldest simulated temperature, not a limit |
| `floor_breach_c`, `comfort_shortfall_c` attributes | left: shortfalls with no limit beside them; the notice above is their reader's text |
| Mold Floor Breach sensor, `comfort_at_risk` event | left: the first names the mold guard, the second carries the configured floor |

## Head

`788116a2e0b95a6f8f0b361e7511e1d60c1474cc` (merge base `2c64fe34c4503cd03de6a694d60c81cb6c48ed44`).

## Mutation proof

`PROOF custom_components/heatpump_optimizer/slot_drivers.py:259 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

By hand on the card, `node tests/card.mjs`: with the added sentence not printed, `why-now: a minimum the mold guard raised names the guard and the setting it was raised from (#5066)` and `why-now: every source that raises a minimum has its sentence in every card language` go red. With the equal-reading guard removed, `why-now null: a minimum nothing raised, ...` goes red.

The new sites the mutation table draws are pinned in this branch under `tests/mutation_ledger/killed_by/`. Six pins whose lines the move removed are dropped. Two annotation-only edits in `optimizer.py` (the return types of `_comfort_bounds` and `_build_comfort_bounds`) survive a test run, as annotations do not execute.

## Null control

At the merge base the new check prints the right limits (21.0, 19.9, 20.1, 20.5) with no setting and no source. In the same check, on both solve paths, a house with the guard off, and one whose guard is under its setting, read `none`. The existing check that the plan is the same with the why-now judgement left out is green over its 23 kinds of house.

Combination matrix (one zone unless said; each row with and without hot water): guard at the target; guard off; guard under the setting; margin; lift; margin under the guard; guard under the margin; margin with a larger lift; and two zone groups with the raised group first and second, each answering with its own setting.

## Figures

- the new limits and sources, 8 cases on both solve paths and 2 zone-group houses: `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
- the record's arithmetic, 5 checks: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- 18 new sites, all killed and pinned, none left: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 --max 0`
- architecture score +0.0000, NULL: `python3 tools/audit/archscore/score.py --diff 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 HEAD`
- `module_excess_loc` down by 3, re-recorded, no budget raised: `python3 tests/structure.py`
- scoped gate (41 scripts) at 3d5815ae5f, 38 green; `tests/entities.py` (test section in the wrong seam file), `tests/doc_claims.py` (one comment too long) and `tests/structure.py` (gain not recorded) were red there and are green at b524c0a33e, with no production change between: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=2c64fe34c4503cd03de6a694d60c81cb6c48ed44 ./tests/run.sh`
- no golden moved and none is claimed: `node tests/card_drift.mjs 2c64fe34c4503cd03de6a694d60c81cb6c48ed44`
- #5063 touched the card and `tests/card.mjs` too and is on main now; this head merges with main at c2da67a40c without a conflict, so main is not merged in: `git merge-tree --write-tree HEAD c2da67a40c`

## Red checks

none in the local scoped gate. CI has not run, since no pull request is open. The red history was not read here (`skip red-history ... UNCHECKED`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
