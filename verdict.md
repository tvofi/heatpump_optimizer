Fix review: blocked 7877bed3510f36d2fdfdc2a8a36dd4e352bdc459 solve-time: a combi store's solve takes four to eight times the processor time it took before, most of it in a repeated solve that changes nothing

pending-ci: gate

Reviewed: the delta from eacf481480c9 to this head, that is the merge of 00adb22ce897, the solver repair e693d467223c, and the commit that removes nine pins. Two reviewers measured; the other one's finding is named below as his. The tank price, the held state and the merge hold. The time blocks.

## Blocking

**The solve time of a combi store.** The group's limit is twice today's time on any cell, on a machine like a Raspberry Pi.

| one solve, processor seconds | before | here |
|---|---|---|
| 12 h, 300 L, 55 C limit, ceiling 23 C, prices 0.5/1.5 (other reviewer) | 2.6 | 11.3 |
| the same at 21.5 C (other reviewer) | not measured | 12.4 |
| 21.1 C, prices 0.1/6 (other reviewer) | not measured | 18.2 |
| 23 C, no limit (other reviewer) | 1.6 | 1.9 |
| 24 h, 300 L, 55 C limit, 0 C, first and next cycle, on a loaded host (mine) | not measured | 115 and 65 |
| the author's own figures with the limit | 2 to 4.6 | 16 to 42 |
| the author's three wider houses, 24 h, no limit | 6 or 7 | 18 to 36 |

Both of my cycles ran the new arms and the cap repair, seven solves in the first and three in the second.

**Where it goes** (the other reviewer's finding, and it agrees with the code as I read it). The new arms are not the cost, about 1 s each. `_repair_throttled_buffer_caps` solves twice in each round, `solve()` and `solve(extras)`, and each starts with the ordinary space solve, which does not see the hot-water requirement. In his three cells that solve came out with the same score and the same miss in all but two of eleven solves, and the serving arm replaced it each time. It takes about 70 % of the time.

**The smallest repair I would accept**, in this order:

1. When the plan under repair came from a serving arm, a cap round solves that arm alone, from the plan just shipped, under the lowered ceilings, and skips the ordinary solve. His estimate, not measured: 11.3 to about 5 s and 18.2 to about 8 s.
2. One solve in each cap round and not two. `solve(extras)` holds every start of `solve()` and the extra ones.
3. If that is not enough, fewer than twelve rounds in `_combi_flux_exchange`: 0.3 to 0.5 s a call, 5.0 s in the 21.1 C cell.

What must hold afterwards: the 20 cells still miss no hot water, no objective rises beyond noise, and the time is given for the wider houses without the limit too, where nobody has yet split it up. Quality goes first: a cold tank is worse than a slow plan. If a cell needs the time, give the table and do not cut.

Carry: dismissed: owed in the next head of this group

## Measured, not blocking

- Finding: over a day the hot water is not always served. The body's cells are single solves from 50 C over 12 h. My 24 h house with the 55 C limit, solved every three hours from the state it reached, still shipped a priced miss in both cycles and fell 3.2 K short in the second. Whether any plan could have served it is not shown. A closed-loop measurement of four houses in eight forms of the repair is queued; its figures go to the author. Carry: dismissed: sent to the author with the measurement
- Finding: the false tank peak is not settled. A 500 L store with 200 L of potable water at -15 C, two cycles: here the plans promise 60.4 and 59.0 C, and the tank never rises above its 52.0 C start in the six hours followed. Just before the repair the same house promises 52.0 and 38.2. An older main promised 66 to 68. The body does not mention it. Carry: dismissed: the next head states what it reads, from the same measurement
- Finding: the backtest line stands at 1.033 to 1.234 against 1.0 on four processor types, by the body. I agree with leaving the limit where it is. The margin is thin and the body says why. I did not run it. Carry: dismissed: stated in the body
- Finding: this head does not hold the hot-water-legs group, which now goes first. Both add a reuse of finished descents, and only `fd_gradient.run_once` is to stay, with the descents counted. It conflicts there in `optimizer.py`. Carry: dismissed: owed by the head that joins them

## What holds

- The merge of 00adb22ce897: the tank's span electricity goes in as the first argument of `refill` and `_bought_back` and the plain heat as the second, as the last verdict asked, and both `_capped_value` readings are used.
- `rounded_hinge` equals the plain hinge at width 0. The rounded corner is in force only while starts are moved and is put back in a `finally`. The true objective ranks and judges.
- `_served_arm` starts from the entry state, competes on the score plus the priced miss, and leaves the shipped arm's state. `_combi_flux_exchange` keeps the state that belongs to the plan it takes.
- Null: three one-floor houses without hot water, 12 and 24 h, random by seed: objective and cost the same before and after.
- `tests/closure.py no-copies` passes. It merges without conflict with main 4230235afbe0.

Not run here: the houses with two floors, `tests/backtest.py`, `tests/features*.py`, `tests/physics_metamorphic.py`, `tests/optimality.py`, `tests/env_drift.py`, `tests/stress.py`, `tests/structure.py`, `tests/entities.py`, the closures, the mutants and the full gate.
