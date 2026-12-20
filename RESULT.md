head=feba6d3730121ffef2cda6d29cc6dfab9cd28a2b
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=627c6cf8b6b0386acccc1cb5650a7312f63b282b
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 137 steps
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
stress-alone rc=1 (rerun alone under gate lock; homeassistant + typing pins installed)
VERDICT: FAIL

## run.sh log tail (rc=1)
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 93a8170c3dcef67257f9d7cf7b89527f67badcf8
       7s  python3 tests/closure.py selftest
    1662s  python3 tests/features.py
    1215s  python3 tests/features_plan.py
      92s  python3 tests/features_surface.py
      59s  python3 tests/features_inputs.py
      43s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       2s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1455s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     253s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      38s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
      76s  python3 tests/cycle_lane.py
      37s  python3 tests/structure.py
      28s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     135s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     728s  python3 tests/env_drift.py --all 93a8170c3dcef67257f9d7cf7b89527f67badcf8
    2691s  python3 tests/arch_score.py
      87s  python3 tests/arch_score_head.py
     252s  python3 tests/validate.py
     150s  python3 tests/edge.py
     128s  python3 tests/backtest.py
     361s  python3 tests/boost_drift_replay.py
     441s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     237s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      11s  node tests/card_drift.mjs 93a8170c3dcef67257f9d7cf7b89527f67badcf8
    1022s  python3 tests/stress.py
     205s  python3 tests/harness_headers.py
    6393s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
rc=1

## stress alone tail (rc=1)
  winter/tariff                      RSS peak   161.9 MiB, attributable   0.2 MiB, traced   2.3 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   161.9 MiB, attributable   0.2 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   161.9 MiB, attributable   0.2 MiB, traced   2.3 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   161.9 MiB, attributable   0.2 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   161.9 MiB, attributable   0.2 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   162.1 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   162.1 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   162.1 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   162.1 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   162.1 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   162.1 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   162.1 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39032 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 120.4 s of solver CPU against 1.7 s of reference CPU = 69.48x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [120.4 s of solver CPU vs 1.7 s of reference CPU = 69.48x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.22x (352x x 1.1 wobble), sweep budget 0.99x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 123 STRESS CHECKS FAILED

METER started=2026-12-20T20:31:43Z finished=2026-12-20T23:28:23Z wall_s=10600 logs_bytes=2153950 model=claude-haiku-5-5
