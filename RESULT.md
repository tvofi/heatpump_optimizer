VERDICT: INCOMPLETE
head=8846b9404fddc30afd8907abf46436edc0d83bc1
box=ciproxy-d-red-list-8846b940-1 (box 1 of 2)
tree=e6448691b4409e23c8ef2ccfae713411a451f650
GOLDEN_REF=origin/main  GOLDEN_MODE=strict (run.sh default)  PYTHONPATH=tests/hastub
pool: run.sh default order, 47 invocations less tests/entities.py and tests/stress.py = 45; box 1 takes the first 23 (odd split).

== backtest.py at three bare trees: check 'storage pays where the spread is wide, beyond any arm asymmetry'
  8846b9404fddc30afd8907abf46436edc0d83bc1: ok   storage pays where the spread is wide, beyond any arm asymmetry
  8846b9404fddc30afd8907abf46436edc0d83bc1: ALL 25 BACKTEST CHECKS PASSED rc=0
  5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
  5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: 1 of 25 BACKTEST CHECKS FAILED rc=1
  2d960d090165f03f968d9f9980b2b1939ec28733: ok   storage pays where the spread is wide, beyond any arm asymmetry
  2d960d090165f03f968d9f9980b2b1939ec28733: ALL 25 BACKTEST CHECKS PASSED rc=0

== planned scripts (rc / seconds)
  env_drift_claims rc=0 seconds=1
  closure_selftest rc=0 seconds=4
  features rc=0 seconds=1142
  features_plan rc=1 seconds=738
  features_surface rc=0 seconds=85
  features_inputs rc=0 seconds=52
  features_model rc=0 seconds=140
  features_actuation rc=0 seconds=76
  features_cycle rc=0 seconds=1
  features_dhw rc=1 seconds=8
  block_duty rc=0 seconds=15
  boost_duration rc=0 seconds=1
  doc_claims rc=0 seconds=286
  md_tables rc=0 seconds=1
  wood_advisor rc=0 seconds=0
  config_flow_steps rc=0 seconds=35
  assistant rc=0 seconds=4
  cycle_lane rc=0 seconds=128
  structure rc=2 seconds=127
  typing_ruler rc=1 seconds=25
  ha_contract rc=0 seconds=0
  manual_plan rc=0 seconds=16
  open_meteo rc=0 seconds=0

== FAIL lines (each with the 3 lines after it)

== last 40 lines of every script with rc != 0
[features_plan]
    |   ok   past the end of a short list a price, a space power and a hot-water power each count as 0, never an error
    |   ok   a plan with no step publishes two empty plans and an empty schedule
    |   ok   the coordinator hands over its own step, plant, tank record, running action and cooling mode
    |   ok   a payload with no solve carries a solved one's keys, why_now aside, each inert but the running action's hot water
    |   ok   D9-s2-01: a solved payload at the default horizon is under 50,000 bytes and carries each planned step's time once
    |   ok   D9-s2-01: the horizon's columns are the declared ones and each is as long as the plan
    |   ok   D9-s2-01: a plan with no hot water publishes no hot-water schedule row, and 0.0 kW in the schedule
    |   ok   D9-s2-01: a hot-water plan with no tank temperature publishes every schedule row, at 0.0 degrees
    |   ok   D9-s2-01: the schedule ends with its shortest series, and a plan shorter than its steps raises nowhere
    |   ok   D9-s2-01: the diagnostics count the plan's steps for each channel, and none before a plan
    |   ok   D9-s2-01: before a plan the four row lists are empty
    |   ok   loading the published plan loads neither Home Assistant, the coordinator, the accuracy record nor the solver; loading the solver is seen by the same reading
    | 
    | -- R12-SEAM-solver-tank-credit: a tank's heat is priced over its span, the reference opens settled
    |   ok   a price spread that pays for storage still charges a valved house's tank, and a flat price does not
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water False)
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water True)
    |   ok   a two-floor held state reads the first step's weather alone, a quarter hour by default, its room the floors' area mean
    |   ok   a held-start solve of a two-floor house starts from its settled floors
    |   ok   null: a one-zone house, and a two-floor house needing no heat, hold the level state bit for bit
    |   ok   a two-floor house needing under a kilowatt still opens settled
    |   ok   the hot-water tank settles at what charging it cost, a credit and a charge alike
    |   ok   the buffer settles over its span up to its cap, between whole degrees too
    |   ok   null: a tank too small to plan around keeps the COP of its cap
    |   ok   the span price is the integral of 1 / COP: exact where 1 / COP is linear, signed, zero on no span
    | 
    | -- R12-SEAM-solver-tank-credit: a combi store serves the hot water wherever a plan can
    |   ok   a serving arm runs from the entry state and the shipped plan on a combi store that misses any hot water, a second that solves again only where a miss is left; the lowest ships and leaves its state
    |   ok   a plan the serving arm already made runs only the arm that solves again, and none where it serves
    |   ok   the space solve's shortfall is every kelvin under the requirement at the ranking's price, no dead band; the initial tank and a warmer step pay nothing; none asked, none priced
    | Traceback (most recent call last):
    |   File "<HOME>/w/8846b9404fddc30afd8907abf46436edc0d83bc1/tests/features_plan.py", line 10718, in <module>
    |     _cbs_ex = [_cbs_exchange(m, None) for m in ((9.0, 5.0, 1.0, 3.0), (0.0, 5.0, 1.0, 3.0), (2.0, 2.0, 2.0, 2.0))]
    |                ~~~~~~~~~~~~~^^^^^^^^^
    |   File "<HOME>/w/8846b9404fddc30afd8907abf46436edc0d83bc1/tests/features_plan.py", line 10708, in _cbs_exchange
    |     got = _dsp_om._combi_flux_exchange(opt, mock.MagicMock(dt=0.25), planner, zero, zero.copy(), zero, 5.0)
    |   File "<HOME>/w/8846b9404fddc30afd8907abf46436edc0d83bc1/custom_components/heatpump_optimizer/optimizer.py", line 1978, in _combi_flux_exchange
    |     levels.builds = planner.builds
    |                     ^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'builds'
