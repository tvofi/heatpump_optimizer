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

## Deviation (w): `R11-D12-METER-STANDBY-RESIDUAL` added (2026-12-09T03:40Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | none | `R11-D12-METER-STANDBY-RESIDUAL` (M, CORE, production, opus fixer and reviewer), files `thermal_model.py`, `running_signal.py`, `wear.py`, `draw_range.py` (`dec3d1ac4`) | Carry 0 of `R11-D12-idle-floor` (body item cef61ff5): `thermal_model.on_threshold_kw` = max(0.1, half the configured minimum), read through `running_signal.source` and `wear.compressor_running`, classes a 0.40 kW standby as running on a meter-sourced install whose minimum is at most 0.8 kW. No live group owns those readers, and the owner ruling of 2026-12-04 routes carries to live groups with no part-N re-fires, so the carry gets its own group instead of an idle-floor part 2. |
| carries | carry 0 on `R11-D12-idle-floor` | marked moved to the new group and appended there | Same ruling. |
| edges | none | `after: R11-D12-idle-floor` (the learned idle that group extends is the evidence a fix reads). Not on the critical chain. | |

## Deviation (x): `R11-D12-WOOD-MIX-PROBE-TEXT` and `R11-D3-PINS-ok-value` added; `R11-D12-wood-plant` done (2026-12-09T04:06Z)

| | Plan | Now | Reason |
|---|---|---|---|
| groups | none | `R11-D12-WOOD-MIX-PROBE-TEXT` (S, CORE, production; strings.json and the en, sv and de translations) and `R11-D3-PINS-ok-value` (S, CORE, tests only; tests/features_inputs.py) | #4147 (`R11-D12-wood-plant` Part A) merged 12-07 with its Part B carries routed to itself. The owner ruling of 2026-12-04 routes carries to live groups with no part-N re-fires. The buffer-probe descriptions (items 889297f5 and 08f6bf71, design W5) have no live owner (`R11-SEAM-product-text` is carries-open), and the `InputReading.ok_value` guard pin (review item bb5e098c) has none either (every input-seam and inputs-pin group is done). |
| carries | Part B on `R11-D12-wood-plant` | the survey pass-2 propagations, 13a438b3 and 21c7c415 go to `R11-OUTSIDE-HYBRID-SOURCE-P2` (the generic external-heat source seam); 820e3ccc goes to `R11-DOCS-SCREENSHOTS` (it absorbed `R11-DOCS-SUPPORTED-INSTALLS-LEVELS`); 889297f5 and 08f6bf71 go to `R11-D12-WOOD-MIX-PROBE-TEXT`; bb5e098c goes to `R11-D3-PINS-ok-value` | Same ruling. Each source carry is marked moved. |
| stage | `R11-D12-wood-plant` in-progress | done at e9e1124e (#4147) | No carry is left pending. |
| edges | none | no `after` edge on either new group. Neither is on the critical chain. | |

## Deviation (y): `R11-DOCS-SCREENSHOTS` split; `R11-DOCS-SCREENSHOTS-CARD` added (2026-12-09T04:25Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | one group after 19 predecessors, `R11-OUTSIDE-THERMAL-PRICE` included | `R11-DOCS-SCREENSHOTS` keeps Part 1: every image not rendered from the card bundle, the absorbed supported-installs levels pass and every carry. Its `after` list is the same without `R11-OUTSIDE-THERMAL-PRICE`. `R11-DOCS-SCREENSHOTS-CARD` (S, docs) takes Part 2: every card-bundle image (docs/img/card/**, docs/img/model/card-dhw-band-weekly.png, any readme image the card renders), `after: R11-OUTSIDE-THERMAL-PRICE, R11-DOCS-SCREENSHOTS` | The closure-slip analysis (r11/local-reports/closure-slip-20261209T0407Z.md) puts the chain at SEAM-product-text, OWNER-LANGUAGES, OUTSIDE-THERMAL-PRICE, DOCS-SCREENSHOTS, with DOCS-SCREENSHOTS a 34.5 h serial tail. Only the card-bundle images can move with THERMAL-PRICE (it edits the card and docs/dashboard-card.md), so the rest no longer wait for it. The tail after THERMAL-PRICE becomes an S group. |
| scope | the owner item of 2026-12-05 22:45Z | unchanged across the two parts; neither part drops an image, and both carry the three verdicts, the before and after pairs and the null control | Owner ruling: no gated group is descoped. |

## Deviation (z): `R11-NIGHTLY-COLD-RANK` split into P1 and P2; re-cut after a third revise (2026-12-09T17:33Z)

| | Plan | Now | Reason |
|---|---|---|---|
| group | one design for #4183's cold all-off ranking (D0-s3-02) | P1 is the minimal shape that unblocks #4183 (critical path); P2 runs after P1 merges, on the same seam, one after the other | Orchestrator ruling of 2026-12-09 on the `decision: orchestrator` point that design-verdict `1ea63b2694` routed (the P1/P2 split and P2 after P1). |
| design | revisions `3728067c71`, `d9cc2de04d`, `da1848617a` | a re-cut written fresh from origin/main, not an amendment of `da1848617a` | design-review.md, three notes at most: `1ea63b2694` is the third revise. Its two open points are the re-cut's first requirements, and one the minimal shape cannot close becomes a named carry. Findings `611e5b4786` and `451c9557a2` record closed stay closed. |
| carries | the drift carry (roster `19042bcc4c`) | kept; the re-cut instruction and this ruling appended as carries through roster_edit on `handoff/audit-r11-roster` | Carries route to live groups (owner ruling 2026-12-04). |
| edges | none | no new group; P2 is a later part of the same group, dispatched only after P1 merges and after an approving verdict quotes this ruling | Same seam, serial. |
