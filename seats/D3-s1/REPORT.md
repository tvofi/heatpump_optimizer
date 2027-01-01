# D3-s1, round 13: test-suite gaps in the solver and coordinator files

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 3270 mutants in 12 files; 3138 have a verdict, 132 do not.

## Findings

| id | severity | what | number |
|---|---|---|---|
| D3-s1-01 | medium | 32 mutants are recorded killed by a check script that stays green on them | 32 mutants |
| D3-s1-02 | medium | No check notices when a refused price token stops opening the sign-in flow | 0 sign-in flows started with the mutant (1 without) |
| D3-s1-03 | medium | The non-finite price-row guard has no check: the test uses inf, which the size bound also drops | 2 price rows kept with the mutant (1 without) |
| D3-s1-04 | low | One case span is 15,503 lines and 78.5 % of entities.py's recorded time, forced by every file here | 15503 source lines in the largest span |

Each finding's mechanism, harness command, perturbation and control are in `REPORT.json`.
Findings 02 and 03 are pre-screened candidates: the quiet window's full gate confirms them. Whole scripts run on disk
with those two mutants, all green: config_flow_steps.py, cycle_lane.py, debug_collect.py, features.py, finite_boundary.py, setup_check.py, solar_alignment.py, structure.py.

## Method

1. `inventory.json`: every site of `enumerate.py d3-sites` in the seat's cells, one row per mutant. The ledger has one row per line, so two mutants of a line share a row; here each has its own verdict.
2. `fork_drive.py` runs a check script section by section, unmutated. At the start of a section it forks, swaps the mutated function in and runs that section. A failing check is a kill. Recompiled original code is the control.
3. `tests/golden.py` is driven the same way against the baseline capture `env_drift.py` cached, with that gate's own comparison.
4. `whole_drive.py` and `disk_confirm.py` run scripts whole; the second writes the mutant to disk in a throw-away worktree.

Limit: a check that solves in the worker process reads the unmutated file, so step 2 can miss a kill there, never invent one.
Every row of finding 01 was therefore confirmed on disk. typing_ruler.py is red on this box unmutated (29 errors); a mutant counts as caught there when the error count grows.

## Tally

