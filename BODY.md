The card shows a loading state instead of error text while Home Assistant starts ("Home Assistant is starting…") and while the integration computes its first plan ("Calculating the first plan…", pill "Planning…"). This builds the approved design `DESIGN.md` at 8504f3b664 (R11-OWNER-CARD-STARTUP-LOADING, verdict 00da5b38ef), shape A + E. D is out by owner ruling.

- Backend: `solve_gate.mark_first_solve_pending` adds `first_solve_pending_since` and `first_solve_pending_bound_s` (one `update_interval`) to the light first refresh's payload only. `_PlanSensorBase` passes both through on its no-plan branch. Every full cycle builds a fresh payload without them, so nothing latches.
- Card: one classifier, `startupPhase(plan)`, keyed on the space plan sensor:
  - `first_solve` needs `"no plan"` and a marker whose `since` parses and whose `|now - since| < bound_s`.
  - `ha_starting` needs a state that is absent or `restored`, while `hass.config.state` is `NOT_RUNNING` or `STARTING` (an allow-list).
  - Anything else gives `null`, which renders today's output.
  - The classifier drives the body, the pill, six first-solve dialog sites, `_signature` and one re-render timer at the bound.
  - Five `startup.*` keys are added in all six tables.

## Head

Head `d8d63225d4e633bd38e489d270d1dc0f801f5870` repairs the stalled head `d714c8b7be`: `tests / closures` was red because the closures for `tests/card.mjs` and `tests/manual_plan.py` were stale and the autofix bot could not merge. origin/main was merged (clean), then `./tests/derive_closures.sh --single tests/card.mjs` and `--single tests/manual_plan.py` re-derived exactly those two, then `tests/entities.py` (prepr predicted UNDER-SCOPED once `objective.json` left inert_reads); no full derive. `tests/card.mjs` now runs `tools/audit/enumerate.py d12-cells`, which reads `dev/audit/config/objective.json`; `dev/audit/` is INERT by prefix and the merge refused the pair, so that file is added to `INERT_EXCEPT` in `tests/closure.py` (same route as `scopes.json`). Only `tests/closure.py` and `tests/closures.json` change; no code, budget or golden touched. `python3 tests/closure.py selftest` passes.

## Mutation proof

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6106 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff 99d5cea938...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:6106 LINE_REVERT' --cmd 'python3 tests/manual_plan.py'`). Reverting the light branch to `return payload` fails 4 marker checks in `test_first_solve_marker`: both keys present, bound equals `update_interval`, `since` aware, survives JSON.
- `coordinator.py:6106 RETURN_DEL`: killed by `tests/manual_plan.py`, run with `mutant_run --probe`. The ledger re-pins it at `RETURN_DEL.14d4d0b1` (`mutation_table.py --pin-killed --base origin/main`, exit 0).
- Card hand mutants, each run with `node tests/card.mjs`:
  - `startupPhase` returning `null`: 30 FAILs, including every positive phase-1 and phase-3 fixture, every dialog site, (g), (h) and every D12 row.
  - The allow-list widened to `core && core !== "RUNNING"`: 5 FAILs, all fixture (b).
  - The `|now - since| < bound` test dropped: 5 FAILs, fixture (e) past and future, and (h).
  - CARD was restored byte-identical (`cmp`).
- EG-B3 null control: deleting the `first_solve_pending_bound_s` key from `mark_first_solve_pending` gives `FAIL EG-B3 ... declared-not-published=['first_solve_pending_bound_s']` (`tests/entities.py`).
- Not run by hand: N5's "marker added to the full cycle". `test_first_solve_marker`'s full-cycle check asserts both keys absent from a full `_async_update_data` payload.

## Null control

