Fix review: merge

Target: 84a7e7baab71038ed777419482386ca4b4dc99d4
Ref: refs/heads/handoff/r12-survivors-b4-tail
Body-ref: refs/heads/handoff-body/r12-survivors-b4-tail (0d30f01ebfdc35d02e62caebcc0c677d0985949c)
Base: 5611498b4ebc778f4cd4d701c5237d5a0f93e474

Scope and invariants:
- 45 files changed: tests/features_actuation.py, tests/features_cycle.py, tests/features_dhw.py, tests/features_model.py, tests/features_plan.py, tests/features_surface.py, tests/mutation_survivors.json, 25 tests/mutation_ledger/killed_by/*.json, 13 tests/mutation_ledger/survivor_triage/*.json.
- Zero production files (custom_components/), VERSION, manifest.json, RELEASE_NOTES.md, *_budgets.json, or tests/features.py modified.
- tests/mutation_survivors.json: 218 -> 180 (38 removed, 0 added, 0 modified), exact 1:1 match with the 38 added ledger JSON files.
- All 7 rows added by 5611498b4ebc preserved untouched (the 5 tail rows remaining in head are all from those 7 rows); grid_fee.py:GridFeeSchedule.fee_vector GUARD_OFF 0949ca40 was already removed by 5611498b4ebc. All 38 live tail sites in scope (of the 39 pre-rebase sites) are resolved.

Verification outputs at 84a7e7baab71038ed777419482386ca4b4dc99d4:
- dev/audit/harnesses/features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s))
- tests/structure.py: STRUCTURE RATCHET PASSED
- tests/features_cycle.py: ALL 94 FEATURE CHECKS (CYCLE SEAM) PASSED
- tests/features_dhw.py: ALL 105 FEATURE CHECKS (DHW SEAM) PASSED
- tests/mutation_table.py --routing: MUTATION ROUTING @2026-12-27: 180 open, 170 routed, 10 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due
- mutation_table validators: layout_problems=[], ledger_form_problems=[], triage_problems=[], routing_problems=[], verdict_form_problems=[]
- tools/audit/seat/ref_privacy.py --check: 0 refused (318 added lines judged)
- tools/audit/seat/tmp_paths.py --check: 0 refused, 0 stale allow entries at HEAD
- git merge-tree --write-tree origin/main HEAD: clean (339c576d6032f9c25c298035362ed2e548cbadb8)

Adversarial audit:
- Audited all 13 equivalent triage entries against source (no live/killable blockers found):
  - __init__.py:4adf9e60 (GUARD_OFF): dt_util.as_utc(None) verified to raise AttributeError (caught, returns None); pop() precedes guard; dt_util.now() read-only; isolated GUARD_OFF probe rc=0.
  - const.py:buffer_cooling_rate_bounds:b75bc590 (mixed CMP_BOUND): area < 0.0 killed (rc=1), GUARD_OFF killed (rc=1), capacity < 0.0 equivalent (WATER_SPECIFIC_HEAT=0.00116 > 0; NaN/inf short-circuit via area==0.0; probe rc=0).
  - const.py:default_buffer_cooling_rate:b75bc590 (mixed CMP_BOUND): area < 0.0 killed (rc=1), GUARD_OFF killed (rc=1), capacity < 0.0 equivalent (same analysis; probe rc=0).
  - flow_lift.py:c4ec1c50 (CMP_BOUND): line 491 immediately returns learner on samples == 0 with nothing between lines 487 and 491.
  - grid_fee.py:731fc6ea (CONST): git grep confirms CATALOG_VERSION is referenced in production only in _LOGGER.debug at line 553.
  - grid_fee.py:38ab97ce (GUARD_OFF): loop iterates body.split() with no separator, never yielding empty/whitespace-only tokens.
  - pump_schedule.py:vvc_should_run:f628dab1 (mixed CMP_BOUND): 0.0 < until < lead_h killed (rc=1); lead_h >= 0.0 equivalent (probe rc=0, 0 < until <= 0 unsatisfiable); 0.0 <= until <= lead_h equivalent (probe rc=0; line 69 returns inside open windows and hours_until_next_window filters strictly t > utc_instant(now), probed across edge timestamps).
  - pump_signals.py:8ec63b0c (GUARD_OFF): guards only _LOGGER.debug(...) after signals is constructed.
  - pump_signals.py:7401de12 (GUARD_OFF): guards only _LOGGER.debug(...); return sits outside branch.
  - pv.py:a09ef794 (CLAMP_DROP): for valid configs (system_efficiency > 0), line 80 np.clip(production, 0.0, config.peak_kw) clips negative irradiance to 0.0 and preserves NaN.
  - sysid.py:2035e51b (CMP_BOUND): measure-zero exact float equality boundary f_eff == _PROFILE_CHI2_95.
  - valve_store.py:5ab630c7 and 5dfd3ad3 (CMP_BOUND): at wood_temp < flow_set and hp_temp == flow_set, both region 2 (f_w=0.0, span>=1e-6) and region 3 (hotter=0.0, hp_deficiency=0.0) yield 0.0 identically for finite inputs.
- Independently executed isolated mutated-copy probes (unmutated controls all rc=0) covering all 25 killed anchors plus all 5 equivalent operands on mixed anchors and __init__.py:4adf9e60:
  - Cycle seam: __init__.py:0f14c523 (rc=1), const.py:buffer_cooling_rate_bounds GUARD_OFF + area<0 (rc=1) / capacity<0 (rc=0), const.py:default_buffer_cooling_rate GUARD_OFF + area<0 (rc=1) / capacity<0 (rc=0), const.py:4b4b35b0 (rc=1).
  - DHW seam: disinfection.py:d1b43c40 (rc=1), optimizer.py:02e9b648 both operands (rc=1, AssertionError and IndexError).
  - Model seam: fabric_learning.py:50c45265 (rc=1), sysid.py:dd37b134 both clamps (rc=1, AssertionError and ZeroDivisionError).
  - Actuation seam: pump_schedule.py:9a1b3407 both clamps (rc=1, AssertionError and IndexError), 4b98e8f8 (rc=1), af86f618 (rc=1), f628dab1 live operand (rc=1) and two equivalent operands (rc=0).
  - Surface seam: ledger.py:af69b2ca at line 1131 (rc=1, reason:floor leaked), repairs.py:658fb997 at line 142 (uniquely anchored via anchor_sites; rc=1), valve_store.py:351c0e21 (rc=1), f37ca9ce (rc=1), cbb7802c (rc=1, ZeroDivisionError).
  - Plan seam (exact slices, full tests/features_plan.py skipped per brief): grid_fee.py:f8c4994a (rc=1), 4a974762 (rc=1), f5134440 (rc=1), plan_slots.py:2f58e31c (rc=1), fa4c72ca (rc=1), pv.py:f9c2c53d (rc=1), 6e3ed97d CMP_BOUND (rc=1) and GUARD_OFF (rc=1), 032d7707 (rc=1).

Blockers: none

Notes (non-blocking):
- Commit message says "(39 sites)" and mentions removing grid_fee.py:0949ca40; after rebasing onto 5611498b4ebc (which already removed grid_fee.py:0949ca40), the diff removes 38 rows (218 -> 180). BODY.md states this accurately.
- BODY.md quotes pre-rebase --routing (173 open, 170 routed, 3 unrouted); at head on 5611498b4ebc it is 180 open, 170 routed, 10 unrouted (0 past 3 d).
- tests/features_surface.py R11-SCEN-14b (connect branch, repairs.py:145, anchor #2) does not assert the return value of async_step_confirm; 658fb997 itself uniquely anchors line 142 (decline branch), which is killed by line 8048.
- In ledger.py:freeze_month_report (af69b2ca, line 1131), month_summary() (line 779) already filters scenario_ lines, so reason:floor leaking into rep["lines"] is what kills BOOLOP at line 1131.
- tests/features_freeze.py does not exist; ran dev/audit/harnesses/features_freeze.py --check.
- Full tests/features_plan.py was skipped here per brief; exact-slice probes verified all 9 plan-seam anchors, and CI runs the full script.
- pv.py:a09ef794 equivalence assumes config.system_efficiency > 0 (as noted in the triage reason; -inf * 0.0 would yield NaN vs 0.0).
