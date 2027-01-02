INCOMPLETE

Live review of R13-HOT-WATER-STEP, read to cd167986daed0d011caefd232d02987f65492a4b (01:37Z). Base of the group: 939b6b887c7. No verdict: at 01:43Z the fixer's RESULT.md has no `Fix done`. No blocking finding is open and none is unsent. Times and how each was closed: FOUND.tsv. Probes: probes/.

Findings
- F1, blocking, closed: `settle` left charges the pump no longer starts. 59 of 1,633 plans at f9d019d902f, 0 of 1,633 at ec1084575a6, no cycle lost.
- F2, F3, F4, notes (harness, docs, comments), closed at ec1084575a6.
- F5, note (tests): ten lines of the group no check held. The code lines are closed; the last two (`free[k]` where heat is added, the step length in zone_physics.py) are killed at cd167986dae by my own run. Open: two ledger rows of optimizer.py `_published_walk` (BOOLOP and GUARD_OFF, 147443ff) are dropped although their line stands.

The issues, 939b6b887c7 -> f7668c0a800, one server for both. From there to cd167986dae the production code changes by two loops written as ranges and a 1e-6 margin: read whole, and 8 of 8 mixed houses plan the same to the bit.
- #5115, the objective's buffer against the published walk: 2.7951 -> 0.0000 K. Mixed tanks in houses of two to four zone groups: up to 9.36 -> 0.00 K.
- #5327: 1.2489 -> 0.1082, 0.2118 -> 0.1249, 0.2771 -> -0.0263 SEK a day.
- #5330: 3.6375 -> 0.0900 SEK over 6 cells.
- #5333: 5.0823 -> 1.6609 SEK a day over 29 cells; needless charging steps 91 -> 0; cells with a miss 7 -> 7.
- #5437, tank steps walked by the least-run stage: 9,400 -> 5,496, 29,676 -> 16,850, 13,160 -> 10,144. The last pass adds 1,576, 3,493, 2,736; the builds take 67 -> 70, 202 -> 221, 65 -> 85 ms.

The kinds of house
- Mixed combi, 24 random plans under the pump's own start condition: the tap misses more in 1 (12.18 -> 12.30 K h), less in 10; cycles 3 -> 3; hottest 60.00 C at both.
- Mixed combi, 12 houses in closed loop for 36 h, other taps than planned: hot water short 7.55 -> 7.56 K h on average, cycles at the same hours, nothing over the limit, paid 67.07 -> 67.15 SEK, rooms under 20.5 C 40.2 -> 40.8 K h (higher in 7, lower in 3, most +4.0). The base against itself, started 0.01 K warmer or colder, moves -1.0 to +3.6 K h and -0.9 to +3.8 SEK in the two houses tried. The hot water is as good as before; a small lean to cooler rooms is neither shown nor ruled out.
- Layered, tank in tank and mixed, 54 plans of the group's harness: misses more in 0, less in 10; rooms under 20.5 C +0.72 K h on average, not split by house.
- Closed loop, separate tank 2, layered 2, tank in tank 1: hot water, cycles and hottest the same.
- Disinfection due on a weak pump or behind an outlet limit, 24 plans: cycles 11 -> 11, none lost, misses more in 0, hottest 60.00 C at both. Part-load derate, 24 plans: misses more in 0, cycles 5 -> 5.
- No hot water: 12 of 12 plans the same to the bit (at ec1084575a6).
- 50 golden scenarios: 34 move, hot-water cost lower in 33 and higher in none, misses the same, objective higher in none. The bill rises in two with a lower objective: flat_prices +0.33, tariff_plus_two_zone +3.29 SEK. All movers are claimed or may drift; price_risk and capacity_curve do not move as captured.
- The raised bar of dhw|two|winter_moderate|winter_cold (0.004 -> 0.012): seven houses, objective lower in 6, higher in 1 (+0.89). That house from ten starts: lower in 6, higher in 4, mean -0.36. A start, not a worse plan; the body should name it.

Notes, not sent
- The same at the base: `hold_to_the_hour` asks the start condition of the missed hour alone and can leave charges the pump will not start (2 of 185 builds); a day's loop heals it.
- The approved design accepts cooler rooms on the coldest days for a mixed tank under a low outlet limit.
- No check seen for three mutants: two in `settle` change no plan in 165 houses; `_refused_heat` without the charge's share is an older line, tried against one suite.

Deleted by the group, and why nothing needed it
- hold_steps, the `limited` read, two arguments of shows_a_cycle: always 0; the credit keeps its own hold in legionella.py.
- _dhw_raise_fits and the suffix test: folded into the lazy stage, the same to the bit over 120 seeds.
- The fixed mid temperature, then _tank_under: the walked tank gives 0.0000 K.
- `reads` of dhw_charge_kw: no caller passed it. The fast path of tank_law in extend_dhw_temps: the same arithmetic.
- The outlet bound in the joint walk: now in dhw_charge_kw; its removal is a killed mutant.
- shortfall_price, hot_water_gaps, Requirement, owed_gaps, hot_water_breach_cost: moved unchanged. commit_charges' inner cost: now run_cost, pinned. held.log.append: now held.closing.
- No production code asks for any deleted name, 34 of the group and 215 of its predecessors. The predecessors' changes are proven in their own live reviews, both INCOMPLETE at 01:40Z.

Left: the verdict, once the head is frozen: the delta from cd167986dae, the two ledger rows, the scoped gate, the full mutation table, the closures, the stress rows, and the cause of the cooler rooms in the body and the release text.
