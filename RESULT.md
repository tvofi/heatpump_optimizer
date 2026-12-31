COMPLETE

# fix-finder-scope-2

Head 852f19fa4f on `handoff-wip/r13-finder-scope-2`, built on 40656e6acd23b24a27e4bed7667192ad3ef4ec81. No pull request. Merges after v12.0.0 and before the finders start.

## Notes 3 to 11 (review c011d0b66f)

| note | what changed |
|---|---|
| 3 | the D3 quiet window gates every survivor; it returns `ungated`, which goes to `unfinished` of D3.M3 in the ledger; intake never rejects one |
| 4 | `denominatorGaps` refuses a row with `examined` below `universe` unless `args.relaunch` names the seat. The seat is first re-run once, told what it left. COMMON.md says the same |
| 5 | a deferred seat's steps are recorded `not_reached: ["the whole step"]`; deferred and named seats are returned as `open`, and the intake prompt says the round does not close |
| 6 | D14 stop rule, D1 parsers, D9 gradient solves, D5 reader features widened |
| 7 | D0: a challenger that polishes only the winner is still raced |
| 8 | D4, D8, D10, D12 universes hold the named files |
| 9 | decision 0018: the trim is round 12 only |
| 10 | the ruling is in RULINGS.md |
| 11 | audit-verify lists corroborations apart, with their issue numbers, and returns them |

Note 1 and COMMON.md:82 and :101 were left alone.

Wording that differs from the review: D5 says "the configuration reference", because naming `docs/configuration.md` turns `policy_lint.mjs` red (named-docs). D9 is compressed to stay under its cap, and drops "the DHW carve-out is removed".

## Self-tests

Nine new cases in `check-wave-script.mjs`. With `audit-find.js`, `audit-verify.js` and `scopes.json` at 40656e6 all nine are red (339 passed, 9 failed); at the head 348 passed, 0 failed. The D1, D5, D9, D14, D0, 0018 and RULINGS changes are prose and have no case. The older round-8 verification block in that file does not run for the current driver.

## Checks, head and base

`rules_sync --check`, `policy_lint` (and `--budgets`), `fragments_sync`, `brief_lint`, `check-wave-script`, `machinery_ratchet --self-test`, `check_scopes --self-test` (with `--repo .`), `enumerate --self-test`, `tests/structure.py`: rc 0 at both. `tests/entities.py` (with `PYTHONPATH=tests/hastub`): rc 0 at the head. At the base it was run again beside the measurement and its summary line was not written, so the base result of `entities.py` here is UNREAD; the review read rc 0 at that commit. `check_scopes.py` at the head: D4 33, D8 14, D10 182, D12 165 files; D5 s2 is within its cap, so no 69b4891c line was taken.

## Note 2: D3 capacity (no number changed)

Universe: `enumerate.py d3-sites` prints 13491 sites. Recorded speed (`audit-find.js`, round 11): 309 mutants on a box of its own. Today D3 has three boxes (B14 to B16).

| | boxes for one round, one finder | with the twin (D3 is paired from round 13) |
|---|---|---|
| at 309 a box | 44 | 88 |
| with a line-reach pre-screen (ratio 0.51) | 23 | 46 |

The line-reach row assumes box time scales with script seconds.

**The pre-screen, on 40 sites** (every 337th line of `d3-sites`). Each script of the sites' closures, less `stress.py`, `edge.py` and `backtest.py`, plus `env_drift.py --all`, was run once on a clean tree of 40656e6 with a `sys.monitoring` line tracer (4 cores, one run each, tracer overhead included). A script reaches a site when it executes a line of the site's statement. No mutant was applied.

- Mean cost of a site's closure pre-screen: 7899 s of script time. Only the scripts that reach the line: 4041 s. **Saved: 49 %.**
- 0 of 40 sites is reached by no script; no script reached a site outside its closure list.
- These are survivor costs: a killed mutant stops at its first red. At full cost the universe is about 29600 script-hours (7400 four-core box-hours), and 15100 (3800) with line reach. That is far above what 309 a box implies, so 44 holds only while most mutants die in an early, cheap script.
- The saving is limited because long scripts reach most lines. `entities.py` 1485 s, `features_plan.py` 1470 s, `features.py` 1337 s.

## For the owner and orchestrator

- With note 4 in force, a round in which D3 is not covered whole does not pass intake until `args.relaunch` names every short D3 seat, and the round stays open. Each short seat is also re-run once first, which costs a second run of its box.

