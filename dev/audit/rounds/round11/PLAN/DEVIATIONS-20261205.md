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
