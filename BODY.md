R11-OUTSIDE-HYBRID-SOURCE-P3, part 3a of #4001: the hybrid second heat source's state, its two switches, their store and the three learning-freeze rows. Thanks to @Markus8510 for the request and the detailed description of the boiler setup in #4001.

Group R11-OUTSIDE-HYBRID-SOURCE-P3, the split the orchestrator adopted on 2026-12-11 (BLOCKED.md at aa5ed1231a): P3a (this PR) is state and freeze; P3B (options, D7 refusals, entity reads, interval replay, docs) and P3C (surface) follow. Nothing here is reachable in production: no option offers `hybrid_source_enabled` before P3B, so every check drives the mode by constructed config. Approved design 558aa60aa6, sections 3, 4 and 4a.

- `hybrid_source.py` (new, pure, no Home Assistant import): `HybridFlags` (enabled `True`, manual `False` by default), the per-coordinator `WeakKeyDictionary` side table (`flags_of`, `adopt`, `changed`), the stored record (`payload`, `flags_from`: a missing, non-bool or non-mapping field reads as its default), `availability_reason` (flag AND entity: disabled, manual, cooling, then unmapped = always available, stale, unknown, off) and `freeze_fields`, which fills the `learning_freeze.Facts` fields from the flags and the availability reading, and none with the mode unconfigured.
- `boost.py`: `set_hybrid_source` persists the flags through `store.save_held` beside the session's other held switches, after waiting for `session_restored`; `restore_session` adopts them through `store.load_mapping`. A toggle made while the restore is pending is not overwritten by it (the restore-race check). An unconfigured mode writes and restores nothing.
- `store.DOMAINS["hybrid_source"]`: two flags. `coordinator.async_set_hybrid_source` is the one writer (seam_map `core`); `_freeze_facts` passes the hybrid fields.
- `learning_freeze._ADDITIVE`: `hybrid_source` (ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, METERED_SPACE_HEAT), `hybrid_store_charge` (PLANT), `hybrid_owns_dhw` (TANK_DRAW), ranked after away and away recovery, before the unplanned-charge evidence; CEILING and DELIVERED_RATIO are listed by no hybrid row.
- `switch.py`: "Second Heat Source" and "Second Heat Source Manual Control", created only with the mode configured; strings in `strings.json` and en, sv, de, fi, nb, da; icons in `icons.json` (`mdi:gas-burner`, `mdi:hand-back-right`). README's removal section lists the thirteenth store file, written only with the mode configured.

