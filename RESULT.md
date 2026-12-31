Fix done: ae08b9aed9934a351fa8264578bcf7c3612053a9

# fix-r13-tank-recovery-2

Head: ae08b9aed9934a351fa8264578bcf7c3612053a9 on `handoff-wip/r13-tank-recovery-2`, on top of the reviewed 65651c194e. No pull request opened. Claim files, `VERSION` and budgets untouched.

## What changed

1. **Blocking point 1, repaired.** The reheat estimate adds the heat that the same charge puts into the store's heating part, with the model's own `charge_below_kw`. Estimate against the tank model stepped at full power, 2 kW, 200 l, share 0.7: 4.03 h against 3.15 h at 15 C outside (was 1.21), 7.24 against 6.40 at -10 C (was 2.17). It errs early, since it takes the COP at the hot end.
   - **Departure from the brief's wording:** `dhw_added_power_kw` itself is not called. It caps the heat at the outlet limit for one step, so a whole reheat passed to it reads as about an hour: with a 60 C outlet and an 8 K charging offset 1.10 h, where the stepped tank needs 3.65 h. `charge_below_kw` stands on the same share function that inverse divides by, so there is no second formula. A check kills the literal form (`literal-inverse` in `mutants.txt`).
   - The exchanger mutant that survived the review is killed.
2. **Note 2, taken.** The signal holds until the return while the stated return is unchanged. One condition, no new stored state: a restart during the reheat works it out afresh.
3. **Note 6, taken.** The sentence in `docs/how-it-works.md`.
4. **Note 5, taken as well.** The 24 h limit, a pump of no power and a COP under 1 have checks.
5. The recorded mutation pin of the guard line round 1 reworded was stale and would have turned the ledger check red; it is deleted, and the bot pins the new line.

## Starts and switchings, the review's cases where the signal dropped

| Case | Switchings: round 1 / now | Starts: main / round 1 / now | Tank at return: round 1 / now |
|---|---|---|---|
| sep_1kw_500 | 5 / 1 | 1 / 4 / 3 | 47.5 / 52.3 |
| fast_real | 3 / 1 | 2 / 3 / 3 | 54.3 / 54.2 |
| moved_later | 3 / 3 | 2 / 4 / 4 | 50.4 / 50.4 |
| very_fast | 7 / 1 | 2 / 5 / 3 | 50.3 / 54.4 |
| min_power | 3 / 1 | 1 / 3 / 1 | 52.1 / 55.6 |
| q15_1kw_500 | 7 / 1 | 1 / 4 / 1 | 48.9 / 52.4 |
| q15_fast | 3 / 1 | 1 / 3 / 2 | 54.1 / 54.0 |

`moved_later` keeps its three, because its stated return itself moves.

## Every house

Main and round 1 are the review's stored figures for the same two trees, not run again. Thirteen of those runs were repeated here and all thirteen gave the stored tank, cost and starts. "Now" was run here for all 56 houses; the nine with a share above 0 on the final form of the line. The production code has not changed since.

- **Against main:** no house stands colder than on main, except `combi_real` by 0.1 K (54.6 against 54.7), 3.4 K above its need and at a slightly lower cost: it starts half an hour earlier and coasts. So the brief's "none colder" is missed there by 0.1 K.
- **Against round 1:** the same 0.1 K in `combi_real`, `fast_real` and `q15_fast`, all far above their need. Nothing round 1 won is lost.
- **Cost follows the heat:** `uniform_flow` 7.47 against 5.14, `uniform_flow_out0` 10.57 against 7.34, `q15_1kw_500` 4.49 against 3.88.
- **Still under their need, exactly as in round 1:** `ret_now`, `ret_soon`, `ret_far`, `no_return`, `quiet` (the return is too near, too far or unknown, or a quiet window lies over it) and `night_return` (40.6 of 45 C). In `night_return` the signal is on, but the plan stops charging an hour before a return at 23. That is the plan's choice, not the estimate's, and was not traced.

