head=27de281a295b5c6eab9898dc1331e1bb68c5778d
target=HEAD
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=705863864fa9c488aa7cefecca143a541451abb3
run.sh rc=1 MODE: SCOPED -- 42 script(s) run, 2 scoped out. (1 TEST SCRIPT FAILED: tests/stress.py)
selftests rc=0 (first pass rc=1: prepr open-pr pr-args beatd update-pr, replay fault: scope list not written; re-run after launch rc=0; after-gate app-approval verdict-bus rc=0; 83 selected + 2 deferred)
structure rc=0 policy_lint rc=0 brief_lint rc=0 owed-reds rc=0
closure-no-copies rc=0
stress-alone rc=1 (re-run alone under gate_lock; 1 of 133 checks FAILED: whole sweep 72.77x vs 68.54x budget)
VERDICT: FAIL

NOTES
- Head tested: 27de281a (unpushed, per the brief's override), merged with origin/main ed93672c. Pull request not touched.
- Harness-time-bound rule not applied: harness_headers.py passed; the only failing check is tests/stress.py.
- Replay fault: the first self-test pass did not write selftest-scope.txt, so the five waiter steps found no bg status. Fixed by writing the scope list and re-running launch plus those five; all passed.
- ADDENDUM comms (seat_comms.sh, fetched by sha) not run: it is a remote script that takes inbox commands; not needed for this result.
- Model identity withheld from this artifact per repository rule.

########## run.sh last 60 lines ##########

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ed93672c04138000de371b57df5c5c09f228bab3
       5s  python3 tests/closure.py selftest
    1755s  python3 tests/features.py
    1271s  python3 tests/features_plan.py
      76s  python3 tests/features_surface.py
      45s  python3 tests/features_inputs.py
      62s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1450s  python3 tests/entities.py
      18s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     466s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      41s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     213s  python3 tests/cycle_lane.py
      50s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     160s  python3 tests/finite_boundary.py
      77s  python3 tests/class_ratchet.py
      10s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     600s  python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3
    2419s  python3 tests/arch_score.py
     101s  python3 tests/arch_score_head.py
      85s  python3 tests/validate.py
      99s  python3 tests/edge.py
     129s  python3 tests/backtest.py
     316s  python3 tests/boost_drift_replay.py
     480s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     233s  node tests/card.mjs
       9s  node tests/card_drift.mjs ed93672c04138000de371b57df5c5c09f228bab3
     966s  python3 tests/stress.py
     230s  python3 tests/harness_headers.py
    6970s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

########## stress-alone last 60 lines ##########
  winter_extreme/1z/dhw              RSS peak   126.7 MiB, attributable   0.2 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   126.7 MiB, attributable   0.2 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   126.7 MiB, attributable   0.2 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   126.7 MiB, attributable   0.2 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   126.7 MiB, attributable   0.2 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   126.8 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   126.8 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   126.8 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39466 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.11 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 33.8 B/solve over 60 solves; 2173.5 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 131.1 s of solver CPU against 1.8 s of reference CPU = 72.77x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [131.1 s of solver CPU vs 1.8 s of reference CPU = 72.77x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.01x (352x x 1.1 wobble), sweep budget 0.94x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 133 STRESS CHECKS FAILED

TOKENS input_tokens=262 output_tokens=76218 cache_creation_input_tokens=284660 cache_read_input_tokens=12037036 turns=131
METER started=2026-12-23T16:08:51Z finished=2026-12-23T18:41:52Z wall_s=9181 logs_bytes=3079855 model=withheld
