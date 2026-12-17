head=c61608198765ebd96a7cc877d91595376959d3d8
target=c61608198765ebd96a7cc877d91595376959d3d8
main=266f81f4cfac90d32bb953263ba4eaea495c81c7
merged-tree=161942b85c8dfdd22c4eab623b069f22fbc00383
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself)
selftests rc=0 50 steps selected by selftest_scope.py (launch step first, one RUNNER_TEMP), all passed; replay printed 'REPLAY-DONE fails:' (none), bg_unread clean
structure rc=0
policy_lint rc=0 brief_lint rc=0 (first brief_lint try hit my 200 s timeout under load, rc 124; re-run alone rc 0)
closure-no-copies rc=0
VERDICT: FAIL

owed-reds (print only) rc=0: see log, not a check

## Only failure: tests/stress.py (the sweep's CPU-cost budget). Failed in run.sh's alone-on-the-box slot and again in my own alone re-run.
run.sh: 1 of 123 STRESS CHECKS FAILED (python3 tests/stress.py, 640s); 1 TEST SCRIPT(S) FAILED; no other FAIL line.
Alone re-run rc=1 (PYTHONPATH tests/hastub set, nothing else running, gate lease held):
178:  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [106.3 s of solver CPU vs 1.5 s of reference CPU = 70.28x, over the 68.54x budget]
213:1 of 123 STRESS CHECKS FAILED
Run.sh's stress FAIL lines:
100:  [20:58:52] FAILED python3 tests/stress.py (640s)
13065:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
22530:  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [105.1 s of solver CPU vs 1.5 s of reference CPU = 69.37x, over the 68.54x budget]
22565:1 of 123 STRESS CHECKS FAILED
22566:>>> FAILED: python3 tests/stress.py

## tail -60 of run.log
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 266f81f4cfac90d32bb953263ba4eaea495c81c7
       6s  python3 tests/closure.py selftest
    1526s  python3 tests/features.py
     999s  python3 tests/features_plan.py
      68s  python3 tests/features_surface.py
      34s  python3 tests/features_inputs.py
      20s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1146s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     227s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      34s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      72s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     122s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     484s  python3 tests/env_drift.py --all 266f81f4cfac90d32bb953263ba4eaea495c81c7
    2323s  python3 tests/arch_score.py
      68s  python3 tests/arch_score_head.py
      66s  python3 tests/validate.py
      72s  python3 tests/edge.py
     103s  python3 tests/backtest.py
     410s  python3 tests/boost_drift_replay.py
     407s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     180s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs 266f81f4cfac90d32bb953263ba4eaea495c81c7
     640s  python3 tests/stress.py
     161s  python3 tests/harness_headers.py
    5173s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
## tail -60 of stress2.log
  winter/tariff                      RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   112.3 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   112.3 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   112.3 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   112.3 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   112.3 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   112.3 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   112.3 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39796 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 106.3 s of solver CPU against 1.5 s of reference CPU = 70.28x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [106.3 s of solver CPU vs 1.5 s of reference CPU = 70.28x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded sol
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.22x (352x x 1.1 wobble), sweep budget 0.98x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
TOKENS input_tokens=230 output_tokens=32075 cache_creation_input_tokens=215663 cache_read_input_tokens=9533368 turns=118
METER started=2026-12-17T19:31:42Z finished=2026-12-17T21:17:16Z wall_s=6334 logs_bytes=2701833 model=claude-sonnet-5-5