Design 558aa60aa6 section 6, built as decided under mandate 6893738184 at 2026-12-09T11:15:25Z and **pending owner confirmation**, reversible before this merges: (1) D8 as written: every space-side kind, COMFORT and OCCUPANCY included, idles while manual is on or the availability is unknown or stale (the delivering arm is P3B's, from the interval replay); (2) "turn off the boiler automation" is read as suspending the mode: manual sets the space row and nothing actuates a boiler.

`hybrid_store_charge` stays `False` in this part: its fact is the modelled source charge into a store, which only P3B's interval replay computes. The row and its kind are pinned here; the fact's wiring is P3B's.

Alternatives not taken: the flags on the coordinator as attributes (`coordinator.py` would own another concern; the side-table idiom is `boost.py`'s); a store of its own module with its own restore spawn (a second restore path racing the session's, where the session restore already serialises the held switches); reading the availability entity here (the entity read is P3B's, with its `InputReader` slot; until then a mapped entity with no reading is `unknown`, which fails closed).

## Head

`48ffc6d45fc9430dca6d40deeb9d299989c41f08` merges origin/main `dc0facbae7` (#4148: `optimizer.py`, `tests/features_plan.py` and main's own claimed drift) into `f0c7536f88`, the head every figure below was measured at (2026-12-12T12:20Z, merge base `edae518476`). Git resolved it with this clone's `ledgermerge` driver on `tests/structure_budgets.json` and `tests/closures.json`, which GitHub's driverless merge reported as not merging (`body_push.sh`'s predictor: `HEAD does not merge into dc0facbae733`). At the merged head, measured 2026-12-12T12:40Z: `tools/pr/prepr.sh` (scoped) `rc=0` with `CI PREDICT: no closures, fast, governance or instrument red predicted against dc0facbae733`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/features_model.py`, `tests/features_plan.py`, `tests/env_drift.py` and `tests/finite_boundary.py` each exit 0; the claim files equal main's (`git diff origin/main HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing).

`f0c7536f885de862bd88cab71c9b2e659545bf53` measured 2026-12-12T12:20Z against origin/main `edae518476` (the merge base). It resumes the previous seat's twelve commits over `e6591256`, merges origin/main `edae518476` once (`git merge-tree --write-tree origin/main HEAD` was clean only through this clone's `ledgermerge` driver on `dev/audit/rounds/round4/D6/claims.md` and `claims.json`, which GitHub's driverless merge does not run), and adds: a blank line too many before the coordinator class with `module_excess_loc` re-recorded one down; the D12 row with the indoor key absent; `tests/finite_boundary.py`'s two seeds writing the hybrid flags; `tests/entities.py`'s README store census calling the hybrid store's factory, with the two switch icons in `icons.json`; the closure re-records; the 19 ledger pins.

## Mutation proof

Killing check: `tests/features_model.py`, its section "R11-OUTSIDE-HYBRID-SOURCE-P3 part 3a". `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, 23 hand mutants, one per decision the diff adds; the driver's NULL mutant survived:

- PROOF av-manual: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-cooling: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-stale: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-unmapped: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-off: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF unmodelled-stale: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF owns-dhw-available: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF ff-unconfigured: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF ff-reading-ok: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF from-default: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF changed-keep: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF row-comfort: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF row-dhw-kind: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF facts-wire: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF restore-adopt: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-guard: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-waits-restore: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-refresh: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF store-version: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-gate: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-manual-flag: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-manual-read: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF store-domain: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit

The spec (name: mutated site): av-manual, av-cooling, av-stale, av-unmapped, av-off: each guard of `availability_reason` off; unmodelled-stale: `REASON_STALE` out of `_UNMODELLED`; owns-dhw-available: the `reason is None` conjunct of `hybrid_owns_dhw`; ff-unconfigured: `freeze_fields`' unconfigured guard; ff-reading-ok: the `reading.ok` test; from-default: `flags_from`'s enabled default; changed-keep: `changed` overwriting an unset switch; row-comfort: COMFORT out of the `hybrid_source` row; row-dhw-kind: the owns-DHW row on PLANT; facts-wire: the `_freeze_facts` line; restore-adopt: the restore's adopt; set-guard: the setter's unconfigured guard; set-waits-restore: its `session_restored` wait; set-refresh: its refresh call; store-version: `HYBRID_STORE_VERSION` 2; switch-gate: switches created unconfigured; switch-manual-flag, switch-manual-read: the manual switch writing or reading `enabled`; store-domain: the `store.DOMAINS` entry deleted, run with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'` (it survives `tests/features_model.py`).

`python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/features_model.py,tests/finite_boundary.py`: `PIN KILLED: 19 pinned, 0 left unpinned` (null `boost.py:56 NULL_COMMENT` survived both drivers); `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` then prints `507 unpinned site(s) of 9195 candidate sites, 507 at the ratchet base edae518476`. Before the two `--single` closure re-records the same pin run read `3 new unpinned site(s)` and `no recorded closure reaches custom_components/heatpump_optimizer/hybrid_source.py` for each `hybrid_source.py` site.

Fail first: `tests/features_model.py` at the head run against the merge base's production (`git show HEAD:tests/features_model.py` into a base checkout) stops at `ImportError: cannot import name 'hybrid_source'`; the section cannot run without the module.

## Null control

- Mode unconfigured: `_freeze_facts` equals the base's field for field with every hybrid field `False` even with both flags set off their defaults; no switch is created; `set_hybrid_source` writes no store file and `restore_session` creates none (checks "mode unconfigured: the coordinator's freeze facts…", "the two hybrid switches exist only with the mode configured…", "the flags persist across a restart…", row "unconfigured write").
- Goldens: `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against edae518476`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. `python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE`. Claim files: `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing.
- The previous release's state: a store written before this part (no file) restores the defaults, which leave the freeze unchanged on an unmapped install (row "defaults, unmapped": `None`).

## D12 combination matrix

Axes this part reaches (design 558aa60aa6 section 4, rows marked 3 that P3a builds). Each row is a value in a `tests/features_model.py` check of the section above:

| axis, level | behaviour | check |
|---|---|---|
| null: mode unconfigured | facts, switch set and store byte-identical to the base | null checks above |
| switches enabled on/off × manual on/off | off: no freeze ("disabled", "disabled unmapped"); manual: space row raised; disabled wins over manual; manual over cooling; defaults `True`/`False` | availability and facts checks |
| store fresh / predating / unreadable / not a mapping / toggled / manual only | defaults field by field; toggles persist across a restart | "the flags persist across a restart" |
| availability entity absent / on / off / unknown / unusable word / stale | always / available / off, no freeze / frozen / frozen / frozen | availability and facts checks |
| climate: cooling | unavailable, reason `cooling`, no freeze row | availability and facts checks |
| CONF_INDOOR_TEMP_ENTITY present / absent | manual freezes ROOM_AIR and COMFORT on a real coordinator; with the key absent manual still freezes the space kinds | coordinator check |
| CONF_DHW_TEMP_ENTITY present × hot-water flag owner / not owner | TANK_DRAW refused only while owner and available; not owner or disabled admitted | coordinator and facts checks |
| configured key unusable | `<problem>:<key>` wins over the hybrid row (`stale:k`) | freeze-row check |
| Sample.CEILING, Sample.DELIVERED_RATIO | admitted under every flag state: no hybrid row lists either | freeze-row check, "manual, ceiling" |
| language en sv de fi nb da | both switch names in `strings.json` and the six translations | `tests/entities.py`, `tests/features_surface.py` |

Rows of the design's matrix that are P3B's or P3C's (layout and wood refusals, cost entity, interval replay and the delivering arm, `hybrid_store_charge`'s fact, control surface, PLANT under the owner flag, docs/setup.md, card, payload, sensor): not reachable in this part; each is on those groups' briefs (BLOCKED.md aa5ed1231a's split). Carry: R11-OUTSIDE-HYBRID-SOURCE-P3 (P3B, P3C split parts the dispatch names)

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 32 script(s) run, 9 scoped out`. Rule: each script `scope.run` names exits 0 with `PYTHONPATH=tests/hastub` at the head. 24 of them ran under `./tests/derive_closures.sh --scripts-from <the 24> --record-only` at the tree before the closure merge, each `exit 0` but `tests/entities.py`, whose only two FAIL lines were its closure checks (`and still covers every python file of the integration`, `the deployment-shape lane's closure is the whole tracked package`) reading the pre-merge `tests/closures.json`; after the merge `tests/entities.py` prints `ALL 3073 ENTITY CHECKS PASSED`. The other eight (arch_score, arch_score_head, deployment_shape, finite_boundary, features_model, md_tables.mjs, structure, typing_ruler) re-run at the head: each exit 0. The control: the first scope pass, at the merged tree before this seat's fixes, read `tests/entities.py` red (README census, switch icons, the two closure checks) and `tests/finite_boundary.py` red (no hybrid payload), each repaired by a commit named under `## Head`.
- `python3 tools/pr/ci_predict.py --only under-scoped`: before the 24 re-records `UNDER-SCOPED custom_components/heatpump_optimizer/hybrid_source.py: read by 24 script(s) whose closure omits it`; after: `CI PREDICT: no closures, fast, governance or instrument red predicted against edae518476f1`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/finite_boundary.py` before the seed commit: 4 FAIL lines and `KeyError: 'hybrid_source'` (the seed wrote no hybrid store); after: `ALL 135 FINITE BOUNDARY CHECKS PASSED`.
- Production size, `git diff --numstat $(git merge-base origin/main HEAD) HEAD -- custom_components | awk '{a+=$1;d+=$2} END{print a,d}'`: 267 added, 26 deleted (13 files, strings included), inside the brief's ~400.
- The finding's harness: #4001 is a feature request; `dev/audit/harnesses/r11_outside_hybrid_source.py` measures the priced arm (part 2) and reads flat here, since this part prices nothing. Its companion is the section above, red at the base (fail first) and green at the head.

## Architecture score

- `coord_footprint` 2473 -> 2486: the rise is the new feature's own state and nothing re-homed into the coordinator — the side-table accessors `hybrid_source.flags_of` (1) and `adopt` (2), the store edge `boost.set_hybrid_source` (5), `boost._hybrid_store` (1) and the restore's adopt in `boost.restore_session` (+2), the facts field in `coordinator._freeze_facts` (+1) and the delegate `async_set_hybrid_source` (+1). Measured by `tools/audit/archscore/metrics/footprint.py`'s `measure` at base and head, charged-function lists diffed. Each charged function takes the coordinator only as the key of its per-coordinator state (fixer.md step 17's side-table rule) or as the store's hass and entry; narrowing `_hybrid_store` to `(hass, entry_id)` moves one statement and departs from every sibling store helper in `boost.py`, which take the coordinator.

Architecture score: dS -0.0076 WORSENS, every rise explained above (`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `coord_footprint 2473 -> 2486`)

## Red checks

none

## Forward-carry

- Section 6 decisions (1) and (2), built here as decided under mandate 6893738184, stay pending owner confirmation and reversible before this merges; they already stand in `dev/programme/rosters/wave-r11-groups.json` (the group's carries 3 and 9, branch `handoff/audit-r11-roster`), which this PR answers and leaves unchanged. Carry: R11-OUTSIDE-HYBRID-SOURCE-P3 (items 3, 9)
- The flow-meter note's D8 re-decision for the hybrid source (`dev/programme/rosters/wave-r11-groups.json`, the group's carries 4 and 10) is built as D8 is written. Carry: R11-OUTSIDE-HYBRID-SOURCE-P3 (items 4, 10)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