| Case | Needs | Tank at return: main | round 1 | now | Room: main / now | Cost: main / round 1 / now | Starts: main / round 1 / now | Switchings: round 1 / now |
|---|---|---|---|---|---|---|---|---|
| sep_weak | 45.0 | 36.2 | 53.1 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 / 3.85 | 2 / 2 / 2 | 1 / 1 |
| sep_mid | 45.0 | 55.0 | 55.0 | 55.0 | 21.74 / 21.74 | 2.76 / 2.75 / 2.75 | 2 / 3 / 3 | 1 / 1 |
| sep_strong | 45.0 | 55.0 | 55.0 | 55.0 | 21.74 / 21.74 | 2.58 / 2.58 / 2.58 | 3 / 3 / 3 | 1 / 1 |
| sep_1kw_500 | 45.0 | 28.9 | 47.5 | 52.3 | 21.45 / 21.45 | 3.15 / 4.21 / 4.18 | 1 / 4 / 3 | 5 / 1 |
| present | 45.0 | 54.2 | 54.2 | 54.2 | 21.74 / 21.74 | 1.62 / 1.62 / 1.62 | 6 / 6 / 6 | 0 / 0 |
| warm_tank | 45.0 | 55.0 | 55.0 | 55.0 | 21.74 / 21.74 | 1.65 / 1.65 / 1.65 | 2 / 2 / 2 | 1 / 1 |
| no_dhw | None | 22.0 | 22.0 | 22.0 | 21.74 / 21.74 | 0.0 / 0.0 / 0.0 | 0 / 0 / 0 | 1 / 1 |
| slow_real | 45.0 | 32.6 | 46.7 | 46.7 | 21.74 / 21.74 | 4.04 / 4.28 / 4.28 | 2 / 3 / 3 | 1 / 1 |
| fast_real | 45.0 | 40.5 | 54.3 | 54.2 | 21.74 / 21.74 | 2.96 / 3.13 / 3.13 | 2 / 3 / 3 | 3 / 1 |
| cold_day | 45.0 | 55.0 | 55.0 | 55.0 | 15.42 / 15.42 | 27.13 / 27.13 / 27.13 | 6 / 6 / 6 | 1 / 1 |
| cold_day_weak | 45.0 | 55.0 | 55.0 | 55.0 | 17.5 / 17.5 | 20.38 / 20.38 / 20.38 | 7 / 7 / 7 | 1 / 1 |
| cool_shared | 45.0 | 55.0 | 55.0 | 55.0 | 19.75 / 19.75 | 4.45 / 4.45 / 4.45 | 4 / 4 / 4 | 1 / 1 |
| layered_small | 51.2 | 55.9 | 55.9 | 55.9 | 21.76 / 21.76 | 2.27 / 2.24 / 2.24 | 5 / 6 / 6 | 1 / 1 |
| layered_weak | 51.2 | 45.1 | 55.8 | 55.8 | 21.78 / 21.78 | 3.09 / 3.07 / 3.07 | 3 / 6 / 6 | 1 / 1 |
| uniform | 51.2 | 50.6 | 55.9 | 55.9 | 21.74 / 21.74 | 3.1 / 3.04 / 3.04 | 4 / 6 / 6 | 1 / 1 |
| tank_in_tank | 51.2 | 50.6 | 55.9 | 55.9 | 21.74 / 21.74 | 3.1 / 3.04 / 3.04 | 4 / 6 / 6 | 1 / 1 |
| unasked | 51.2 | 50.6 | 55.9 | 55.9 | 21.78 / 21.78 | 3.08 / 3.03 / 3.03 | 4 / 6 / 6 | 1 / 1 |
| layered_cold | 51.2 | 54.6 | 54.6 | 54.6 | 17.25 / 17.25 | 25.85 / 25.85 / 25.85 | 10 / 10 / 10 | 1 / 1 |
| wood_coil | 45.0 | 36.2 | 53.1 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 / 3.85 | 2 / 2 / 2 | 1 / 1 |
| two_zone | 45.0 | 36.2 | 53.1 | 53.1 | 21.58 / 21.58 | 3.59 / 3.85 / 3.85 | 2 / 2 / 2 | 1 / 1 |
| groups | 45.0 | 36.2 | 53.1 | 53.1 | 21.51 / 21.51 | 3.59 / 3.85 / 3.85 | 2 / 2 / 2 | 1 / 1 |
| ret_past | 45.0 | 36.3 | 53.1 | 53.1 | 21.91 / 21.91 | 3.2 / 3.24 / 3.24 | 2 / 4 / 4 | 1 / 1 |
| ret_now | 45.0 | 29.2 | 29.2 | 29.2 | 22.0 / 22.0 | 2.52 / 2.52 / 2.52 | 1 / 1 / 1 | 0 / 0 |
| ret_soon | 45.0 | 36.4 | 42.9 | 42.9 | 21.98 / 21.98 | 2.63 / 2.73 / 2.73 | 2 / 2 / 2 | 0 / 0 |
| ret_far | 45.0 | 21.9 | 21.9 | 21.9 | 21.91 / 21.91 | 0.0 / 0.0 / 0.0 | 0 / 0 / 0 | 0 / 0 |
| moved_earlier | 45.0 | 36.2 | 48.3 | 48.3 | 21.74 / 21.74 | 3.59 / 3.47 / 3.47 | 2 / 2 / 2 | 1 / 1 |
| moved_later | 45.0 | 36.2 | 50.4 | 50.4 | 21.65 / 21.65 | 2.92 / 3.4 / 3.4 | 2 / 4 / 4 | 3 / 3 |
| no_return | 45.0 | 21.8 | 21.8 | 21.8 | 21.74 / 21.74 | 3.21 / 3.21 / 3.21 | 1 / 1 / 1 | 0 / 0 |
| dear | 45.0 | 36.2 | 53.1 | 53.1 | 21.74 / 21.74 | 1.65 / 6.23 / 6.23 | 3 / 2 / 2 | 1 / 1 |
| dear_strong | 45.0 | 55.0 | 55.0 | 55.0 | 21.74 / 21.74 | 1.25 / 1.25 / 1.25 | 5 / 5 / 5 | 1 / 1 |
| quiet | 45.0 | 36.2 | 36.2 | 36.2 | 21.74 / 21.74 | 3.59 / 3.59 / 3.59 | 2 / 2 / 2 | 1 / 1 |
| quiet_silent | 45.0 | 40.9 | 54.9 | 54.9 | 21.74 / 21.74 | 3.64 / 3.87 / 3.87 | 3 / 2 / 2 | 1 / 1 |
| hold | 45.0 | 36.2 | 53.1 | 53.1 | 21.74 / 21.74 | 3.59 / 3.85 / 3.85 | 2 / 2 / 2 | 1 / 1 |
| hyg_due | 45.0 | 57.9 | 57.9 | 57.9 | 21.74 / 21.74 | 3.56 / 3.56 / 3.56 | 2 / 2 / 2 | 1 / 1 |
| hyg_due_strong | 45.0 | 56.8 | 56.8 | 56.8 | 21.74 / 21.74 | 2.37 / 2.37 / 2.37 | 2 / 2 / 2 | 1 / 1 |
| night_return | 45.0 | 21.8 | 40.6 | 40.6 | 21.74 / 21.74 | 0.72 / 2.37 / 2.37 | 1 / 2 / 2 | 1 / 1 |
| schedule | 45.0 | 36.2 | 53.1 | 53.1 | 21.74 / 21.74 | 3.77 / 3.65 / 3.65 | 3 / 4 / 4 | 1 / 1 |
| combi_real | 51.2 | 54.7 | 54.7 | 54.6 | 21.78 / 21.79 | 3.37 / 3.37 / 3.34 | 5 / 5 / 6 | 1 / 1 |
| combi_below_weak | 51.2 | 32.0 | 43.2 | 54.2 | 21.81 / 21.95 | 4.6 / 6.26 / 6.81 | 3 / 3 / 5 | 1 / 1 |
| uniform_below | 51.2 | 32.0 | 43.2 | 54.2 | 21.77 / 21.91 | 4.6 / 6.26 / 6.81 | 3 / 3 / 5 | 1 / 1 |
| combi_real_cold | 51.2 | 55.9 | 55.9 | 55.9 | 19.02 / 19.02 | 31.99 / 31.99 / 31.99 | 9 / 9 / 9 | 1 / 1 |
| combi_real_dear | 51.2 | 55.9 | 55.9 | 55.9 | 21.77 / 21.77 | 1.72 / 1.72 / 1.72 | 3 / 3 / 3 | 1 / 1 |
| cold_warm_room | 45.0 | 31.9 | 49.7 | 49.7 | 20.88 / 20.83 | 8.53 / 9.92 / 9.92 | 1 / 2 / 2 | 1 / 1 |
| cold_warm_room_weak | 45.0 | 30.3 | 49.0 | 49.0 | 21.92 / 21.92 | 4.52 / 5.77 / 5.77 | 1 / 3 / 3 | 1 / 1 |
| cold_warm_combi | 51.2 | 48.5 | 55.9 | 55.9 | 21.47 / 21.49 | 5.5 / 5.45 / 5.43 | 4 / 5 / 6 | 1 / 1 |
| very_fast | 45.0 | 31.0 | 50.3 | 54.4 | 21.45 / 21.45 | 2.85 / 3.19 / 3.34 | 2 / 5 / 3 | 7 / 1 |
| tank40 | 45.0 | 49.8 | 49.8 | 49.8 | 21.74 / 21.74 | 2.2 / 2.2 / 2.2 | 2 / 2 / 2 | 1 / 1 |
| just_warm | 45.0 | 53.6 | 53.6 | 53.6 | 21.74 / 21.74 | 2.17 / 2.17 / 2.17 | 2 / 2 / 2 | 1 / 1 |
| min_power | 45.0 | 35.6 | 52.1 | 55.6 | 21.55 / 21.55 | 3.1 / 3.28 / 3.59 | 1 / 3 / 1 | 3 / 1 |
| q15_1kw_500 | 45.0 | 29.0 | 48.9 | 52.4 | 21.79 / 21.79 | 1.42 / 3.88 / 4.49 | 1 / 4 / 1 | 7 / 1 |
| q15_weak | 45.0 | 36.3 | 53.1 | 53.1 | 21.91 / 21.91 | 1.48 / 2.58 / 2.58 | 1 / 1 / 1 | 1 / 1 |
| q15_fast | 45.0 | 40.5 | 54.1 | 54.0 | 21.91 / 21.91 | 1.48 / 2.03 / 2.03 | 1 / 3 / 2 | 3 / 1 |
| q15_combi | 51.2 | 39.9 | 54.7 | 54.7 | 21.82 / 21.82 | 1.81 / 2.73 / 2.73 | 2 / 3 / 3 | 1 / 1 |
| uniform_flow | 51.2 | 32.3 | 40.5 | 55.5 | 21.75 / 21.92 | 3.58 / 5.14 / 7.47 | 3 / 3 / 3 | 1 / 1 |
| uniform_flow_big_pump | 51.2 | 40.7 | 47.7 | 55.9 | 21.91 / 21.96 | 5.82 / 7.11 / 7.13 | 3 / 3 / 3 | 1 / 1 |
| uniform_flow_out0 | 51.2 | 32.3 | 40.8 | 54.2 | 22.07 / 22.41 | 5.1 / 7.34 / 10.57 | 3 / 3 / 3 | 1 / 1 |

