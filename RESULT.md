test-only

Main (5f85c2f1) neither loses nor invents heat with a hybrid source or a direct slab. Nothing in the product needs repair before v12.0.0 on this account.
Two things do need action:

1. `tests/features_model.py` was damaged by merge 78d4d388f6 (PR #5026). It crashes at line 14588, so later checks never run. Batch R + Combi does **not** cure that: its own copy crashes on the same missing name.
2. Batch R + Combi puts back the older valve curve for a direct slab, which holds the house under its target. Main has the corrected one. Merging Combi as it stands undoes the correction, and its test passes because it asserts the older law.

## 1. Every failing check at main (full run, rc=1)

| check | kind | turned red by | right physically? |
|---|---|---|---|
| hybrid source: a hold under the curve ... a 2 l tank's draw is bounded | older test text; product unchanged | 78d4d388f6 | no, see balance B |
| hybrid source, single-zone step: with the tank at the return ... | older test text; product unchanged | 78d4d388f6 | no, see balance A |
| the census drives exactly the readers the AST enumerates | the merge dropped two driver rows; both functions exist | 78d4d388f6 | not physics |
| the probe-following readers are the AST's readers of buffer_room_temp | the merge dropped the `_batch_two_zone_direct` row | 78d4d388f6 | not physics |
| a direct slab sums the floors' losses, with no radiator share | **product changed on purpose**, test not updated | 78d4d388f6, carrying 01808f99c1 and dac174ec4e | no, see balance C |
| no function outside the named few reads the one slab | the merge shortened the list of names | 78d4d388f6 | not physics |
| NameError `_oy_ev` at line 14588 (crash) | the merge restored text using a name nothing imports | 78d4d388f6 | not physics |

"Turned red by" is the first-parent commit where the text or the law differs from its parent 2ac50c3b08. v11.3.4 passes the whole file (rc=0). v11.3.5 fails two other checks (the memo of a run under the law, and `work.py` `_day_refusal` in the one-slab list); main passes the first and does not name `work.py` in the second.

Not visible as failures: main's file also has two `sys.exit` lines before its last one (14972 and 15068), so the checks behind them would not run even without the crash. The first was there in v11.3.4. Behind it, main calls `_thermal_learning_payload`, which the coordinator no longer has.

## 2. The balances

**A. Single zone, hybrid source.** Curve 28.59 C over a 22 C slab, spread 5 K of 15 K, tank at the return (26.39 C), pump 3 kW, step 0.25 h.
The check wants the tank to give nothing for the whole step. That holds only at its first instant: 3 kW warms the tank, the warmed tank then carries part of the load, and the source gives less.

| kW | main | own integration of the tank, 200 000 steps |
|---|---|---|
| emitters | 7.683333 | 7.683333 |
| source | 6.586856 | 6.586858 |
| from the tank | 1.096478 | 1.096475 |
| kept by the tank | 1.871826 | |

3 (pump) + 6.586856 (source) - 7.683333 (emitters) - 0.031697 (tank loss) - 1.871826 (kept) = 0, to 1e-15 kW in the unrounded figures.
As the step shrinks the source goes to the wanted value: 7.586009 at one minute, 7.682736 at 1e-4 h.

**B. 2 l tank at 40 C, flow 30 C, rooms 25 and 20 C.** The check wants 0.1856 kW, the tank emptied to 20 C. Water comes back at 26.7 to 28.3 C, so the tank cannot fall below about 27.3 C. Main gives 0.117547 kW, the own integration 0.117547 with the tank ending at 27.33 C.

**C. Direct slab.** Steady balance of both rooms and the slab, every circuit at the curve, target 21 C, default house:

| outdoor C | v11.3.5 curve / room C | main curve / room C | Batch R + Combi curve / room C |
|---|---|---|---|
| -15 | 25.63 / 19.77 | 27.08 / 21.00 | 25.63 / 19.77 |
| -5 | 24.34 / 20.20 | 25.29 / 21.00 | 24.34 / 20.20 |
| 5 | 23.06 / 20.62 | 23.50 / 21.00 | 23.06 / 20.62 |

The older curve leaves out the slab's resistance and the free heat. This is a wrong set point, not lost heat. In all three versions a tank 5 K over the curve puts the room about 2 K higher, since the slab drinks raw tank water.

## 3. A real installation, per day

Whole-house ledger: 24 h, -5 C outside, pump 1 kW electric. Stored heat + losses - free heat - source heat must equal the pump's heat.

| installation | v11.3.4 | v11.3.5 | main |
|---|---|---|---|
| null, one zone / two zones | 58.800000 | 58.800000 | 58.800000 |
| hybrid source, one zone / two zones | 58.800000 | 58.800000 | 58.800000 |
| direct slab | 58.800000 | 58.800000 | 58.800000 |

kWh a day, the same at steps of 0.25, 0.05 and 0.01 h. Lost or invented: 0. The hybrid tracks are the same in the three versions to the five decimals printed (source 46.31267 and 32.28005 kWh). Batch R + Combi reads 58.78 to 58.83 at 0.25 h and closes on 58.800 as the step shrinks; that is this ledger's sampling of its different step, not a loss.

Does it change the plan? Hybrid: no, its law is unchanged. Direct slab: yes, slightly. One 24 h solve on main with only the curve swapped for the older one: 7 of 96 steps move, 0.58 kWh, electricity 24.061 against 24.230 kWh, cost 10.761 against 10.878, mean room 20.557 against 20.511 C. Null, two zones fed through the valve: 0 steps move.

## 4. Does Batch R + Combi (85255cf1) cure it?

- Hybrid checks: green, by changing the check back to the v11.3.4 meaning. Right to do.
- Census and probe checks: green.
- Direct slab: green by changing the **product** back. `_straight_flows` has a branch of its own for a direct slab that sums the losses. The commit holding main's correction is in its history, so its own resolution or repair replaced it. The docstring of `nzone_flow_set` still describes main's law.
- One-slab list: still red (an entry too many). Crash on `_oy_ev`: still there (line 14492), and one `sys.exit` stands before the last.

## 5. patch.diff

The product is untouched. The patch changes `tests/features_model.py` only: it restores the blocks the merge reverted, replaces the direct-slab check by balance C, uses the learner's present `payload`, and removes the two early `sys.exit` lines.
Proof: the new direct-slab check passes on main and fails on v11.3.5's product (rooms 19.01 to 20.95 C for a target of 21).
Full run of the patched file on main: all 1166 checks pass, rc=0, the checks behind the early exits included.
For Combi: drop the direct-slab branch in `_straight_flows`; not tried here.

## Limits

- The plan effect is one winter day, one price shape, one default house. The size in another house is not known.
- The ledger is of the model against itself. It says nothing of how well the model fits a house.
- The ledger drives the pump at a fixed power; combi hot water, wood tank and zone groups were not in it.
- Which commit on Combi's branch put the older curve back was not traced to a single commit.
- features.py and the other suites were not run here.
