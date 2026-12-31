Fix done: 6d1eb7ec38f99b513436f13b63d0e92009309a95
6d1eb7ec38f99b513436f13b63d0e92009309a95

refs/heads/handoff-wip/r12-last-hold-speed, on e8abc421c1. It merges into main 3e0d92eee2 without a conflict (git merge-tree).

## Decision
No plan moved. Whether tests/replay.py is under its limit again is NOT shown: only GitHub's runner can say, and I expect it close to the limit.
- This box reads high: pull request 5031's head reads 2.76 here against 2.33 to 2.35 on GitHub, so it is over 2.708 here too.
- Scaled between the two known points (5031, and this base at 3.36 here and 3.00 to 3.03 there), the fix lands at about 2.73. The limit is 2.708.
- The search is no longer what costs. With the whole hold stage switched off, the same tree still reads 3.00 to 3.07.

## Finding 1: not all of the growth is hold_to_the_hour
synthetic-dhw-only.json, solver parts timed without a profiler, three alternating rounds, in reference solves per cycle:
| tree | hold_to_the_hour | _compute_baseline_power | cpu_ratio |
|---|---|---|---|
| 5031 (4f332347cf) | none | 0.24 | 2.81 to 2.86 |
| base e8abc421c1 | 1.93 to 1.95 | 0.52 to 0.54 | 3.39 to 3.44 |
| fix | 0.39 to 0.41 | 0.52 to 0.54 | 3.10 to 3.23 |
The columns do not add up to cpu_ratio: they cover all 48 cycles, the ratio 23 of them.
What is left sits in `_compute_baseline_power`: it simulates the thermostat's baseline one step at a time through the new zone engine (4,800 calls of thermostat_demand_kw over the fixture in the profile, none at 5031). That is no hot-water code, and I did not touch it. It is the next place to save if GitHub reads over the limit.

## Finding 2: a solve under a work budget can give another plan
The meter (work.py) counts tank steps. Fewer are walked, so a shortened solve has more left for its evaluations. Budget 20000, 10 houses: 3 differ.
Control: with the hold stage uncharged in both trees, all 10 are identical, so the count is the whole cause. A full solve has no budget and is not touched. I left the count true; keeping budgeted plans to the bit would mean charging steps that are not walked.

## Parts
1. **Search.** It walks from the changed charge to the missed hour. extend_dhw_temps reads index i of power, weather, humidity, draw and the heat beside, and the temperature before; no function under it reads what an earlier step stored (read for every store law, not only measured). On the fixture the search walks 6,895 steps instead of 131,424.
   - Whole searches that cannot succeed: an hour forced off is refused before its search (966 searches instead of 1,120 over the houses).
   - Second place: a plan with room made is walked from its first changed step, not from step 0.
   - Left alone: `clamp` still walks the horizon, once per search. Starting it later is only the same if the steps before are already at the clamp's level, which I could not prove. hold_steps is untouched.
2. **Bit-identical**, final product code against e8abc421c1: 243 houses (9 store set-ups, 1 to 3 zones, price seeds 1 to 3, three variants: plain, starts priced, start condition with four hours forced off; humidity in two of them) and the 55 stress scenarios. Compared: both schedules, tank and room temperatures, costs and objective, as raw bits. The hold changed the plan in 175 of the 243.
3. **Ratchets.** structure passes, no budget raised.
4. **Pins** in features_model: steps walked per search (720 at base, at most 45 allowed, 17 at the fix), the same plan as a search that walks everything, the forced-off hour, what the search is handed, the second missed hour. Sixteen planted faults, each new line, all caught. Three pins were added or tightened because a fault first survived.
5. **Replay**, `--one`, cpu_ratio on this box:
   - synthetic-dhw-only.json: base 3.36, 3.33, 3.38; fix 3.10, 3.15, 3.12.
   - install-away.json: base 874.9, fix 872.5, so nothing gained: the search never runs there (0 searches in 86 holds). In a second pair 5031 reads 803.5 and the fix 864.0, with 3.3 % more solver work (2,406,013 to 2,486,510 units). `_compute_baseline_power` is only 7.5 s of 1,333 s there. I did not trace the rest of that growth.
6. **Whole suites**: see the table.

## Suites
| suite | result | tree |
|---|---|---|
| guard_pins, features_model | pass | 692942e36d (same product code and tests as the head) |
| features_dhw, features_plan, optimality, cycle_lane | pass | 80b0291ce2 (before the notice repair and the last pin) |
| setup_check | 396 pass | f2d7113d32 |
| env_drift --all e8abc421c1 | pass, 57 scenarios, no new claim | f2d7113d32 |
| mutation_table --scope changed --base origin/main --max 0 | pass | the head |
| replay | 2 of 234 fail, both cycle_cost | f2d7113d32 |
| entities (3498), doc_claims (493), structure | pass | the head |
The two replay failures: synthetic-dhw-only.json (cpu_ratio 3.685, loop_cpu_ratio 0.288) and install-away.json (loop_cpu_ratio 0.419 over 0.311). The box was running other jobs at the time, so these figures are too high to judge by; the ones in part 5 are the better measurement.

## The notes
- **F01 anchor**: at worker_pipe.py. That family alone: before "STALE plant, found 0 times", after "1->2 +1". The whole live run was not made.
- **README**: patch applied, doc_claims passes at the head.
- **sysid_estimator_frontier.py**: another cause, not repaired. It runs no solve and no hot water, only simulate_step, some 7.2 million times. One step takes 16.9 us at e8abc421c1 against 7.4 us at dfbf802919. 4.3 us of that is `_prepared_plant` comparing all house parameters with `==` at every step. That is the cheapest place to save.
- **Repair notice**: combi_store_direct_slab is cleared at start; the test was red before. Of all ids v11.3.5 can raise, three lost their text: this one, floor_return_implausible and return_sensor_shared. The other two were cleared already.
- **Ledger**: nine stale entries dropped, the eleven sites there now each killed in a run of `--pin-killed`. The old triage of `short[hour] <= SHORTFALL_K` said "equivalent on every input". It is not, and is pinned now.