## Limit

With the outlet limit within about 1 K of the needed store temperature, the estimate is short: 4.03 h against 5.70 h stepped at a 52 C outlet for a 51.2 C need. The margin of an hour covers part of it. A store set that close to the pump's limit is an odd setting, and the estimate ignored this limit before as well.

## Tests

The scoped gate names 35 scripts; all 35 pass (rc 0). The gate's own run was cut into two parts to save time, so there is no single closing line of `run.sh`:

- By `GATE_SCOPE=auto tests/run.sh` at a49f4f054e: `features.py`, `features_plan.py`, `arch_score_head.py`, `boost_drift_replay.py`, `env_drift.py --all`, `plan_view.py`, `card.mjs`, `card_drift.mjs`. Since then only `tests/features_dhw.py` and two mutation ledger files changed. That run was then stopped, because the rest had been run apart.
- Directly, at the head: the other 27, among them `entities.py`, `structure.py`, `guard_pins.py`, `golden.py` (drift mode), `doc_claims.py`, `features_dhw.py` and, under the gate lease, `harness_headers.py`.

- `prepr.sh`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`): rc 0; its log says the code steps were skipped. `BODY.md` had one count corrected afterwards and passes `policy_lint.mjs --pr-body` with 0 errors. The red history of earlier heads was not read here.
- Architecture score against the merge base: dS +0.0000. Check scopes accepts every seat, so `scopes.json` is unchanged.
- Mutants: every one in `mutants.txt` is killed by the new block in `features_dhw.py`, except `no-dhw-guard` (killed by `features.py` in the review, m7) and `bands-guard-off` (killed by `features_actuation.py`, run here: 1 of 740 fails). `mutation` stays predicted red in CI until the bot pins the sites named in `BODY.md`.
- `harness/` holds the review's harness with `taper.py`, `cmp.py` and `mut2.py` added; the last two expect the working folders of this run.
