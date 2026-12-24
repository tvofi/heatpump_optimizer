VERDICT: INCOMPLETE
head=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
target=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=1f4ccc3a923f58d0ec276c755fd4b583d6d0cf5e
planned commands (rc or NOT RUN):
  env_drift install-merge-driver: rc=0
  git merge origin/main: rc=0
  structure.py: rc=0
  class_ratchet.py: rc=0
  features_model.py: rc=0
  features_cycle.py: rc=0
  features_inputs.py: rc=0
  features_plan.py: rc=0
  features.py: rc=1
  entities.py: rc=0
  guard_pins.py: rc=0
  run.sh GATE_SCOPE=auto GOLDEN_MODE=drift: rc=1
  derive_closures rc: rc=0
  closure-check rc: rc=0
  mutation_table.py: rc=1
  stress.py: rc=1
  wave: check-wave-script.mjs: rc=0
  wave: agreement_py: rc=0
  wave: agreement.mjs --py-json: rc=0
  wave: agreement.mjs --self-test: rc=0
  wave: fold_ledger --self-test: rc=0
  wave: fold_ledger check: rc=0
  policy-docs: policy_lint --hooks: rc=0
  policy_lint.mjs: rc=0
  selftest: selftest_wiring: rc=0
  selftest: selftest_scope --self-test: rc=0
  selftest: alert_list_mutants --self-test: rc=0
  selftest: friction_issues --self-test: rc=0
  closure.py no-copies: rc=0
commands run:
env_drift install-merge-driver rc=0
git merge origin/main rc=0
structure.py rc=0
class_ratchet.py rc=0
features_model.py rc=0
features_cycle.py rc=0
features_inputs.py rc=0
features_plan.py rc=0
features.py rc=1
entities.py rc=0
guard_pins.py rc=0
run.sh GATE_SCOPE=auto GOLDEN_MODE=drift rc=1
derive_closures rc rc=0
closure-check rc rc=0
mutation_table.py rc=1
stress.py rc=1
wave: check-wave-script.mjs rc=0
wave: agreement_py rc=0
wave: agreement.mjs --py-json rc=0
wave: agreement.mjs --self-test rc=0
wave: fold_ledger --self-test rc=0
wave: fold_ledger check rc=0
policy-docs: policy_lint --hooks rc=0
policy_lint.mjs rc=0
selftest: selftest_wiring rc=0
selftest: selftest_scope --self-test rc=0
selftest: alert_list_mutants --self-test rc=0
selftest: friction_issues --self-test rc=0
closure.py no-copies rc=0
FAIL run.sh GATE_SCOPE=auto GOLDEN_MODE=drift rc=1: command failed; last 40 lines of its log follow:
     174s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     135s  python3 tests/finite_boundary.py
      76s  python3 tests/class_ratchet.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     206s  python3 tests/env_drift.py --all origin/main
     109s  python3 tests/arch_score_head.py
      50s  python3 tests/validate.py
      62s  python3 tests/edge.py
      98s  python3 tests/backtest.py
     288s  python3 tests/boost_drift_replay.py
     279s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     176s  node tests/card.mjs
       5s  node tests/card_drift.mjs origin/main
     818s  python3 tests/stress.py
     211s  python3 tests/harness_headers.py
    5458s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
FAIL mutation_table.py rc=1: command failed; last 40 lines of its log follow:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL: return matrix
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: if len({group.group_id for group in groups}) != len(groups):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF: if len(set(rooms)) != len(rooms):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND: if len(rooms) > ZONE_GROUPS_MAX:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF: if len(rooms) > ZONE_GROUPS_MAX:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2: if not 0.0 < total < math.inf:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: if not 0.0 < total < math.inf:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2: if not isinstance(payload, (list, tuple)) or not 1 <= len(payload) <= ZO
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF: if not isinstance(payload, (list, tuple)) or not 1 <= len(payload) <= ZO
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF: if not isinstance(item, Mapping):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: if lost := _lost_keys(item, back):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL: return tuple(groups)
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP: if wood_tank and any(group.bypasses_valve for group in groups):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: if wood_tank and any(group.bypasses_valve for group in groups):
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF: if room_entities is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF: if unknown:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL: return groups
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF: if not p.two_zone_enabled:
    ADDED UNPINNED custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL: return upper, lower
MUTATION TABLE REFUSED -- 617 unpinned site(s) against 539 at the ratchet base origin/main, 79 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base 29be5a78490e575a46c17cc2798f3d868a6f12c8` records every one a driver kills.
    custom_components/heatpump_optimizer/__init__.py:157 GUARD_OFF: if payload is None or stamped_at is None:
    custom_components/heatpump_optimizer/__init__.py:166 CMP_BOUND: if age_min > interval_minutes:
    custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/away.py:40 GUARD_OFF: if TYPE_CHECKING:
    custom_components/heatpump_optimizer/away.py:61 CONST: RECOVERY_MARGIN_HOURS = 1.0
    custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0
FAIL stress.py rc=1: command failed; last 40 lines of its log follow:
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 108.7 s of solver CPU against 1.6 s of reference CPU = 69.36x; same-host sweep CPU: 108.7 s vs baseline 113.6 s = 0.9569x over 54 scenario(s); factor is 1.414x (reference ratio 69.36x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.19x (352x x 1.1 wobble), sweep budget 0.99x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 136 STRESS CHECKS FAILED