[features_dhw]
    |   ok   a lost disinfection switch that reads on again takes its repair down (observe, switch.al_new configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (observe, switch.al_new configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (observe, None configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (observe, None configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (observe, None configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (observe, None configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (control, switch.al_old configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads off again takes its repair down (control, switch.al_old configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (control, switch.al_old configured, restarted=False): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a lost disinfection switch that reads on again takes its repair down (control, switch.al_old configured, restarted=True): on is turned off, off is left alone; null: while it has no state the repair stands and nothing is saved or written (#4464)
    |   ok   a stored lost record keeps its entity ids and drops the rest; a malformed one reads as none
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   a switch lost twice is one record and one repair
    |   ok   a guard whose record was never read saves nothing while it owns no switch
    | heatpump_optimizer_al_dis_slab_state: stored instant 2026-01-10T07:40:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | Disinfection switch switch.al_old has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    |   ok   every field of the document that keeps a lost switch is declared
    |   ok   recover owns again only a switch that reads on, and that once; one still unread stays lost
    | 
    | 1 of 81 FEATURE CHECKS (DHW SEAM) FAILED
[structure]
    |   ok   dead_nested_functions 0 <= 0 [PR-local row: main at merge base 6f2a57ea021b; the table says 0]
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 1 <= 1
    |   ok   functions_cc_over_15 24 <= 24
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 768 <= 825 [PR-local row: main at merge base 6f2a57ea021b; the table says 769]
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 6823 <= 6823
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 11 <= 11
    |   ok   methods_over_200 6 <= 6
    |   gain module_excess_loc 19924 (budget 19930, -6; not yet recorded -- see below)
    |   ok   name_kept_members 35 <= 35
    |   ok   seam_cut_total 402 <= 402
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   class_excess_loc                        15460        15458         -2  BETTER (lower is better)
    |   module_excess_loc                       19930        19924         -6  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   Run this, and commit the result with this change:
    | 
    |       python3 tests/structure.py --record
    | 
    |   Then say in the COMMIT message which rows moved and why -- the
    |   history of main keeps a commit message, never a PR body.
    | 
    | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
    | Nothing here is a violation. Run the command above, commit the
    | table with this change, and say in the commit which rows moved.
[typing_ruler]
    | 
    | === typing ruler, source-only (no toolchain needed) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   type_ignores did not grow
    |   ok   the typing job's hashed lock installs the recorded pins
    |   ok   no mypy configuration exists to suppress error codes from
    |   ..   census recorded  [0 errors across 0 codes at d8c47a7b02be]
    |   ok   guard 5: a failing pinned run reddens a check here
    |   ok   guard 5: a passing pinned run does not
    |   ok   guard 5: guard 2 refuses an unpinned interpreter rather than measuring
    |   ok   the budget barrier refuses every non-finite or malformed count
    |   ok   and both lanes refuse a NaN budget before comparing
    |   ok   the lock check refuses a lock that disagrees with the budget
    |   ok   guard 5: unset prints how to enable it and fails nothing
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   ok   mypy is pinned at 2.4.1
    |   ok   homeassistant-stubs is pinned at 2026.9.3
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   ok   every third-party requirement is installed
    |   ok   mypy exited 0 or 1 (clean, or errors found)
    |   ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/
    | 
    | ########## errors by module (reported, not ratcheted) ##########
    |   optimizer.py                        1
    |   FAIL errors did not grow  [recorded 0, measured 1 (+1)]
    |   FAIL by_code[no-any-return] did not grow  [recorded 0, measured 1 (+1)]
    |   ok   type_ignores did not grow
    | 
    | 2 of 10 typing-ruler checks FAILED
    |   FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    | 
    | 1 of 12 typing-ruler source checks FAILED
VERDICT: INCOMPLETE