| site | operator | state | closure scripts | closure s | reaching scripts | line s |
|---|---|---|---|---|---|---|
| custom_components/heatpump_optimizer/__init__.py:132 | RETURN_DEL | killed | 35 | 8255 | 10 | 5235 |
| custom_components/heatpump_optimizer/arbiter_record.py:223 | GUARD_OFF | killed | 33 | 8019 | 20 | 6628 |
| custom_components/heatpump_optimizer/away.py:651 | GUARD_OFF | killed | 33 | 8019 | 5 | 4920 |
| custom_components/heatpump_optimizer/climate.py:279 | GUARD_OFF | killed | 20 | 5556 | 2 | 2822 |
| custom_components/heatpump_optimizer/config_flow.py:442 | GUARD_OFF | killed | 26 | 7210 | 1 | 66 |
| custom_components/heatpump_optimizer/coordinator.py:3743 | CMP_BOUND | killed | 33 | 8019 | 3 | 1490 |
| custom_components/heatpump_optimizer/coordinator.py:6575 | RETURN_DEL | killed | 33 | 8019 | 6 | 4766 |
| custom_components/heatpump_optimizer/datetime.py:14 | CONST | killed | 17 | 5336 | 5 | 3432 |
| custom_components/heatpump_optimizer/dhw_charges.py:320 | GUARD_OFF | killed | 35 | 8255 | 17 | 6353 |
| custom_components/heatpump_optimizer/dhw_planner.py:1257 | CMP_BOUND | killed | 35 | 8255 | 5 | 3591 |
| custom_components/heatpump_optimizer/dhw_schedule.py:722 | GUARD_OFF | killed | 35 | 8255 | 4 | 3019 |
| custom_components/heatpump_optimizer/draw_range.py:849 | RETURN_DEL | killed | 35 | 8255 | 9 | 5237 |
| custom_components/heatpump_optimizer/duty_switch.py:565 | GUARD_OFF | killed | 33 | 8019 | 13 | 6158 |
| custom_components/heatpump_optimizer/emitter_learning.py:812 | GUARD_OFF | killed | 33 | 8019 | 2 | 409 |
| custom_components/heatpump_optimizer/external_heat.py:327 | GUARD_OFF | killed | 33 | 8019 | 18 | 6622 |
| custom_components/heatpump_optimizer/flow_lift.py:136 | CONST | killed | 35 | 8255 | 28 | 7437 |
| custom_components/heatpump_optimizer/grid_fee.py:343 | GUARD_OFF | killed | 35 | 8255 | 16 | 6312 |
| custom_components/heatpump_optimizer/hybrid_source.py:140 | RETURN_DEL | killed | 33 | 8019 | 20 | 6628 |
| custom_components/heatpump_optimizer/issued_forecasts.py:283 | CMP_BOUND | killed | 33 | 8019 | 3 | 1649 |
| custom_components/heatpump_optimizer/legionella.py:537 | GUARD_OFF | killed | 33 | 8019 | 4 | 1832 |
| custom_components/heatpump_optimizer/notifier.py:287 | GUARD_OFF | killed | 20 | 6922 | 11 | 5397 |
| custom_components/heatpump_optimizer/optimizer.py:1979 | CMP_BOUND | killed | 35 | 8255 | 2 | 1490 |
| custom_components/heatpump_optimizer/optimizer.py:4435 | GUARD_OFF | killed | 35 | 8255 | 17 | 6353 |
| custom_components/heatpump_optimizer/optimizer.py:6639 | RETURN_DEL | killed | 35 | 8255 | 15 | 6152 |
| custom_components/heatpump_optimizer/price_model.py:907 | RETURN_DEL | killed | 33 | 8019 | 11 | 5255 |
| custom_components/heatpump_optimizer/pump_arbiter.py:1996 | RETURN_DEL | killed | 33 | 8019 | 13 | 6144 |
| custom_components/heatpump_optimizer/pv.py:199 | CLAMP_DROP | killed | 35 | 8255 | 6 | 3602 |
| custom_components/heatpump_optimizer/replay_doc.py:531 | GUARD_OFF | killed | 34 | 8019 | 2 | 1487 |
| custom_components/heatpump_optimizer/room_source.py:684 | RETURN_DEL | killed | 35 | 8255 | 14 | 6146 |
| custom_components/heatpump_optimizer/scenario_offer.py:738 | RETURN_DEL | killed | 33 | 8019 | 5 | 3402 |
| custom_components/heatpump_optimizer/sensor.py:570 | GUARD_OFF | killed | 24 | 7064 | 6 | 3502 |
| custom_components/heatpump_optimizer/setup_check.py:531 | CMP_BOUND | killed | 26 | 7210 | 1 | 39 |
| custom_components/heatpump_optimizer/solve_pipeline.py:175 | RETURN_DEL | killed | 33 | 8019 | 2 | 1344 |
| custom_components/heatpump_optimizer/sysid.py:1958 | GUARD_OFF | killed | 33 | 8019 | 6 | 3633 |
| custom_components/heatpump_optimizer/tariff.py:1209 | RETURN_DEL | killed | 35 | 8255 | 20 | 6701 |
| custom_components/heatpump_optimizer/thermal_learning.py:803 | CLAMP_DROP | killed | 33 | 8019 | 7 | 2559 |
| custom_components/heatpump_optimizer/thermal_model.py:3270 | CLAMP_DROP | killed | 35 | 8255 | 3 | 1597 |
| custom_components/heatpump_optimizer/valve_store.py:1246 | RETURN_DEL | killed | 35 | 8255 | 10 | 5826 |
| custom_components/heatpump_optimizer/wood_fuel.py:262 | BOOLOP | killed | 35 | 8255 | 4 | 2102 |
| custom_components/heatpump_optimizer/zone_groups.py:181 | GUARD_OFF | killed | 35 | 8255 | 12 | 4305 |
