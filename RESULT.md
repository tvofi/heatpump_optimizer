head=b570a55da75661b9d9bc6a610a07a7251110a6a1
target=HEAD
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=bbdde30a2f7a0ff61152adae55d9aed67dd9c4cd
run.sh rc=1 MODE: SCOPED -- 41 script(s) run, 3 scoped out. FAILED: tests/features.py (1 of 6487 FEATURE CHECKS FAILED; AttributeError at custom_components/heatpump_optimizer/pump_arbiter.py:1492, 'types.SimpleNamespace' object has no attribute 'mode'); tests/stress.py (1 of 133 in the gate run; solo re-run rc=1, 2 of 133: CPU-cost ratio checks)
selftests rc=0 92 steps logged (scope, launch, then the diff-selected instrument-self-tests steps incl. app-approval and verdict-bus after run.sh); 91 rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
NOTE: seat_comms.sh (comms addendum) not run: it pushes heartbeat refs to origin every 10 minutes and obeys inbox commands; liveness only, not needed for this verdict.
NOTE: the features.py failure is in code this PR changes: _leased now calls manual_plan.space_held; the HASTUB_TZ subprocess check passes a SimpleNamespace without a mode attribute. Not compared against main.
NOTE: stress.py solo re-run was done under lease label ciproxy; 2 of 133 failed (solve cost 417x reference on shoulder/tariff+pv+cycle; sweep 68.72x vs budget 68.54x).

--- last 60 lines of gate run log (a-run.log, run.sh rc=1) ---

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ed93672c04138000de371b57df5c5c09f228bab3
       5s  python3 tests/closure.py selftest
    1368s  python3 tests/features.py
     800s  python3 tests/features_plan.py
      73s  python3 tests/features_surface.py
      41s  python3 tests/features_inputs.py
      55s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1252s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     448s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      35s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
     187s  python3 tests/cycle_lane.py
      49s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
      11s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      16s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     158s  python3 tests/finite_boundary.py
     101s  python3 tests/class_ratchet.py
      13s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     497s  python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3
      75s  python3 tests/arch_score_head.py
      45s  python3 tests/validate.py
     108s  python3 tests/edge.py
     143s  python3 tests/backtest.py
     332s  python3 tests/boost_drift_replay.py
     273s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     177s  node tests/card.mjs
       6s  node tests/card_drift.mjs ed93672c04138000de371b57df5c5c09f228bab3
    1027s  python3 tests/stress.py
     260s  python3 tests/harness_headers.py
    5964s  TOTAL (3 lane(s))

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

2 TEST SCRIPT(S) FAILED

--- last 60 lines of stress.py solo log (stress-alone.log, rc=1) ---
  winter_extreme/1z/dhw              RSS peak   111.4 MiB, attributable   0.0 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   111.4 MiB, attributable   0.0 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   111.4 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   111.4 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   111.4 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   111.4 MiB, attributable   0.0 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   111.4 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   111.4 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39469 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 57.9 B/solve over 60 solves; 2083.2 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.0 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 141.2 s of solver CPU against 2.1 s of reference CPU = 68.72x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [141.2 s of solver CPU vs 2.1 s of reference CPU = 68.72x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.09x (352x x 1.1 wobble), sweep budget 1.00x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

2 of 133 STRESS CHECKS FAILED

TOKENS input_tokens=258 output_tokens=60978 cache_creation_input_tokens=186711 cache_read_input_tokens=12805272 turns=127
METER started=2026-12-23T16:16:58Z finished=2026-12-23T18:33:14Z wall_s=8176 logs_bytes=3070870 model=claude-haiku-5-5
