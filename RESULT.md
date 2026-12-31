COMPLETE: the missed hour is served again; merge the two commits

Fix: refs/heads/handoff-wip/r12-brc-hot-water-hold at d92f3e9ba21f5904086e3e4af317632adde827cd, two commits on b4297b96ab (newest r12-brc-last-five; the settled-bend commit eba4b396f8 is in it).

## Named first: who misses more hot water than v11.3.5

- **Tank of its own: nobody**, 68 houses at three price seeds, and 8 three-zone houses at three.
- **Layered store: five houses of 172**, when v11.3.5's plan is played on the same model. v11.3.5 has no layered model of its own.

| house | price seed | v11.3.5's plan, K | now, K | before this rule, K | set point, outlet limit, C |
|---|---|---|---|---|---|
| 94 | 1 | 236.9 | 297.1 | 297.1 | 52, 50 |
| 119 | 1 | 68.8 | 79.4 | 79.4 | 48, 50 |
| 128 | 3 | 38.7 | 45.1 | 45.1 | 58, 50 |
| 170 | 1, 2, 3 | 162.0 | 178.9, 195.2, 178.9 | the same | 55, 50 |
| 214 | 1 | 68.4 | 74.1 | 91.0 | 58, 55 |
| 214 | 3 | 69.6 | 81.4 | 100.0 | 58, 55 |

The rule causes none of them. It leaves the first four as they were and makes 214 better. In 94 and 119 the need read in the solve reaches 51.2 C, over the outlet limit; in the others the set point itself is over it. No plan serves such a need whole, and the planner stops short of a better plan that exists. Older than this change, not repaired here.
Carry: brc-hot-water-hold follow-up (layered store, need over the outlet limit).

## 1. The rule

A later step may end at most SHORTFALL_K (0.05 K) further under its need than in the best plan the walk has seen, and the misses together must still shrink. One shared tolerance is right: it is the planners' own measure of a held need, and the houses it helps are of every store and one to three zones.

**Do the losses add up? No.** Each step is held against its own smallest miss so far, not against the last plan. So it ends at most 0.05 K above its miss at the start of the walk, however many charges are accepted. A pin holds this, and is red with plain SHORTFALL_K against the last plan.

## 2. Red before, green after

In features_dhw, whole solves: house 111's kind misses 8.83 K before and 0.35 K now (v11.3.5: 2.54 K); house 174's kind 57.3 K before and 37.7 K now. Two guard_pins checks are red on the old rule; a third holds the best-so-far bound. All five mutants of the changed lines are killed (three ledger entries).

## 3. Nobody worse (houses_hot.txt, houses_z3.txt)

- **Against 948da55b12:** 56 plans move (42 of 720 house and price pairs, 14 of 90 with three zones). Every one misses less, none more. House 111: 4.59 > 0.35, 2.04 > 0.28, 8.18 > 0.35 K. Serving the water costs electricity: most moved plans are dearer, a few cheaper.
- At price seeds 2 and 3 and with three zones, 948da55b12 was solved only where a call of the rule decides differently. At seed 1 all 240 were solved, and exactly the marked houses moved.
- **Against v11.3.5, tank of its own:** 1254 > 430, 1128 > 418 and 1193 > 437 K missed by price seed. Where the hot water is equal (28 to 33 houses) the batch pays 0.9 to 1.4 % more and its objective stands at -0.2 to +0.4 %. That is the batch, not this rule.
- **Against main:** price seeds 1 and 2, the same picture. Not run at seed 3.

## 4. Speed and scenarios

- All 54 scenarios, the 18 among them: plan, cost and evaluation count equal 948da55b12 (scenarios.txt).
- The largest count against main is 1.70 times (shoulder/1z/space); the limit in stress.py is 1.80. I found no limit in the tree that names seven scenarios, so that line of the order is read as this one.
- 240 houses at price seed 1: simulated steps 1.0008 times.
- Six layered-store cells and the two at 55 C: equal to 948da55b12 (cells.txt), 0 K missed; 0.10 K at 55 C.

## 5. The cold two-zone days of combi-stop-rule (loop.txt)

Four starts each. **The rule changes none of them**; every figure is the same with and without it. K.h under 42 C, mean, v11.3.5 against the batch:
- **Separate tank: noise.** 6.07 against 6.77; by start 0, +2.35, 0, +0.46. The 12.2 of the earlier start is 7.23 on this tree, as in v11.3.5.
- **Layered 0.75 against 3.11, tank in tank 0.36 against 3.02: a second cause**, more in every start, not found here. In the same days the batch leaves the rooms far less cold (K.h under 20.5: 45.4 against 12.4, 45.6 against 13.1) on 13 to 16 kWh more electricity.
Carry: combi-stop-rule (layered and tank in tank, two zones, cold).

## 6. Whole

- At the head: features_dhw 215, features_plan 689, features_model 1187, guard_pins 1098, physics_metamorphic 38, optimality 116 and comment_ratchet are green.
- env_drift --all against dfbf802919 is green with the branch's claims and with those of 3d54748ca9. No plan of a fixture moves, so no claimed figure is repaired. Run on the first commit; since then only comments, texts and tests came from the base.
- Red on the base too: structure, module_excess_loc 16696 > 16693. This change adds 0.
- Nine entries of the mutation ledger on the base name lines that are gone. The two that this change retired are renewed.
