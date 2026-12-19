head=603a640fbd1774da3c34dac1229704881acca919
target=603a640fbd1774da3c34dac1229704881acca919
main=734967f4b4c46e93318711bd9c53f6f3cd439a50
merged-tree=ca15465743ec21414313772f7667be19b78fd7a3
run.sh rc=1   MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 83 selected steps replayed from the merged worktree (launch first, then each selected step, then unread); every step rc 0, none failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Failing in run.sh: tests/stress.py and tests/harness_headers.py (the two leased scripts).
Alone re-run under gate_lock (nothing else running, PYTHONPATH=tests/hastub as run.sh sets): stress.py rc=1, harness_headers.py rc=1.
(An earlier alone attempt without tests/hastub on PYTHONPATH failed on 'No module named homeassistant': my replay's fault, discarded.)
stress.py FAIL (same in run.sh, reproduces alone): production calls grew past the 1.05x allowance on an unchanged plan, work counts at 1.000x:
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [light_new/shoulder: 655915 production calls against the baseline's 620392 = 1.057x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +31231, valve_store.py +3897, dhw_planner.py +391); summer/1z/dhw: 327073 production calls against the baseline's 285326 = 1.146x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +36509, valve_store.py +4939, dhw_planner.py +295); summer/1z/dhw/fuse-cap: 344576 production calls against the baseline's 299610 = 1.150x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +39034, valve_store.py +5158, dhw_planner.py +770); summer/2z/dhw: 328107 production calls against the baseline's 285970 = 1.147x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +36896, valve_store.py +4942, dhw_planner.py +295); summer/2z/dhw/pin-off: 329547 production calls against the baseline's 287410 = 1.147x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +36896, valve_store.py +4942, dhw_planner.py +295); summer/2z/space/wood-two-tank: 438476 production calls against the baseline's 414444 = 1.058x on work the counts vouch at 1.000x, over the 1.05x allowance (valve_store.py +13255, thermal_model.py +10773, const.py +3); typical_slab/winter: 509864 production calls against the baseline's 436584 = 1.168x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +63059, valve_store.py +8621, dhw_planner.py +1596); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is 
harness_headers.py alone FAIL lines (the byte-identical one lists dev/audit/rounds/round4/D6/claims.* as modified: a gate run rewrites that directory, so it is likely my own gate run in this worktree, not the diff):
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
In run.sh also: FAIL a3:roster (1 registered vs 84 expected) and a3:orjson (non-finite floats) from the harness output; not re-examined.

owed-reds: rc=0 (print only)
--- last 60 lines of alone stress log
  winter/tariff                      RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.3 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.3 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   109.6 MiB, attributable   0.1 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   109.6 MiB, attributable   0.1 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   109.6 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   109.6 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   109.6 MiB, attributable   0.1 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   109.6 MiB, attributable   0.1 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   109.6 MiB, attributable   0.1 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39564 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.3 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/p
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 79.6 s of solver CPU against 1.2 s of reference CPU = 65.12x; budget is 68.54x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.33x (352x x 1.1 wobble), sweep budget 1.05x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
--- last 60 lines of alone harness_headers log
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT gatepass_plants matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT draws_per_cell matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT fitted_typical_s001 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT within10_typical_s001 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT fitted_heavy_s001 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT within10_heavy_s001 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT interval_refused_typical_s005 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT interval_refused_heavy_s005 matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT shipped_presets_armed matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT shipped_presets_gate_named matches header
  ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT unridged_fitted_typical_s001 matches header
  ok   dev/audit/rounds/round4/D9/h2_cycle.py exists
  ok   dev/audit/rounds/round4/D9/h2_cycle.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h2_cycle.py: cpu=3.1s of the 60s bound
  ok   dev/audit/rounds/round4/D9/h2_cycle.py exits 0
  ok   dev/audit/rounds/round4/D9/h2_cycle.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D9/h2_cycle.py RESULT msm_entries_per_cycle matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py exists
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h7_memory_gate.py: cpu=3.9s of the 60s bound
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py exits 0
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_recorded matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT memory_budget_factor matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT detection_target matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_attrib_rss_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=7.2s of the 60s bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
  ok   an idle child past the CPU limit is not killed by it
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

1 of 112 HARNESS HEADER CHECKS FAILED
TOKENS input_tokens=201 output_tokens=41657 cache_creation_input_tokens=272794 cache_read_input_tokens=7007427 turns=104
METER started=2026-12-19T00:55:35Z finished=2026-12-19T02:12:16Z wall_s=4601 logs_bytes=3121723 model=claude-sonnet-5-5
