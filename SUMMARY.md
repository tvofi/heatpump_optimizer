STATUS: FINAL

# R12 pre-intake D3 slice 3 of 3 (seat D3-s3, "rest") at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

## Slice and universe

- Slice: scopes.json gives D3 a `seats` list (s1, s2, s3); slice 3 owns index 2 = `s3` (files: "rest").
- Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e5 --seat D3-s3` -> 182 files, steps M1-M5.
- Universe (D3.md step 1): `python3 tools/audit/enumerate.py d3-sites`, rows whose file is one of those cells and whose state is `unrecorded` or `debt:*`.
  universe=457 (329 unrecorded, 128 debt:D3-s3) across 30 production files; the other 152 cells (tests/, www/, fixtures, other modules) hold no unpinned site. List: universe.txt.
- examined=78 (driven through tier 1 or further), not_reached=379 (listed at the end).

## Method

Harnesses: harness/prescreen.py (baselines / drive / verify), harness/probe.py, harness/envmut.sh. Run from a checkout at the baseline with PYTHONPATH=tests/hastub; the harness files must sit OUTSIDE the tree (see the trap below).

1. Traced baseline of every closure driver of the 30 files (31 scripts; stress/edge/backtest/golden/env_drift/node excluded), all rc=0 failed=0 (out/baselines, mutation_table.traced_baseline).
2. Tier 1: each mutant (tests/mutation_table.py candidates, same operator and line) on a clone_tree copy, drivers with measured baseline <=50 s, cheapest first, reach-skip only where the traced baseline is clean (mutation_table.never_reaches), ledger rows the mutant itself makes stale hidden (mutation_table.invalidated_rows -- R10's vacuous-kill trap), kill = mutation_table.killed against that driver's own baseline. Order: unrecorded before debt, GUARD_OFF, CONST, RETURN_DEL, CLAMP_DROP, BOOLOP, CMP_BOUND.
3. Candidates: tier-1 survivors weighted by consequence; harness/probe.py shows each is not equivalent (baseline module vs mutated module return value; null arm = comment-only rewrite).
4. Verify: every remaining closure driver (>50 s) on the mutant, one (mutant, driver) pair per job, plus `tests/env_drift.py --all 20d2f3a9e5` on the mutant committed on top of the baseline (envmut.sh; env_drift refuses ref==HEAD).

Tier-1 kills by driver: {'tests/typing_ruler.py': 8, 'tests/features_actuation.py': 2, 'tests/guard_pins.py': 4, 'tests/features_dhw.py': 1, 'tests/structure.py': 2, 'tests/features_inputs.py': 4}. Tier-1 survivors: 57.

## Findings

7 findings in findings.jsonl:
- D3-k3-1 [medium] dhw_learning.py:510: A learner-snapshot rollback (#42) can stop restoring the pooled 24-hour DHW draw profile -- `if isinstance(hourly, list) and len(hourly) == 24:` -> `if False:` 
- D3-k3-2 [high] away.py:293: estimate_recovery_hours can stop noticing that the simulated room reached target -- `if sim.room_temperature >= target_temp:` -> `if False:` -- so every recover
- D3-k3-3 [medium] away.py:550: _apply_return can drop the localisation of a naive return time -- `if return_time.tzinfo is None and now.tzinfo is not None:` -> `if False:` -- so a naive helpe
- D3-k3-4 [low] freq_control.py:165: FrequencyMap.observe can skip the plain-mean warm-up for a young decile bucket -- `if count < FREQ_MIN_SAMPLES:` -> `if False:` -- so the first readings are EWM
- D3-k3-5 [high] scenario_offer.py:369: The Wh->kWh scaling of a recorder statistic can be switched off -- `if src_unit == "Wh":` -> `if False:` in _scale_stat_value -- so a Wh statistic is taken as k
- D3-k3-6 [low] pv.py:67: forecast_production_kw can ignore a disabled PV array -- `if not config.enabled or config.peak_kw <= 0:` -> `if False:` -- and return a production forecast (0/2
- D3-k3-7 [medium] presets.py:264: derive() can drop the emitter slab mass from a two-zone preset with floor heating upstairs -- `if preset.upper_emitter == EMITTER_FLOOR:` -> `if False:` -- so u

Per-candidate driver verdicts (verify.jsonl, verify2.jsonl; LIVES = green on the mutant):
- away.py:293 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- away.py:550 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- dhw_learning.py:510 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, boost_drift_replay=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- dhw_schedule.py:439 GUARD_OFF: entities=LIVES, features=KILLED, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- freq_control.py:165 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- presets.py:264 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- pv.py:67 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES
- scenario_offer.py:369 GUARD_OFF: entities=LIVES, features=LIVES, features_plan=LIVES, doc_claims=LIVES, harness_headers=LIVES, finite_boundary=LIVES, arch_score_head=LIVES, features_surface=LIVES

env_drift --all on the mutant (env_drift_runs.txt): every candidate rc=0, NO UNCLAIMED DRIFT over 57 scenarios.

## Non-findings (checked, held)

- dhw_schedule.py:439 GUARD_OFF (per-weekday override ignored): probe differs (21-22 -> 06-07) but tests/features.py KILLS it (census grid check). Not a gap.
- away.py:219 RETURN_DEL: tests/typing_ruler.py kills it (return-type census); also the trailing `return None` is equivalent at run time.
- away.py:195 GUARD_OFF (calendar branch): equivalent by reading -- a calendar state is on/off and the toggle branch below returns the same value.
- dhw_learning.py:584 GUARD_OFF: equivalent -- w==0 blends to the pooled profile unchanged.
- dhw_learning.py:328 GUARD_OFF: masked -- a rise gives a negative rate, refused by the range guard at :341.
- Tier-1 kills (21; each names the failing check in prescreened.jsonl `detail`; typing_ruler and structure kills are static -- a type or dead-symbol count grew -- the rest behavioural): away.py:219 RETURN_DEL by typing_ruler; away.py:380 GUARD_OFF by features_actuation; away.py:401 GUARD_OFF by guard_pins; away.py:407 GUARD_OFF by guard_pins; away.py:409 GUARD_OFF by guard_pins; away.py:643 GUARD_OFF by typing_ruler; dhw_learning.py:271 GUARD_OFF by typing_ruler; legionella.py:436 GUARD_OFF by features_dhw; process_plant.py:192 GUARD_OFF by structure; pump_schedule.py:85 GUARD_OFF by guard_pins; room_source.py:280 GUARD_OFF by typing_ruler; room_source.py:530 GUARD_OFF by features_inputs; room_source.py:535 GUARD_OFF by typing_ruler; room_source.py:556 GUARD_OFF by features_inputs; room_source.py:569 GUARD_OFF by structure; room_source.py:700 GUARD_OFF by features_actuation; room_source.py:703 GUARD_OFF by features_inputs; room_source.py:719 GUARD_OFF by features_inputs; room_source.py:729 GUARD_OFF by typing_ruler; room_source.py:731 GUARD_OFF by typing_ruler; scenario_savings.py:148 GUARD_OFF by typing_ruler
- Probe-differs but not verified past tier 1 (prescreened candidates, not findings): away.py:217 GUARD_OFF (textual 'home' -> None; no driver's traced run executes the line), away.py:207 RETURN_DEL, dhw_learning.py:339 GUARD_OFF (NaN tank reading -> rate nan; env_drift green; upstream sample refusal likely shields it).
- pump_signals.py:335 RETURN_DEL: `PumpSignals.dhw` has no caller in production (grep) -- dead property, a D7 lead, not a test gap.

## Trap recorded

An untracked harness file inside the tree is copied into every clone_tree worktree; tests/entities.py then went red (rc=1 failed=2) on three unrelated mutants alike. Those runs are voided (verify_tainted_probe_py_in_tree.jsonl) and re-run with the harnesses outside the tree: entities.py green on all of them. A finder whose harness lives in its own round directory of the mutated checkout gets false kills from tests/entities.py.

## Resource use (step 5; provisional, load 4-7 on 4 cores, traced)

driver | measured s (traced baseline) | closures.json recorded s
tests/entities.py | 1528.8 | 3936.8
tests/features.py | 1364.9 | 1436.8
tests/features_plan.py | 1020.9 | 1625.4
tests/boost_drift_replay.py | 342.1 | 341.1
tests/optimality.py | 349.5 | 296.2
tests/doc_claims.py | 309.0 | 216.7
tests/harness_headers.py | 191.7 | 176.3
tests/finite_boundary.py | 152.4 | 142.9

Traced reach vs closure membership over the 30 universe files (overapprox.txt): a scoped diff to any of them forces tests/boost_drift_replay.py (342 s), whose clean trace executes a function body in 22 of the 30; tests/finite_boundary.py 21/30; tests/optimality.py 5/10. Counts are contention-immune. Not a finding: closures are measured by file open/import, which is the gate's documented rule (tests/README.md); listed as resource data.
Kill cost: 7 of 21 tier-1 kills came from drivers whose baseline is under 25 s; the slow suites (entities 1250-2200 s, features 1130-1920 s, features_plan 1350-1480 s per mutant under load) killed 1 of the 8 verified candidates (dhw_schedule.py:439, by features.py).

## Coverage gaps

- not_reached=379 sites (tier 1 not run; reason: CPU window -- a survivor costs ~140 s of tier 1 and ~1 h of slow drivers on a shared 4-core box). Listed below for rotation.json to carry.
- Tier 1 skipped drivers >50 s for every examined mutant except the verified candidates; a tier-1 LIVES is therefore 'survives the fast closure', not 'survives the gate'.
- tests/stress.py, edge.py, backtest.py not run (brief: quiet window only).
- The 152 non-production cells (tests/*, www/*.js, fixtures, replay, pwlane) hold no mutation_table site; 'tests/ checks that cannot fail' were examined only where a candidate led to one (pv.py:67 -> tests/features.py 'a disabled array produces nothing').
- DX0 items: 0.

## not_reached

custom_components/heatpump_optimizer/away.py:207 RETURN_DEL
custom_components/heatpump_optimizer/away.py:287 CMP_BOUND
custom_components/heatpump_optimizer/away.py:291 CLAMP_DROP
custom_components/heatpump_optimizer/away.py:291 CLAMP_DROP #2
custom_components/heatpump_optimizer/away.py:293 CMP_BOUND
custom_components/heatpump_optimizer/away.py:305 CMP_BOUND
custom_components/heatpump_optimizer/away.py:384 CLAMP_DROP
custom_components/heatpump_optimizer/away.py:385 CLAMP_DROP
custom_components/heatpump_optimizer/away.py:408 CLAMP_DROP
custom_components/heatpump_optimizer/away.py:411 CLAMP_DROP
custom_components/heatpump_optimizer/away.py:531 BOOLOP
custom_components/heatpump_optimizer/away.py:550 BOOLOP
custom_components/heatpump_optimizer/away.py:557 CMP_BOUND
custom_components/heatpump_optimizer/away.py:589 RETURN_DEL
custom_components/heatpump_optimizer/away.py:62 CONST
custom_components/heatpump_optimizer/away.py:629 BOOLOP
custom_components/heatpump_optimizer/away.py:629 CMP_BOUND
custom_components/heatpump_optimizer/away.py:65 CONST
custom_components/heatpump_optimizer/boost.py:552 CMP_BOUND
custom_components/heatpump_optimizer/boost.py:552 RETURN_DEL
custom_components/heatpump_optimizer/boost.py:582 CMP_BOUND
custom_components/heatpump_optimizer/boost.py:787 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:105 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:143 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:143 CMP_BOUND #2
custom_components/heatpump_optimizer/comfort_learning.py:145 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:152 CLAMP_DROP
custom_components/heatpump_optimizer/comfort_learning.py:161 CLAMP_DROP
custom_components/heatpump_optimizer/comfort_learning.py:190 CLAMP_DROP
custom_components/heatpump_optimizer/comfort_learning.py:254 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:44 CONST
custom_components/heatpump_optimizer/comfort_learning.py:48 CONST
custom_components/heatpump_optimizer/comfort_learning.py:54 CONST
custom_components/heatpump_optimizer/comfort_learning.py:57 CONST
custom_components/heatpump_optimizer/comfort_learning.py:81 CMP_BOUND
custom_components/heatpump_optimizer/comfort_learning.py:83 CLAMP_DROP
custom_components/heatpump_optimizer/comfort_learning.py:84 CLAMP_DROP
custom_components/heatpump_optimizer/curve_learning.py:45 CONST
custom_components/heatpump_optimizer/curve_learning.py:48 CONST
custom_components/heatpump_optimizer/curve_learning.py:91 CMP_BOUND
custom_components/heatpump_optimizer/curve_learning.py:94 CMP_BOUND
custom_components/heatpump_optimizer/dhw_draws.py:150 CMP_BOUND
custom_components/heatpump_optimizer/dhw_draws.py:175 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:203 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:213 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:225 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:324 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:328 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:334 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:334 CMP_BOUND #2
custom_components/heatpump_optimizer/dhw_learning.py:341 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:341 CMP_BOUND #2
custom_components/heatpump_optimizer/dhw_learning.py:454 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:455 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:461 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:52 CONST
custom_components/heatpump_optimizer/dhw_learning.py:583 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:584 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:63 CONST
custom_components/heatpump_optimizer/dhw_learning.py:633 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:633 CMP_BOUND #2
custom_components/heatpump_optimizer/dhw_learning.py:66 CONST
custom_components/heatpump_optimizer/dhw_learning.py:694 GUARD_OFF
custom_components/heatpump_optimizer/dhw_learning.py:70 CONST
custom_components/heatpump_optimizer/dhw_learning.py:738 CMP_BOUND
custom_components/heatpump_optimizer/dhw_learning.py:762 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:182 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:217 BOOLOP
custom_components/heatpump_optimizer/dhw_schedule.py:248 BOOLOP
custom_components/heatpump_optimizer/dhw_schedule.py:277 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:281 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:307 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:343 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:394 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:438 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:491 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:492 CLAMP_DROP
custom_components/heatpump_optimizer/dhw_schedule.py:496 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:508 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:513 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:513 CMP_BOUND #2
custom_components/heatpump_optimizer/dhw_schedule.py:513 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:537 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:544 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:544 CMP_BOUND #2
custom_components/heatpump_optimizer/dhw_schedule.py:578 GUARD_OFF
custom_components/heatpump_optimizer/dhw_schedule.py:588 CLAMP_DROP
custom_components/heatpump_optimizer/dhw_schedule.py:589 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:590 CLAMP_DROP
custom_components/heatpump_optimizer/dhw_schedule.py:668 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:704 CMP_BOUND
custom_components/heatpump_optimizer/dhw_schedule.py:724 RETURN_DEL
custom_components/heatpump_optimizer/dhw_schedule.py:749 RETURN_DEL
custom_components/heatpump_optimizer/dhw_schedule.py:789 CMP_BOUND
custom_components/heatpump_optimizer/disinfection.py:162 CMP_BOUND
custom_components/heatpump_optimizer/disinfection.py:175 RETURN_DEL
custom_components/heatpump_optimizer/disinfection.py:207 BOOLOP
custom_components/heatpump_optimizer/draw_range.py:615 CLAMP_DROP
custom_components/heatpump_optimizer/draw_range.py:733 CMP_BOUND
custom_components/heatpump_optimizer/draw_range.py:740 CMP_BOUND
custom_components/heatpump_optimizer/draw_range.py:740 CMP_BOUND #2
custom_components/heatpump_optimizer/draw_range.py:863 BOOLOP
custom_components/heatpump_optimizer/external_heat.py:249 GUARD_OFF
custom_components/heatpump_optimizer/external_heat.py:252 GUARD_OFF
custom_components/heatpump_optimizer/external_heat.py:284 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:284 CMP_BOUND #2
custom_components/heatpump_optimizer/external_heat.py:297 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:298 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:344 RETURN_DEL
custom_components/heatpump_optimizer/external_heat.py:380 BOOLOP
custom_components/heatpump_optimizer/external_heat.py:380 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:381 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:438 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:438 GUARD_OFF
custom_components/heatpump_optimizer/external_heat.py:440 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:440 GUARD_OFF
custom_components/heatpump_optimizer/external_heat.py:472 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:472 CMP_BOUND #2
custom_components/heatpump_optimizer/external_heat.py:472 CMP_BOUND #3
custom_components/heatpump_optimizer/external_heat.py:479 BOOLOP
custom_components/heatpump_optimizer/external_heat.py:483 CLAMP_DROP
custom_components/heatpump_optimizer/external_heat.py:486 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:487 CLAMP_DROP
custom_components/heatpump_optimizer/external_heat.py:491 CMP_BOUND
custom_components/heatpump_optimizer/external_heat.py:499 GUARD_OFF
custom_components/heatpump_optimizer/external_heat.py:513 GUARD_OFF
custom_components/heatpump_optimizer/freq_control.py:151 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:151 GUARD_OFF
custom_components/heatpump_optimizer/freq_control.py:155 CLAMP_DROP
custom_components/heatpump_optimizer/freq_control.py:155 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:155 CMP_BOUND #2
custom_components/heatpump_optimizer/freq_control.py:157 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:159 CLAMP_DROP
custom_components/heatpump_optimizer/freq_control.py:161 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:165 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:180 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:184 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:184 GUARD_OFF
custom_components/heatpump_optimizer/freq_control.py:233 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:243 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:277 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:277 CMP_BOUND #2
custom_components/heatpump_optimizer/freq_control.py:277 CMP_BOUND #3
custom_components/heatpump_optimizer/freq_control.py:341 GUARD_OFF
custom_components/heatpump_optimizer/freq_control.py:346 GUARD_OFF
custom_components/heatpump_optimizer/freq_control.py:355 CMP_BOUND
custom_components/heatpump_optimizer/freq_control.py:53 CONST
custom_components/heatpump_optimizer/freq_control.py:59 CONST
custom_components/heatpump_optimizer/legionella.py:547 BOOLOP
custom_components/heatpump_optimizer/legionella.py:599 CMP_BOUND
custom_components/heatpump_optimizer/mixing_valve.py:182 CLAMP_DROP
custom_components/heatpump_optimizer/mixing_valve.py:183 CMP_BOUND
custom_components/heatpump_optimizer/mixing_valve.py:192 CMP_BOUND
custom_components/heatpump_optimizer/modbus_prefill.py:109 CONST
custom_components/heatpump_optimizer/modbus_prefill.py:201 CMP_BOUND
custom_components/heatpump_optimizer/modbus_prefill.py:244 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:132 GUARD_OFF
custom_components/heatpump_optimizer/open_meteo.py:136 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:136 GUARD_OFF
custom_components/heatpump_optimizer/open_meteo.py:145 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:150 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:156 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:165 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:165 CMP_BOUND #2
custom_components/heatpump_optimizer/open_meteo.py:169 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:288 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:289 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:312 RETURN_DEL
custom_components/heatpump_optimizer/open_meteo.py:334 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:480 CMP_BOUND
custom_components/heatpump_optimizer/open_meteo.py:79 CONST
custom_components/heatpump_optimizer/plan_slots.py:69 CMP_BOUND
custom_components/heatpump_optimizer/plan_slots.py:76 CMP_BOUND
custom_components/heatpump_optimizer/power_guard.py:130 CMP_BOUND
custom_components/heatpump_optimizer/power_guard.py:175 RETURN_DEL
custom_components/heatpump_optimizer/power_guard.py:179 CMP_BOUND
custom_components/heatpump_optimizer/power_guard.py:50 CONST
custom_components/heatpump_optimizer/power_guard.py:88 CLAMP_DROP
custom_components/heatpump_optimizer/presets.py:140 CONST
custom_components/heatpump_optimizer/presets.py:163 GUARD_OFF
custom_components/heatpump_optimizer/presets.py:169 GUARD_OFF
custom_components/heatpump_optimizer/presets.py:221 GUARD_OFF
custom_components/heatpump_optimizer/presets.py:372 GUARD_OFF
custom_components/heatpump_optimizer/presets.py:392 GUARD_OFF
custom_components/heatpump_optimizer/pump_schedule.py:116 CMP_BOUND
custom_components/heatpump_optimizer/pump_schedule.py:120 CMP_BOUND
custom_components/heatpump_optimizer/pump_schedule.py:139 CLAMP_DROP
custom_components/heatpump_optimizer/pump_schedule.py:139 CLAMP_DROP #2
custom_components/heatpump_optimizer/pump_schedule.py:76 CMP_BOUND
custom_components/heatpump_optimizer/pump_schedule.py:76 CMP_BOUND #2
custom_components/heatpump_optimizer/pump_schedule.py:76 CMP_BOUND #3
custom_components/heatpump_optimizer/pump_schedule.py:87 RETURN_DEL
custom_components/heatpump_optimizer/pump_signals.py:335 RETURN_DEL
custom_components/heatpump_optimizer/pump_signals.py:358 RETURN_DEL
custom_components/heatpump_optimizer/pump_signals.py:474 GUARD_OFF
custom_components/heatpump_optimizer/pump_signals.py:557 CMP_BOUND
custom_components/heatpump_optimizer/pv.py:124 CLAMP_DROP
custom_components/heatpump_optimizer/pv.py:142 CMP_BOUND
custom_components/heatpump_optimizer/pv.py:67 CMP_BOUND
custom_components/heatpump_optimizer/pv.py:69 CLAMP_DROP
custom_components/heatpump_optimizer/repairs.py:139 RETURN_DEL
custom_components/heatpump_optimizer/repairs.py:80 CMP_BOUND
custom_components/heatpump_optimizer/repairs.py:80 CMP_BOUND #2
custom_components/heatpump_optimizer/room_source.py:282 BOOLOP
custom_components/heatpump_optimizer/room_source.py:283 BOOLOP
custom_components/heatpump_optimizer/room_source.py:525 CLAMP_DROP
custom_components/heatpump_optimizer/room_source.py:525 CLAMP_DROP #2
custom_components/heatpump_optimizer/room_source.py:535 CLAMP_DROP
custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND
custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND #2
custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND #3
custom_components/heatpump_optimizer/room_source.py:554 CMP_BOUND
custom_components/heatpump_optimizer/room_source.py:554 CMP_BOUND #2
custom_components/heatpump_optimizer/room_source.py:561 BOOLOP
custom_components/heatpump_optimizer/room_source.py:561 CMP_BOUND
custom_components/heatpump_optimizer/room_source.py:561 CMP_BOUND #2
custom_components/heatpump_optimizer/room_source.py:566 CLAMP_DROP
custom_components/heatpump_optimizer/room_source.py:569 BOOLOP
custom_components/heatpump_optimizer/room_source.py:569 CMP_BOUND
custom_components/heatpump_optimizer/room_source.py:569 CMP_BOUND #2
custom_components/heatpump_optimizer/room_source.py:573 RETURN_DEL
custom_components/heatpump_optimizer/room_source.py:574 RETURN_DEL
custom_components/heatpump_optimizer/room_source.py:69 CONST
custom_components/heatpump_optimizer/room_source.py:70 CONST
custom_components/heatpump_optimizer/room_source.py:703 BOOLOP
custom_components/heatpump_optimizer/room_source.py:706 CLAMP_DROP
custom_components/heatpump_optimizer/room_source.py:707 CLAMP_DROP
custom_components/heatpump_optimizer/room_source.py:71 CONST
custom_components/heatpump_optimizer/room_source.py:72 CONST
custom_components/heatpump_optimizer/room_source.py:733 RETURN_DEL
custom_components/heatpump_optimizer/room_source.py:74 CONST
custom_components/heatpump_optimizer/room_source.py:75 CONST
custom_components/heatpump_optimizer/room_source.py:76 CONST
custom_components/heatpump_optimizer/room_source.py:78 CONST
custom_components/heatpump_optimizer/runs.py:160 CLAMP_DROP
custom_components/heatpump_optimizer/runs.py:160 CLAMP_DROP #2
custom_components/heatpump_optimizer/runs.py:162 CMP_BOUND
custom_components/heatpump_optimizer/runs.py:256 CLAMP_DROP
custom_components/heatpump_optimizer/runs.py:278 CMP_BOUND
custom_components/heatpump_optimizer/runs.py:278 CMP_BOUND #2
custom_components/heatpump_optimizer/runs.py:344 GUARD_OFF
custom_components/heatpump_optimizer/scenario_offer.py:135 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:165 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:216 CMP_BOUND
custom_components/heatpump_optimizer/scenario_offer.py:257 CMP_BOUND
custom_components/heatpump_optimizer/scenario_offer.py:257 CMP_BOUND #2
custom_components/heatpump_optimizer/scenario_offer.py:278 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:350 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:363 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:373 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:376 GUARD_OFF
custom_components/heatpump_optimizer/scenario_offer.py:388 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:449 CMP_BOUND
custom_components/heatpump_optimizer/scenario_offer.py:465 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:499 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:499 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:549 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:588 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:591 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:625 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:653 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:656 BOOLOP
custom_components/heatpump_optimizer/scenario_offer.py:758 RETURN_DEL
custom_components/heatpump_optimizer/scenario_offer.py:814 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:159 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:167 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:167 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:246 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:249 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:267 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:270 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:274 RETURN_DEL
custom_components/heatpump_optimizer/scenario_savings.py:276 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:293 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:295 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:295 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:298 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:308 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:308 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:316 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:342 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:360 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:374 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:378 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:390 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:394 RETURN_DEL
custom_components/heatpump_optimizer/scenario_savings.py:404 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:429 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:430 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP #2
custom_components/heatpump_optimizer/scenario_savings.py:439 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:445 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:453 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:465 RETURN_DEL
custom_components/heatpump_optimizer/scenario_savings.py:480 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:486 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:517 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:517 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:530 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:531 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:550 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:553 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:553 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:553 CMP_BOUND #2
custom_components/heatpump_optimizer/scenario_savings.py:554 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:554 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:554 CMP_BOUND #2
custom_components/heatpump_optimizer/scenario_savings.py:555 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:555 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:555 CMP_BOUND #2
custom_components/heatpump_optimizer/scenario_savings.py:560 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:572 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:581 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:584 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:585 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:586 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:589 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:592 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:592 CLAMP_DROP #2
custom_components/heatpump_optimizer/scenario_savings.py:608 CLAMP_DROP
custom_components/heatpump_optimizer/scenario_savings.py:615 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:618 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:620 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:620 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:620 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:622 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:622 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:634 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:646 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:648 GUARD_OFF
custom_components/heatpump_optimizer/scenario_savings.py:657 BOOLOP
custom_components/heatpump_optimizer/scenario_savings.py:657 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:661 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:703 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:716 CMP_BOUND
custom_components/heatpump_optimizer/scenario_savings.py:93 RETURN_DEL
custom_components/heatpump_optimizer/wear.py:231 CMP_BOUND
custom_components/heatpump_optimizer/wear.py:241 CMP_BOUND
custom_components/heatpump_optimizer/wear.py:241 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:186 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:186 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:186 CMP_BOUND #3
custom_components/heatpump_optimizer/wood_fuel.py:286 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:286 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:294 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:294 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:294 CMP_BOUND #3
custom_components/heatpump_optimizer/wood_fuel.py:297 BOOLOP
custom_components/heatpump_optimizer/wood_fuel.py:297 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:297 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:315 CLAMP_DROP
custom_components/heatpump_optimizer/wood_fuel.py:316 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:316 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:321 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:329 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:345 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:347 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:357 BOOLOP
custom_components/heatpump_optimizer/wood_fuel.py:383 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:383 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:386 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:386 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:404 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:415 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:415 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:417 RETURN_DEL
custom_components/heatpump_optimizer/wood_fuel.py:443 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:443 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:469 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:482 GUARD_OFF
custom_components/heatpump_optimizer/wood_fuel.py:485 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:516 RETURN_DEL
custom_components/heatpump_optimizer/wood_fuel.py:54 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:550 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:552 CMP_BOUND
custom_components/heatpump_optimizer/wood_fuel.py:552 CMP_BOUND #2
custom_components/heatpump_optimizer/wood_fuel.py:561 BOOLOP
custom_components/heatpump_optimizer/wood_fuel.py:641 GUARD_OFF
