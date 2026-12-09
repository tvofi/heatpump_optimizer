# Deviations from the plan, 2026-12-09

Recorded under `orchestrator.md` section 2b. The plan, its revision 7 and the earlier
deviation files stand for everything not named here. Every roster edit below went through
the roster-drain queue (`roster_queue.py`), landing on `handoff/audit-r11-roster`.

## Deviation (v): `R11-D0-SOLVER-BASINS` added (2026-12-09T02:19Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | none | `R11-D0-SOLVER-BASINS` (M, CORE, production, opus fixer and reviewer), files `optimizer.py`, `tests/optimality.py`, `tests/features.py` (`8019affc92`) | `R11-REINTAKE-dhw-seeds` (#4174) closes at five starts, the set on main (orchestrator decision 2026-12-09T00:40Z, mandate 6893738184). Its fixer handed off three solver residuals that no live group owns: D0-s1-01 open at main (winter_typical +0.758088, winter_moderate +0.230915), the flat-fee null control's lower-objective fee basin, latent at main's set, and the `warm` and coordinator non-monotone residuals measured on the B seed set. `R11-MUTPIN-optimizer` writes only mutation-ledger rows, and `R11-D12-clamped-floor` owns clamped-install residuals, so neither is the owner. |
| carries | none | the three #4174 items appended as its carries (`f6e2cf3d50`); the fourth #4174 item, the reading of the five-start ruling, is dismissed as answered | Carries route to live groups (owner ruling 2026-12-04). |
| edges | none | no `after` edge. #4174's production files are byte-identical to its merge base, so the two groups share no written hot file; the census uses the sweep harness #4174 lands, so the fixer reads it from `handoff/r11-reintake-dhw-seeds-4174-d09` until #4174 merges. Not on the critical chain. | A sixth start costs about 2x per replay solve (cpu_ratio 1178 against the 589.7 budget), so any fix needs a cheaper descent per added seed or a ruled raise first; that precondition is in the group's brief. |