```
RESULT mutants=3270
RESULT killed=2925 mutants
RESULT unnoticed=213 mutants
RESULT unsettled=132 mutants
RESULT false_kill_records=32 mutants (31 rows)
   by script {'tests/features.py': 5, 'tests/guard_pins.py': 12, 'tests/plan_view.py': 3, 'tests/features_dhw.py': 4, 'tests/optimality.py': 2, 'tests/features_model.py': 5, 'tests/structure.py': 1}
RESULT documented_equivalent_twins=4 mutants
RESULT false_and_unnoticed=20 of 32
   16 coordinator.py 396 GUARD_OFF tests/features.py | unnoticed  | if False:
   144 coordinator.py 1644 GUARD_OFF tests/features.py | unnoticed  | if False:
   396 coordinator.py 4511 GUARD_OFF tests/features.py | unnoticed  | if False:  # D10-s1-03: Home Assistant stops retrying and asks for a token
   998 dhw_planner.py 1005 CLAMP_DROP tests/guard_pins.py | killed tests/golden.py::legionella_due: env_drift legionella_due | requirement = (owed).view(Requirement)
   1020 dhw_planner.py 1334 BOOLOP tests/plan_view.py | unnoticed  | if space_demand is not None or p_total_max is not None:
   1022 dhw_planner.py 1342 CLAMP_DROP tests/guard_pins.py | unnoticed  | energy_max = (dhw_heat_kw(params, cop, reads(cop_temps), p_dhw_max, p_dhw_max + beside) * 
   1093 dhw_planner.py 1986 CMP_BOUND tests/features_dhw.py | killed tests/features_model.py::A charge gives way to a block that holds the hour, in every solve: a missed hour is served though a step hours later ends some hundredths of a kelvin colder, own tank or combi | if last is not None and k == last[0] and float(temps[k + 1]) < last[3]:
   1094 dhw_planner.py 1986 GUARD_OFF tests/features_dhw.py | killed tests/features_model.py::A charge gives way to a block that holds the hour, in every solve: a missed hour is served though a step hours later ends some hundredths of a kelvin colder, own tank or combi | if False:
   1096 dhw_planner.py 2001 CMP_BOUND tests/features_dhw.py | killed tests/features_plan.py::The work limit counts what one start after the other runs: starts side by side ship the plan of one after the other and spend the same of the work limit, where starts ran twice and where one turne | if j < blocked.get(k, -1):
   1097 dhw_planner.py 2001 GUARD_OFF tests/features_dhw.py | killed tests/features_plan.py::The work limit counts what one start after the other runs: starts side by side ship the plan of one after the other and spend the same of the work limit, where starts ran twice and where one turne | if False:
   1111 dhw_planner.py 2068 GUARD_OFF tests/optimality.py | killed tests/features_plan.py::The work limit counts what one start after the other runs: starts side by side ship the plan of one after the other and spend the same of the work limit, where starts ran twice and where one turne | if False:
   1133 flow_lift.py 186 GUARD_OFF tests/features_model.py | unnoticed  | if False:
   1274 optimizer.py 186 RETURN_DEL tests/plan_view.py | killed tests/features_plan.py::minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859): #4655: no whole solve books a heating draw its legs do not serve, over two climates, a clamped and a modulating pump, one and  | pass
   1415 optimizer.py 1073 CLAMP_DROP tests/guard_pins.py | killed tests/features_plan.py::Zone groups: the comfort figures a group stores (R12-NZONE-SOLVER): the sag's search opens at the coldest target where outdoors is warmer than it | held_at, unreachable, (outdoor), warmest)
   1438 optimizer.py 1252 CONST tests/optimality.py | killed tests/golden.py::valve_storage_low_target: env_drift valve_storage_low_target | _DEEP_LOW_ENERGY_START_FRACTION = 0.4
   1474 optimizer.py 1563 CMP_BOUND tests/features_model.py | unnoticed  | if self.cap is None or evaluations <= self.cap:
   1477 optimizer.py 1570 GUARD_OFF tests/guard_pins.py | killed tests/golden.py::cool_rainy_summer: env_drift cool_rainy_summer | if False:
   1543 optimizer.py 1950 CMP_BOUND tests/guard_pins.py | unnoticed  | if abs(ref_right - ref_left) >= 1e-9:
   1544 optimizer.py 1950 GUARD_OFF tests/guard_pins.py | killed tests/features_plan.py::D14-s3-02: the solve an unload cancels, and the forecast both solve builds hand the solve: clamped caps V3: a repaired buffer cap is 0 or at least p_min, none of the plan in (0, p_min), and the re | if False:
   1804 optimizer.py 4407 CLAMP_DROP tests/structure.py | killed tests/features.py::#2257 — the what-if's steady-start estimator: raise IndexError: index 96 is out of bounds for axis 0 with size 96 | n_steps = (len(prices))
   1933 optimizer.py 5419 GUARD_OFF tests/plan_view.py | unnoticed  | if False:
   2079 price_model.py 155 CMP_BOUND tests/guard_pins.py | unnoticed  | if low > 0.0 and high < low * (hi / lo) * (1.0 + 1e-9):
   2175 price_model.py 927 GUARD_OFF tests/features.py | unnoticed  | if False:
   2904 thermal_model.py 829 CLAMP_DROP tests/features.py | unnoticed  | return (0.3 * self.max_electrical_power)
   3084 thermal_model.py 2269 GUARD_OFF tests/features_model.py | unnoticed  | if False:
   3104 thermal_model.py 2344 CLAMP_DROP tests/guard_pins.py | unnoticed  | x = (0.0 if x < 0.0 else (1.0 if x > 1.0 else x)) if type(x) in (int, float) else ((max(fl
   3106 thermal_model.py 2344 CLAMP_DROP tests/guard_pins.py | unnoticed  | x = (0.0 if x < 0.0 else (1.0 if x > 1.0 else x)) if type(x) in (int, float) else (min((fl
   3145 thermal_model.py 2572 CLAMP_DROP tests/features_model.py | unnoticed  | frsi = (max(frsi, 0.3))
   3165 thermal_model.py 2688 CMP_BOUND tests/features_model.py | unnoticed  | if base_u < 1e-6 or capacity <= 1e-6:
   3261 thermal_model.py 3630 GUARD_OFF tests/guard_pins.py | unnoticed  | if False:
   3262 thermal_model.py 3635 GUARD_OFF tests/guard_pins.py | unnoticed  | if False:
   3264 thermal_model.py 3663 CMP_BOUND tests/guard_pins.py | unnoticed  | if q_coil >= 0.0:
RESULT gap_rows_still_unnoticed=25 of 33 mutants
RESULT triaged_equivalent_but_killed=20 of 184 mutants
```

