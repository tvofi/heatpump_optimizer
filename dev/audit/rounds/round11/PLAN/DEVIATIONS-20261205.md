# Deviations from the plan, 2026-12-05

Recorded under `orchestrator.md` section 2b. The plan, its revision 7 and the earlier
deviation files stand for everything not named here. Every roster edit below went through
the roster-drain queue (`roster_queue.py`), landing on `handoff/audit-r11-roster`.

## Deviation (q): `R11-DOCS-SUPPORTED-INSTALLS` hard edges cut to three (2026-12-05T22:12Z)

| | Plan | Now | Reason |
|---|---|---|---|
| `after` edges | eleven: ten `R11-D12-*` groups and `R11-OWNER-WOOD-COST-SAVING` | three: `R11-D12-tank-ambient`, `R11-D12-tank-ambient-entity`, `R11-OWNER-WOOD-COST-SAVING` | Owner ruling 2026-12-05: "go with your recommendation, but fold in the four options later". Hard edges only to the tank-ambient group (#4113), the tank-ambient-entity group and the wood-cost-saving group. Landed in `a371076135`. |

## Deviation (r): `R11-DOCS-SUPPORTED-INSTALLS-LEVELS` added (2026-12-05T22:12Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | none | `R11-DOCS-SUPPORTED-INSTALLS-LEVELS` (M, DOCS), `after` the ten `R11-D12-*` groups the parent held plus `R11-DOCS-SUPPORTED-INSTALLS`, the parent's files | Same owner ruling: the four objective.json levels (DHW-enabled, wood furnace, cooling circuit, room list) are folded into the generated table later, in a round-end regeneration pass. Landed in `a371076135`. |

## Deviation (s): `R11-MUTPIN-*` groups added (2026-12-05)

| | Plan | Now | Reason |
|---|---|---|---|
| groups | none | `R11-MUTPIN-climate` (appended 21:36Z, `3b44b96e87`), `R11-MUTPIN-binary-sensor` (22:05Z, `5a158dd713`), `R11-MUTPIN-pump-arbiter` (22:28Z, `4b178e4486`) | Owner order "Start 1-3", 2026-12-05, mandate 6893738184: per-module mutation test debt, each group writing only the rows of its own module in the shared ledger directories. The binary-sensor brief's three survivor citations were re-anchored at 22:34Z (`4d790c80a5`) so the group lints: line and meaning unchanged, a source token added. |

## Deviation (t): carries of two merged instrument groups re-routed, groups closed (2026-12-05T23:01Z)

| | Plan | Now | Reason |
|---|---|---|---|
| `R11-CARRY-BEAT-RECORD` (#4079) | `carries-open` with 16 carries | `done`; its carries marked moved to `R11-CLOSEOUT-CLEANUP`, implemented or dismissed (`82aba0249b`) | Owner ruling 2026-12-04: carries always go to live groups. Five of the carries the roster seat appended were copies of carries the discharge seat had already marked implemented, dismissed or moved elsewhere; those copies (three on `R11-CLOSEOUT-CLEANUP`, five on `R11-INSTR-head-readiness-P4`) were dropped again in `e57e28bca4` (23:08Z). |
| `R11-INSTR-head-readiness-P3` (#4107) | `carries-open` with 6 carries | `done`, every carry marked (`82aba0249b`) | Same ruling. |

## Deviation (u): `R11-DOCS-SCREENSHOTS` added and `R11-CHURN-GUARD` files changed (2026-12-05T23:01Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | none | `R11-DOCS-SCREENSHOTS` (M, DOCS), after the eleven open groups that touch the card bundle, the config flow, the strings or the translations, in parallel with `R11-DOCS-SUPPORTED-INSTALLS` and its levels group (`82aba0249b`) | Owner item 2026-12-05 22:45Z: every png that shows the card or the config flow is verified against the latest version and updated when superseded, late in the round. |
| `R11-CHURN-GUARD` `files` | beat_jobs.py, beatd.jobs.json, INSTRUMENTS.md, cloud_relay.sh, tests/closure.py | beat_jobs.py, beatd.jobs.json, INSTRUMENTS.md, owed_unactioned.py, governance.yml, selftest_closures.json (`82aba0249b`) | Orchestrator ruling on the routed decision after design approval at `f47e3a54ccb5fc057f1b608120266bb782dccf23`, design section 8. |