- At the base, the light refresh payload carries no marker, and the card renders `errors.no_plan_data` with both `diagnose` lines and the crit `fallback` pill.
- On the head, fixtures (a)-(h) of DESIGN §3 and the unconfigured-keys control (no marker, RUNNING) assert today's exact strings and no `startup.*` text, on body, pill and every dialog page (`tests/card.mjs` startup block).
- `_EMPTY_PLAN_ATTRS` and `_POPULATED_PLAN_ATTRS` are unchanged and still pass. A third set adds only the two keys (`tests/entities.py`).
- `node tests/card_drift.mjs` reads "identical in all 50 states", and no golden moved. No claim file is touched.

## Figures

- `python3 tests/structure.py --record` at the first commit: `class_excess_loc` 16547 -> 16543, `max_class_loc` 7468 -> 7464, `module_excess_loc` 21600 -> 21596. No row rose and no budget was raised. `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `dS +0.0006 IMPROVES`, `coord_footprint 2493 -> 2492`. The first card cut read `card_clone_copies 100->101` and `card_rule_copies 67->68` (WORSENS). It was paid by `startupText` and by dropping `bound > 0`, which the window test implies; `archscore.metrics.card.measure` now reads 100/67.
- `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/manual_plan.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none.
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: ALL 151 PASSED. `tests/entities.py`: ALL 3137 PASSED. `tests/doc_claims.py`: 473 PASSED. `tests/features_surface.py`: 803 PASSED. `node tests/card.mjs`: ALL CARD CHECKS PASSED. `node tests/card_browser.mjs`: ALL BROWSER CHECKS PASSED.
- D12: the `tests/card.mjs` loop runs `python3 tools/audit/enumerate.py d12-cells` (230 lines at the base) and maps every printed axis to a DESIGN §4 row: an explicit table for the named axes, and `*_ENTITY`/`*_ENTITIES` to the catch-all. An unmapped axis or an unparseable line FAILs. Each row runs a phase-3 fixture.

Instrument edits, each with its control:
- `tests/doc_claims.py`: the card-option scanner regex `\bconfig\.(name)` matched `hass.config.state` as a card option. It is now `(?<!hass\.)\bconfig\.(name)`. On a synthetic string the old regex finds `state` and the new one does not, and `this.config.<opt>` is still found.
- `tests/entities.py` EG-B3: adds `solve_gate.mark_first_solve_pending` as a producer root and `payload` (its spread of `_build_data_dict`'s dict) to `_egb3_inline`, as `data` already is. Any root spreading a bare `payload` is now treated as a passthrough; today that root is only this one.
- `tests/features_surface.py` D1-s3-06: the exact-dict check on the light payload becomes `.get("recovered") is True`, because the marker keys now ride along. It still fails on the `"update_failed"` outcome.

## Red checks

- `tests / closures`: red at `d714c8b7be` because the closures for `tests/card.mjs` and `tests/manual_plan.py` were stale (this PR's diff added a `tools/audit/enumerate.py d12-cells` call to `tests/card.mjs`, reaching `objective.json`), and the autofix bot's merge failed. Repaired in this head by `--single` re-derives of `tests/card.mjs`, `tests/manual_plan.py` and `tests/entities.py` plus the `INERT_EXCEPT` entry; prepr's ci_predict now predicts no red. The cheaper detector is `tools/pr/ci_predict.py`, which runs inside `prepr.sh` at a standing cost of about 40 s and named the `tests/entities.py` arm before push.

## Unpinned sites

none

## Forward-carry

- N1 (DESIGN §7): capture the space plan sensor's state object on the owner's install during start-up and record P1 or P2. A cloud seat has no access to that install. The card handles both P1 (`restored`) and P2 (`no plan` with the marker), each pinned by fixtures. Carry: dismissed: an owner-install capture no seat can run; the card renders both outcomes, each pinned by fixture, so neither outcome changes the build
- Docs: `docs/dashboard-card.md` gains the Planning pill row, a start-up paragraph and the advisor waiting text. The docs-verify group reads them after merge. Carry: dismissed: the design (§6) already routes docs-verify after this group

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