## Resource use (CPU and wall provisional, shared box)

```
RESULT entities: sections=72 solves=5 checks=3500 cpu_s=996 solves_per_check=0.00 (cpu provisional)
      629.7 s      0 solves   528 checks  #558 D6 numeric schedule companion
      200.8 s      0 solves    21 checks  The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)
       34.5 s      0 solves    53 checks  P2: one fact, one owner (round-9 class barrier)
       24.3 s      0 solves     4 checks  R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
       16.8 s      5 solves    59 checks  Service handlers
RESULT features: sections=253 solves=383 checks=6434 cpu_s=876 solves_per_check=0.06 (cpu provisional)
      288.4 s     58 solves   280 checks  R8-P3 — one COP law, one humidity, at every planning seam (#1520, #1530)
      106.3 s      0 solves    16 checks  #1329: the sysid arm/adopt gate opens on the plants the tree ships
       93.5 s     50 solves   110 checks  R10-DUTY-SWITCH-PLANNER-PRICE: the planner prices a duty switch that stops the compressor (pull request 3420, 
       46.3 s     16 solves    62 checks  R11-OUTSIDE-HONEST-STARTS-RUNS: the start count and committed runs
       42.1 s      4 solves   118 checks  R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches
RESULT features_actuation: sections=28 solves=34 checks=623 cpu_s=64 solves_per_check=0.05 (cpu provisional)
       36.7 s     24 solves     4 checks  R12-SEAM-modes-F: what is written and published reads the band in force at its time
       11.8 s     10 solves     9 checks  R12-SEAM-modes-F — away recovery buys in the cheap hours before the return (D6-s11-14)
        3.3 s      0 solves   218 checks  R12-OWNER-POWER-SWITCH-ON-STOP: a Home Assistant stop turns the power switch back on
        2.7 s      0 solves    61 checks  R12-SEAM-cycle-lifecycle: every write in flight lands, then the unload ends the rest and restores
        2.4 s      0 solves    91 checks  R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence
RESULT features_dhw: sections=6 solves=42 checks=217 cpu_s=88 solves_per_check=0.19 (cpu provisional)
       48.3 s     11 solves    11 checks  R12-SURVIVORS-B1: dhw_planner boundary and guard checks
       32.4 s     30 solves    59 checks  R11-DHW-DISINFECTION-RETRY: a refused or reverted disinfection ON, the planned cycle block and the held boost
        6.1 s      0 solves    97 checks  R12: the disinfection cycle is held to its end
        0.7 s      1 solves    22 checks  R12-SEAM-actuation-lifecycle: a lost disinfection switch's repair goes once it reads a state again
        0.0 s      0 solves     5 checks  D2-k3-14: a ceiling draw at the floor in force, or a store two samples contradict, is not the learned top
RESULT features_inputs: sections=31 solves=0 checks=356 cpu_s=14 solves_per_check=0.00 (cpu provisional)
        9.5 s      0 solves    23 checks  room source part 2: learned surface coefficient and decay time
        1.3 s      0 solves    47 checks  R12-SEAM-actuation-feedback part 1b: the cycle's mean draw (cycle_draw)
        1.2 s      0 solves    20 checks  flow heat is measured heat, placed in the heat-pump loop and guarded by the run (R11-OWNER-FLOW-METER-HEAT)
        0.5 s      0 solves    24 checks  a COP sensor answers alone for COP evidence, and the COP learner can be turned off (R11-OUTSIDE-COP-SOURCE par
        0.3 s      0 solves    20 checks  R12-SEAM-inputs-freshness: every live input passes InputReader, and a lost one reads missing
RESULT features_model: sections=77 solves=66 checks=1199 cpu_s=339 solves_per_check=0.06 (cpu provisional)
      126.3 s      0 solves    40 checks  R12-SEAM-learners-sysid-F: the joint fit, the flow bias's evidence, the longest sample, the prior pins
       96.9 s     13 solves     6 checks  R12-SEAM-modes-F — a failed candidate never replaces a plan that solved (D5-s4-04 leads 2, 3)
       25.7 s     14 solves    11 checks  A charge gives way to a block that holds the hour, in every solve
       13.0 s     11 solves     8 checks  R12-SEAM-modes: away floors, and the recovery sized to the return (#4430, #4438, #4727)
        8.9 s      2 solves   165 checks  R12-OWNER-EMITTER-CONDUCTANCE part 2: every floor its own emitters
RESULT features_plan: sections=63 solves=538 checks=681 cpu_s=1039 solves_per_check=0.79 (cpu provisional)
      290.3 s     23 solves    27 checks  The all-off arm prices its hot water at its own walk (R11-NIGHTLY-COLD-RANK P2, #4183)
       98.3 s     23 solves    22 checks  R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
       85.6 s     99 solves    12 checks  R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source in the objective
       81.6 s     32 solves    57 checks  D14-s3-02: the solve an unload cancels, and the forecast both solve builds hand the solve
       77.3 s     65 solves    18 checks  R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies
RESULT features_surface: sections=66 solves=55 checks=1438 cpu_s=66 solves_per_check=0.04 (cpu provisional)
       22.5 s      0 solves    83 checks  R12-NZONE-LEARNER: zone groups learn their level and their shares on the coordinator's own cycle
        9.2 s     52 solves    22 checks  R12-OUTSIDE-REPORT-LEARN-WHY: why now, judged by the plan's own objective
        8.7 s      0 solves    64 checks  R11-SEAM-product-text: a refusal carries no English text (#3798)
        4.5 s      0 solves    59 checks  the zone groups' physics: any number of zones on one exact step, and in the diagram (R12-NZONE-PHYSICS)
        3.7 s      0 solves    25 checks  R11-OWNER-SETUP-PROCESS-VIEW P1: describe_setup's plant, the process view's vocabulary
RESULT golden: sections=57 solves=50 checks=0 cpu_s=122 solves_per_check=50.00 (cpu provisional)
       35.4 s      1 solves     0 checks  valve_storage_small_tank
       17.5 s      1 solves     0 checks  wood_two_tank_smart_write
        7.5 s      1 solves     0 checks  wood_coil
        7.4 s      1 solves     0 checks  valve_storage_smart_write
        7.4 s      1 solves     0 checks  wood_two_tank
RESULT guard_pins: sections=94 solves=26 checks=1151 cpu_s=27 solves_per_check=0.02 (cpu provisional)
        7.2 s      0 solves    27 checks  main:8914
        4.0 s      0 solves     8 checks  main:8953
        3.0 s      0 solves     8 checks  main:9078
        2.9 s      0 solves    61 checks  main:8932
        1.9 s      0 solves    12 checks  main:8985
RESULT total solves=1199 checks=15599 cpu_s=3629
RESULT load1=1.70
```

