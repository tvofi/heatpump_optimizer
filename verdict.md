Fix review: merge 4a90d7e9fd14d4eb89a0a6e89a530f5cc5f7d44d

pending-ci: gate

Delta reviewed: e64103d88f29936b6a38277cd098c95ca15f44a7 to this head, that is the two fixes for my block on e64103d8 (8c97453d), the merges with batch B at f452357c and 4623d0ed, and the closure and test commits between them. The rest of the change is the one I read in full there. Both blocking points are cleared.

## The two points

1. **The operation score.** The day book is folded at the spot price for both sides again. My probe (`ev/score_probe.py.txt`) runs whole days of quarter-hour intervals through the real coordinator, with a daily price wave:

| draw | no sun | 3 kW at noon, export 0.3 | 3 kW at noon, export 1.6 | 0.5 kW at noon |
|---|---|---|---|---|
| constant 1 kW | 0 | 0 | 0 | 0 |
| in the cheap half | 100 | 100 | 100 | 100 |
| in the dear half | 0 | 0 | 0 | 0 |
| only 10 to 16 | 65.3 | 65.3 | 65.3 | 65.3 |

   The grade follows when the pump ran and nothing else.
2. **The card's plan editor.** It now prices each step's total draw, the part under the surplus at the solve's export price. I ran the card's own `lane` and `price` against `pv.paid_price` over 400 random days of 24 steps, with two channels, negative import prices, and export prices of 0, 0.3, 2.5 and -0.2: worst difference 4e-15. Without a surplus the export price is not published and the editor prices at the market price as before.

## The merges

- Read through `git show --remerge-diff`. Every conflict keeps both sides, except the compressor notice, where batch B's version is taken whole, as my earlier note asked. The branch's own lines are otherwise unchanged; two calls follow a renamed variable and one comment is shorter. The second merge has no hand resolution in code.
- The dropped pin of `_accumulate_energy` named a line that the merge folded into another. Right.
- It merges without conflict with main 4230235a and with the input-boundary group at f07477bf. Against batch C at 7ead43eb it conflicts in `tests/features_plan.py` and `tests/features_surface.py`, tests only.

## Run at this head

- `tests/structure.py`: passes. The capacity law probe: 192 of 192 layouts.
- The port of the finder's `pv_settle.py`: 0 of 8 price shapes off between booked and planned cost. `dst_days.py`: nothing booked in the wrong month, no entry or window counted twice or lost. `narrative_claims.py`: solar overstated 0.00 kWh, weather told falsely 0.00 kWh.
- No comment sentence over 40 words is gained.

## Findings

- ms2-1 (note). The comments beside the claimed golden values say they were measured against two older bases. The combined cloud test decides whether the values still hold on this base. Carry: dismissed: the drift check refuses a wrong claim by itself, and it runs before the merge.

Not run here: `tools/audit/check_scopes.py` to its end, `tests/features*.py`, `tests/card.mjs`, `tests/env_drift.py`, `tests/entities.py`, the closures, the mutants, the architecture score and the full gate.