Wall seconds of whole scripts, four at a time (script, exit status, seconds; 124 = cut at 1700 s):

```
typing_ruler 1 30.533385200
guard_pins 0 36.544007896
plan_view 0 3.251998354
manual_plan 0 16.644652925
features_actuation 0 222.928233690
features_surface 0 155.968555737
features_cycle 0 12.596641274
features_model 0 442.506773485
finite_boundary 0 234.590261123
solar_alignment 0 3.957294247
structure 0 110.903951828
features_dhw 0 202.186077996
features_inputs 0 67.908172078
block_duty 0 26.110844791
config_flow_steps 0 70.048467184
debug_collect 0 3.506499835
deployment_shape 0 4.471338916
doc_claims 0 531.926328698
features 124 1700.080342350
validate 0 47.214081319
features_plan 0 1691.596395496
setup_check 0 58.990118536
optimality 0 276.809018920
cycle_lane 0 212.229860040
boost_drift_replay 0 338.529133694
entities 124 1700.066151642
done
```

## Non-findings

- The driver does not itself cause failures: recompiled original code in each driven section: 0 failures in all but 3 sections (golden coord_minimal, entities "#558 D6 numeric schedule companion", features "#511"); kills in those 3 are not counted. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/fork_drive.py drive <script> REACH.json dev/audit/rounds/round13/D3/s1/inventory.json OUT.jsonl`
- Most of the seat's mutants are caught by a named check: 2925 of 3270. `python3 dev/audit/rounds/round13/D3/s1/tally.py`
- Recorded gaps: some are caught today, the rest still go unnoticed in the sections driven: 25 of 33 still unnoticed, 8 caught. `python3 dev/audit/rounds/round13/D3/s1/tally.py`
- Rows triaged equivalent: most are not caught; the caught ones share a line with an equivalent twin or are out of date: 20 of 184 caught. `python3 dev/audit/rounds/round13/D3/s1/tally.py`
- Dropping the return of _realize_draw (1274) ruins on/off-compressor plans with hot water, and features_plan.py catches it: 5 of 8 installs change, cost up to +391.91 %; null 0 of 8; caught. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/plan_effects.py dev/audit/rounds/round13/D3/s1/inventory.json 1274,1330,1020`
- _better_arrived ranking plans by arrived heat (1544) is protected, though not by the script its row names: refused heat 0.0 -> 4.0 kWh with the mutant; caught by features_plan.py. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/effects.py`
- The horizon clamp to the shorter of prices and weather (1804) is protected, though not by structure.py as recorded: 48 steps -> IndexError with the mutant; caught by features.py. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/effects.py`
- The published cause of a comfort breach (1853) is protected: caught on disk (4 checks fail); the in-memory drive missed it because that solve runs in the worker process. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/disk_confirm.py dev/audit/rounds/round13/D3/s1/inventory.json OUT.jsonl --scripts tests/features_surface.py --ids 1853`
- ChargeOffset.observe's missing-reading guard (1133) has no check but is redundant in production: its one caller tests for None first: TypeError with the mutant only when called directly. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s1/effects.py`

## Not finished

- D3.M2: 132 mutants without a verdict, listed in not_reached; resume with fork_drive.py drive tests/features.py (--jobs 1, sections up to 411 s, about 1 GB each) or disk_confirm.py.
- D3.M2: A solver mutant that no section noticed in memory is not proven unnoticed: checks that solve in the worker process read the unmutated file from disk. Id 1853 was caught on disk only. disk_confirm.py settles such a row.
- D3.M3: The same mutants, and the quiet-window full gate for ids 396 and 2175.
- D3.M4: The same mutants.
- D3.M5: Kill overlap between scripts (every closure script on every mutant, no early stop); stress.py; quiet re-take of all CPU and wall numbers.

Mutants without a verdict, by recorded script: {'tests/features.py': 117, 'tests/entities.py': 4, 'tests/features_actuation.py': 1, 'tests/guard_pins.py': 5, 'tests/features_model.py': 2, 'tests/env_drift.py': 2, 'tests/manual_plan.py': 1}.

## Exposure

Ledger reasons and code comments that cite earlier finding ids were read as context.
