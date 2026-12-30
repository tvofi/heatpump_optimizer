# Round 12 plan (P3), revision 21: the target is passed; the round closes on 2027-01-04T20:54Z in the projection

**The plan in force is "Revision 15 (2026-12-24): the owner's plan revision 4", near the end of this file, with `REV4-PLACEMENT.md`. Once approved, "Revision 17" adds the removal groups, "Revision 20" after it brings back everything sent to round 13 and optimizes the order, and "Revision 21", the last one, corrects it and sets the closing date.** The older "For tvofi" below is history.

Status: **post-baseline revision 14** (sections "Revision 13" and "Revision 14" at the end state the plan as it stands; where two sections give another number, date, order, edge or state, the later one is right). It incorporates Stage A (`Zone groups`, 7 `R12-NZONE-*` groups) architected Stage-B-ready for Round 13 (`One zone per room`, section "Revision 7" at the end), keeping `R12-LEDGERED-SURVIVORS` (revision 6, owner ruling 2026-12-21) intact, on revision 5 (close every open issue not round 11's and every finding of the finder phase), revision 4 (round 11's coverage gaps), revision 3 (ruling ~10:20Z), revision 2 (rulings of ~09:15Z) and revision 1, which answered plan review `revise` at `35048615`. It follows `dev/governance/roles/architect-planner.md`
steps 1 to 10 in order. The plan is drafted at origin/main `b29766d502` on 2026-12-20, before
round 11 closes. Its inputs are the r12pre intake register, the prework branches, the round-11
round-end triage and round 11's roster, which is read only. The plan is **re-cut after the baseline (the post-baseline revision)**
at two points: once the R12 judge has ruled the finder delta since `20d2f3a9e5`
(`dev/audit/rounds/round12/finder-cut/README.md` on `handoff/r12-finder-cut`), and once every
intake issue has been re-verified at the R12 baseline `<BASE>`. The re-cut adds the delta's
findings and closes every issue that reads NOT-REPRODUCED with its number. It also re-measures
every figure marked `pending-baseline`. The draft roster is at
`dev/audit/rounds/round12/plan/wave-r12-groups.draft.json`, not at `dev/programme/rosters/`:
decision 0016 allows no round-12 roster before the round-11 stamp.

Files in this directory:

- `PLAN.md`: this file.
- `ADRS.md`: ADR-R12-001 to 036, each with context, decision, alternatives, consequences and scenarios.
- `DECISION-CARDS.md`: cards C1 to C3 and the owner's ruling on each.
- `PLAN.json`: the plan as data, with its `objective` block.
- `wave-r12-groups.draft.json`: the roster draft, with round 11's group keys.
- `REGISTER-r12pre.json`: the intake register, normalised as `plan_audit.py`'s
  `--register` reads it.
- `PROJECTION-draft.json`: replan.py's projection of the draft at coordinator cap 3 (owner ruling).
- `PROJECTION-cap2.json`: the same roster at coordinator cap 2, for comparison.
- `OBJECTIVE-CHECK.txt`: what the objective check printed, or why it could not run.
- `COMPLETENESS.txt`: the open issues, round 11's subtraction, the set difference and its
  placement, with the command that printed each count (revision 5).
- `dev/programme/round12/phases.json` (outside this directory): round 12's phases for the plan
  page, forecasts from `PROJECTION-draft.json`. It lands with the round-12 roster pull request,
  the one that moves this draft to `dev/programme/rosters/wave-r12-groups.json` after the
  round-11 stamp, so the page reads round 12 from round 12's start. `dev/programme/` is on
  `tests/closure.py`'s INERT list, as for round 11's file.
- `recount.py`: the completeness check; exit 1 when a round-12 open issue sits in no group
  or in more than one.

## For tvofi

The programme target's floor is dS +22.7. Counting only what a pushed prototype or built branch
reads, this plan reaches **+17.66**, which is 5.04 short. Revision 12's +24.17 counted four moves that
no prototype supports, and one copy too many in a fifth. No finding or feature depends on the answer.

1. **Record the miss and start.** The number stands at +17.66. It can still rise when the designs of
   M2, M4 and M5 read their own prototypes. Revision 12 hoped for about +1.8 there, so the floor stays missed.
2. **Start as in 1, and add one design-first group on module boundaries (recommended).** After the built cycle
   change, six private names are still read across modules, and two modules meant to be free of Home Assistant reach it through an
   import. Removing all of them is worth at most +4.39 (2.81 and 1.58). The design has to
   give each rule an owner; renaming a private name to a public one is refused. Its prototype sets the
   figure. In the projection an L-sized group here leaves the closure date unchanged. With the
   most both sources can give, the total is about +23.9, so the floor is within reach but not promised.
3. **Merge the two solve paths in the optimizer and the two trajectory walks in the plant model.** These
   are the largest copies left: each one removed is worth between +3.7 and +5.2. Both are XL designs on the code the zone
   groups build on, and no prototype exists. This is the option most likely to move the closure date.

The recommendation is option 2 because it is real ownership work at sites already listed, it costs one
design and one group, and it holds nothing else up. Work can start now under any of the three.

## Where every number comes from

| figure | value | command or source |
|---|---|---|
| intake finding issues / class roll-ups | 365 / 44 | `python3 -c "import json;d=json.load(open('INTAKE.json'));print(len(d['findings']),len(d['rollups']))"` on `handoff/r12-finder-cut` |
| finding ids in those issues | 702 | `REGISTER-r12pre.json` (normalised; see Limits) |
| of which the judge recorded `stop_rule_class` bug / hygiene / none | 184 / 138 / 380 | same file |
| issues by severity: critical / high / medium / low | 1 / 16 / 123 / 225 | `INTAKE.json` `severity` |
| issues by dimension | D11 52, D7 41, D14 39, D17 32, D5 30, D1 28, D6 27, D2 25, D10 17, D4 16, D16 15, D3 14, D13 11, D8 7, D9 5, D12 5, D0 1 | `INTAKE.json` `dimension` |
| prework branches: READY / BLOCKED / no PREWORK.md | 15 / 3 / 16 (34) | first line of `PREWORK.md` at each `origin/prework/r12/<n>` tip, read 2026-12-20 |
| package modules assigned to a component | 129 of 129 | `ls custom_components/heatpump_optimizer/*.py` against the table in step 1 |
| open issues / round 11's own / standing / round 12's | 449 / 3 / 1 / 445 | `gh issue list -R tvofi/heatpump_optimizer --state open --limit 2000 --json number,title,labels,milestone`, then `recount.py` (`COMPLETENESS.txt`) |
| groups (130): S / M / L / XL | 24 / 59 / 44 / 3 | `wave-r12-groups.draft.json` |
| groups listing `coordinator.py` after narrowing (was 26; 18 + 2 Stage A `R12-NZONE-*`) | 20 | same file, `files`; the narrowing rule is in step 8; only `R12-NZONE-LEARNER` and `R12-NZONE-CYCLE-SURFACE` touch `coordinator.py` among Stage A groups |
| round 11's accepted findings / in fix groups / fix groups / open-to-merge minutes | 215 / 152 / 25 / 111970 | `dev/audit/rounds/round11/JUDGE.json` verdicts; `handoff/audit-r11-roster` `findings`; `gh pr view <pr> --json createdAt,mergedAt` (`COMPLETENESS.txt` 6) |
| projected critical path / wall / closure, coordinator cap 3 | 306.98 h / 308.97 h / 2027-01-02T20:58Z | `python3 -I tools/plan/replan.py --repo . --roster-file ../proj/wave-r12-groups.json --durations tools/plan/durations.json --start 2026-12-21T00:00:00Z --coordinator-cap 3 --out dev/audit/rounds/round12/plan/PROJECTION-draft.json` |
| same roster, coordinator cap 2 | 306.98 h / 379.6 h / 2027-01-05T19:36Z | same command with `--coordinator-cap 2 --out dev/audit/rounds/round12/plan/PROJECTION-cap2.json` |
| round 11's projection A at its plan, for comparison | critical path 139.68 h, wall 190.78 h | `dev/audit/rounds/round11/PLAN/OBJECTIVE-CHECK.txt` on `plan/r11` |
| structure budget metrics | 21 | the keys of `tests/structure_budgets.json` less `recorded_at` |

---

## Step 1. Component view at origin/main b29766d502

This view is drawn from the code. Each of the package's 129 modules has one owning
component. The calls between components are counted from relative imports, read with
`ast` over `custom_components/heatpump_optimizer/*.py`.

| component | owns | modules |
|---|---|---|
| shared kernel | small rules with no dependency: constants, instants and elapsed time, the step covering an instant, latches, currency | const plan_step drift batchmath log_latch issues currency |
| input boundary | every live value entering: unit scale, finiteness, age; the parse of a stored option | inputs entry_config pump_signals pump_mode running_signal open_meteo payload rooms room_source pv_forecast |
| persisted store | the schema of what is saved and what a load admits; per-owner records ride it | store snapshots arbiter_record room_record valve_store slab_keep |
| plant model | physical laws and the plant's configured shape | thermal_model mixing_valve flow_lift flow_meter flow_limit flow_anchor defrost wood_fuel battery presets topology process_plant dhw_schedule cop_law approach hybrid_source |
| learners | parameters fitted from observed intervals, and which intervals count | sysid accuracy dhw_learning dhw_draws dhw_approach draw_range comfort_learning curve_learning fabric_learning learning_freeze heat_energy external_heat learner_progress slab_seed wear room_history |
| money | prices, fees, capacity windows, the ledger and settlement, scenario savings | price_model tariff grid_fee ledger price_tiles power_guard heat_price scenario_savings scenario_offer |
| solver | the plan from inputs, model and money | optimizer dhw_planner dhw_charges dhw_start duty_legs runs slot_drivers manual_plan pv whatif plan_slots process_worker comfort_floor |
| actuation | every write, hold and release on a pump entity, and the record of what the pump did | pump_arbiter duty_ledger off_restore number_restore circulation boost heat_curve duty_switch freq_control supply_hold early_cutoff legionella disinfection quiet_windows silent_mode setpoint_check pump_schedule fault_hold frost_hold |
| cycle | when a solve runs, lifecycle, modes, failure reporting | coordinator __init__ solve_gate away comfort_band notifier diagnosis narrative driving_grade fault_log |
| config surface | setup and options flows, where a setting is stored, the setup assistant | config_flow quick_setup device_prefill modbus_prefill prefill_offer name_match settings_index setup_slots assistant assistant_flow |
| entity and service surface | entities, actions, repairs, diagnostics, product text, blueprints | sensor binary_sensor button switch climate datetime entity services repairs diagnostics debugger replay_doc strings.json translations/ icons.json services.yaml blueprints/ |
| card | the dashboard card | www/heatpump-optimizer-card.js frontend |
| test suite | tests/ and its ratchets (structure.py, entities.py barriers, gate lanes) | (outside the package) |
| governance instruments | tools/ and .claude/ instruments, .github/ workflows, dev/audit/harnesses | (outside the package) |
| governance text | dev/governance/, dev/programme/: policy, rulings, records | (outside the package) |
| reader docs | README.md, docs/ | (outside the package) |
| outside the package | comments in package and tooling files, as one text seam per side | (outside the package) |

Calls between components. Each line gives the edge, the import count and the module pairs
behind it:

```
actuation -> shared kernel	40	36 module pairs
actuation -> input boundary	35	35 module pairs
cycle -> input boundary	20	19 module pairs
plant model -> shared kernel	20	17 module pairs
learners -> shared kernel	20	18 module pairs
money -> shared kernel	19	17 module pairs
cycle -> shared kernel	18	15 module pairs
input boundary -> shared kernel	17	15 module pairs
cycle -> learners	17	15 module pairs
cycle -> actuation	17	17 module pairs
entity and service surface -> cycle	17	17 module pairs
entity and service surface -> shared kernel	16	15 module pairs
config surface -> plant model	16	16 module pairs
persisted store -> shared kernel	15	14 module pairs
entity and service surface -> actuation	15	15 module pairs
cycle -> plant model	14	14 module pairs
entity and service surface -> plant model	14	14 module pairs
actuation -> plant model	14	14 module pairs
solver -> shared kernel	12	12 module pairs
solver -> plant model	12	12 module pairs
config surface -> shared kernel	12	10 module pairs
money -> input boundary	11	11 module pairs
learners -> input boundary	11	11 module pairs
plant model -> input boundary	10	10 module pairs
money -> plant model	9	9 module pairs
cycle -> money	9	9 module pairs
learners -> plant model	9	9 module pairs
entity and service surface -> input boundary	8	8 module pairs
persisted store -> learners	7	7 module pairs
cycle -> persisted store	7	7 module pairs
entity and service surface -> learners	7	7 module pairs
solver -> input boundary	7	7 module pairs
cycle -> solver	6	6 module pairs
actuation -> persisted store	6	5 module pairs
config surface -> input boundary	6	6 module pairs
persisted store -> plant model	5	5 module pairs
entity and service surface -> config surface	5	5 module pairs
persisted store -> actuation	4	4 module pairs
actuation -> learners	4	4 module pairs
config surface -> cycle	4	3 module pairs
config surface -> money	4	4 module pairs
solver -> learners	3	3 module pairs
persisted store -> money	3	3 module pairs
persisted store -> input boundary	3	3 module pairs
entity and service surface -> persisted store	3	3 module pairs
entity and service surface -> money	3	3 module pairs
actuation -> solver	3	3 module pairs
plant model -> money	3	3 module pairs
config surface -> actuation	3	3 module pairs
actuation -> cycle	2	2 module pairs
actuation -> config surface	2	2 module pairs
config surface -> entity and service surface	2	2 module pairs
input boundary -> learners	2	2 module pairs
learners -> actuation	2	2 module pairs
plant model -> persisted store	2	2 module pairs
input boundary -> entity and service surface	2	2 module pairs
solver -> money	2	2 module pairs
learners -> solver	2	2 module pairs
input boundary -> solver	1	1 module pairs
money -> persisted store	1	1 module pairs
cycle -> entity and service surface	1	1 module pairs
entity and service surface -> solver	1	1 module pairs
actuation -> entity and service surface	1	1 module pairs
learners -> persisted store	1	1 module pairs
card -> shared kernel	1	1 module pairs
input boundary -> plant model	1	1 module pairs
input boundary -> actuation	1	1 module pairs
plant model -> learners	1	1 module pairs
plant model -> config surface	1	1 module pairs
solver -> persisted store	1	1 module pairs
money -> solver	1	1 module pairs
config surface -> solver	1	1 module pairs
```

Read from the edges:

- The shared kernel is imported by every component and imports none of them. It stays
  the root.
- `persisted store` imports upwards: learners (7 imports), plant model (5), actuation (4),
  money (3) and input boundary (3). `store.DOMAINS` names each owner's schema, so the
  direction is a cost the schema accepts, and the plan opens no finding on it. A store
  group that adds an upward import must say why (fitness: `import_cycle_modules`).
- Actuation imports cycle twice (`actuation -> cycle 2`). These are back-references
  from the arbiter. The registry leak #4462 runs through this edge (R12-SEAM-actuation-lifecycle).

**Seams with two owners.** Each row is a finding of its own (step 1). Each is absorbed
into the group that removes the second owner:

| concern | owners | evidence | group |
|---|---|---|---|
| settlement of a solved interval | money (ledger); cycle (coordinator) | #4662, #4664, #4707 | R12-SEAM-money-settlement |
| age of a live input | input boundary (InputReader); cycle (coordinator), actuation (quiet_windows, freq_control), const | #4563, #4490, #4488, #4493 | R12-SEAM-inputs-freshness |
| parse of a stored option | input boundary (entry_config); raw float()/or-default readers in several seams; the coordinator's ten inline readers | #4710, #4689 | R12-SEAM-entry-config |
| delivered heat at part load | plant model (thermal_model); three other seams | #4706, #4656 | R12-SEAM-plant-laws |
| instants and elapsed time | shared kernel (drift); 18 decode sites and the zoned-arithmetic sites | #4711, #4712, #4703, #4569 | R12-SEAM-kernel-time |

## Step 2. Quality scenarios

Each quality the owner's dimension briefs name gets two or three scenarios. Each gives a
stimulus (an intake issue), a response measure, the sensitivity points (S) and the
tradeoff points (T). The measure is the issue's own harness metric at `<BASE>`.

| id | quality | stimulus | response measure | S / T |
|---|---|---|---|---|
| S-D0-a | price optimality | two-zone winter day (#4713) | the solve reaches the certificate's cheaper basin; the multi-start gap is 0 on the harness cells | S: multi-start seeds; T: solve CPU (S-D9-a) |
| S-D0-b | price optimality | negative prices with a max_temperature (#4450) | the plan holds max_temperature; no overshoot step | S: objective shape; T: comfort weight |
| S-D0-c | price optimality | settled interval across a price boundary (#4662) | booked cost equals the piecewise sum | S: ledger booking; T: none |
| S-D1-a | robustness | weather entity unavailable at the first fetch (#4492) | no invented trajectory; the missing-input path runs | S: InputReader; T: plan availability against truth |
| S-D1-b | robustness | unload during the early cut-off's switch-off (#4478) | the switch reads back on after the unload | S: off_restore arm; T: unload latency |
| S-D1-c | robustness | a clock ahead stamps the boost expiry (#4481) | the boost does not re-arm at restart | S: store load bound, drift |
| S-D1-d | robustness | what-if pair while live state changes (#4479) | both jobs read one snapshot | S: cycle context |
| S-D2-a | physical sanity | unvalved direct plant at p_max (#4650) | supply at or below the ceiling | S: thermal_model law owner |
| S-D2-b | physical sanity | apply_dhw_coil with the wood-tank clamp (#4648) | energy is conserved across the step | S: plant laws |
| S-D2-c | physical sanity | a charge dip after the last heated sample (#4669) | not booked as a draw | S: dhw_learning window |
| S-D3-a | test-suite gaps | holiday hot-water windows default deleted (#4716) | a suite check fails | S: mutation kill rate |
| S-D3-b | test-suite gaps | a barrier spelling not recognised (#4561) | its planted positive fails the barrier | S: tests/entities.py |
| S-D4-a | UI/UX | slot-editor lanes (#4414) | non-text contrast at or above 3:1 | S: card tokens; T: palette |
| S-D4-b | UI/UX | inverted compressor Hz min/max saved (#4417) | the form refuses with the accepted range | S: config flow validation |
| S-D5-a | docs | a reader follows docs/setup.md's finish menu (#4367) | the page matches the rendered flow | S: text-after-behaviour order (ADR-R12-018) |
| S-D6-a | claim verification | README's firewood-cost sentence (#4376) | the claim matches the code | S: product text |
| S-D7-a | maintainability | change one settlement rule (#4707, #4662) | one module changes | S: ledger owner; metric: coord_footprint, dup_pairs |
| S-D7-b | maintainability | add a persisted instant | it decodes through drift.stored_instant only | S: drift |
| S-D7-c | maintainability | add an option | one EntryConfig reader | S: entry_config |
| S-D8-a | sensor ordering | a pyranometer lost with no Open-Meteo (#4491) | irradiance is aged out | S: InputReader |
| S-D8-b | sensor ordering | a second config entry (#4365) | distinct names and entity_ids | S: entity naming |
| S-D9-a | CPU and memory | the priced duty switch is on (#4590) | multi-starts and CPU within the stress budget | S: solver; T: S-D0-a |
| S-D9-b | CPU and memory | a long-lived worker (#4594) | retained growth per solve is metered and bounded | S: stress gate |
| S-D10-a | HA quality scale | ENUM sensors (#4363) | no reserved option | S: entity metadata |
| S-D10-b | HA quality scale | per-entry state (#4469) | kept in entry.runtime_data | S: config surface |
| S-D11-a | governance | an admin merge of a red or unreviewed head (#4645) | refused | S: merge instrument; T: the CI-starvation path (owner 2026-12-16) |
| S-D11-b | governance | an instrument's documented refusal deleted (#4622) | its self-test fails | S: self-test rows |
| S-D11-c | governance | a mandate restated in two files (#4600) | one statement, cited | S: policy corpus |
| S-D12-a | generalization | a switch-only plant under auto modulation (#4588) | no step below p_min | S: feature predicates |
| S-D12-b | generalization | a counter-metered pump with an unseen DHW charge (#4587) | booked as hot water | S: heat_energy |
| S-D13-a | process yield | CFR read per workflow (#4513, #4515) | equals a hand count over the same window | S: dora keys |
| S-D14-a | recurring classes | a class's next instance | its sweep (roll-up) flags it | S: bugclasses detectors (#4633) |
| S-D16-a | actuation | flow set-point feedback on return control (#4402) | delivered kW within 0.25 kW of booked on the harness steps | S: loop authority (designer owed); T: compressor starts (#4403) |
| S-D16-b | actuation | a failed heat-curve send (#4406) | publish answers False and retries | S: read-back rule |
| S-D17-a | feature behaviour | economy with away (#4430) | the away floor is not raised; the night floor is not crossed | S: mode floors |
| S-D17-b | feature behaviour | Block Space Heating under duty control (#4458) | the pump leaves Heating | S: arbiter mode write |

D15 (debugging from a live diagnostics bundle) has no intake finding. Its scenarios
arrive with the finder delta, if any. DX0 is owner-only and has nothing here.

## Step 3. Triage

Every intake issue appears exactly once in the table at the end of this file (Appendix A),
and in `PLAN.json` `triage`. Each verdict is **conditional on its re-verification at
`<BASE>`** by the re-verify seat `REVERIFY.tsv` names. An issue that reads NOT-REPRODUCED is
closed with its number, and its group shrinks at the re-cut.

| verdict | issues | meaning |
|---|---|---|
| keep | 355 | built by the group named |
| merge | 9 | same root at one seam as the named issue; built in the same group; closes with it |
| defer | 0 | none (owner ruling 0, 2026-12-20: no item is deferred to a later round) |
| decided | 1 | #4611: closed as a recorded decision with its reason, no build (card C3) |
| refuse | 0 | none. The r12pre judges ruled every filed issue real at `20d2f3a9e5`. A refusal now would rest on no new measurement. Re-verification at `<BASE>` is the refutation path. |

Merges (kept issue on the right): #4569 -> #4711, #4446 -> #4492, #4482 -> #4481,
#4656 -> #4706, #4468 -> #4467, #4520 -> #4367, #4388 -> #4387, #4392 -> #4391,
#4394 -> #4393.

Deferred:

The eight issues revision 1 deferred are resolved inside round 12 (owner rulings, 2026-12-20
~09:15Z; `DECISION-CARDS.md`):

- #4675, #4678, #4679, #4680, #4681, #4682 (card C1): kept in R12-ARCHSCORE-COUNTERS, size M,
  built at round 12's start with `gates_finders: false`. The end-to-end dS is read with the
  scorer from `<BASE>`, and the corrected scorer's reading is recorded beside it
  (ADR-R12-021).
- #4609 (card C2, option a): kept in R12-GOV-identity-exemption, size S, `gates_finders:
  false`. It is a CLAUDE.md Identity exemption naming the stamp and record push classes
  (ADR-R12-023).
- #4611 (card C3, option a): decided. Strict checks and last-push approval stay off, and the
  issue closes as a recorded decision with its reason. No build.

**Class roll-ups (44)** each appear once (Appendix B). A roll-up is a class tag, kept. A class
that spans seams is one group per seam, and its sweep is a fitness function of each of
those groups. The roll-up closes when the last group holding a member merges.

**Open groups and carries at P3's start (round 11, read only).** Each is pending round-11
closeout disposition. The rows below say where it would sit in round 12 if round 11's closeout
carries it:

| round-11 group | stage on `handoff/audit-r11-roster` | if carried into round 12 |
|---|---|---|
| R11-CLOSEOUT-CLEANUP | carries-open (44 carries) | not carried. It is round 11's own closeout run. Its residue goes to an R12-CLOSEOUT-CLEANUP created at round 12's end (each round its own closeout). |
| R11-OWNER-SETUP-PROCESS-VIEW | carries-open (PR 4331; 6 carries; P2 process view) | card seam, lane CORE, design owed, before R12-SEAM-card-data and -card-visual on `www/heatpump-optimizer-card.js` and `topology.py` |
| R11-OWNER-TWO-TANK-COUPLING-COP | in-review (PR 4333; P2/P3 carries) | plant-model seam, before R12-SEAM-plant-laws and -plant-shape on `thermal_model.py` and `valve_store.py` |
| R11-DOCS-TRUTH-DELTA | carries-open (PR 4355; 13 carries, the post-#4333 follow-ups) | reader-docs seam, after two-tank, before R12-TEXT-docs-setup and -docs-mechanics (ADR-R12-018) |
| R11-CLASS-RATCHET | in-review | test-suite seam; the class ratchet is the instrument every roll-up's sweep reads, so before any roll-up closes |
| R11-GH-READ-PRCONTRACT-WIRE | deferred | the triage's ROSTER-EDITS sets it `refused` (`dev/programme/triage/r11-roundend.md`) |
| R11-CARRY-TOOLCHAIN-HELD, R11-BEAT-RESIDUE-P2, R11-ROUND-METRICS-RECORDS, R11-CARRY-PREDICT-P3, R11-DISPATCH-STOP-TEXT-P2, R11-INSTR-RESIDUE-P2, R11-REPO-LISTING-GROWTH, R11-GOV-CRON-FRICTION-REPAIRS, R11-ORCH-LIVE-CHECKS, R11-MUTATION-INSTRUMENT-FIDELITY | deferred | the same ROSTER-EDITS set each `refused`; nothing is carried |
| R11-RATCHET-NEW-ROW-OWN-PR | deferred | `refused` there, its content absorbed into R12-RATCHET-LOCAL-ROWS (P826) |

No open roster carry on `handoff/audit-r11-roster` names a round-12 destination. A regex for
`round 12|R12-` over every carry that is not marked dismissed, moved or done finds only
quotations of the 2026-12-02 "nothing is deferred to round 12" ruling. The triage names two
items that go to round-12 groups: P811 goes to R12-INSTR-PREPR-SIMPLIFY and P831 to
R12-CI-STRESS-SCOPE. Both are in those groups' notes. Round 11's open pull requests (#4333,
#4359, #4518, #4715) are not touched or planned here.

**Prework branches (34).** Each is the starting point of its issue's group (ADR-R12-020).
All are based on `346ae68de9`:

| issue | status at the tip | tip | base | files | group |
|---|---|---|---|---|---|
| #4360 | no PREWORK.md | 8dba5820d5 | 346ae68de9 | 3 | R12-SEAM-learners-sysid |
| #4398 | no PREWORK.md | eae38600a7 | 346ae68de9 | 3 | R12-SEAM-actuation-release |
| #4400 | STATUS: READY | 1e6536d3e1 | 346ae68de9 | 5 | R12-SEAM-actuation-release |
| #4401 | no PREWORK.md | 4bcd2aaee2 | 346ae68de9 | 4 | R12-SEAM-solver-dhw-legs |
| #4402 | STATUS: BLOCKED fix needs a design for the loop's down authority on an inlet-integrating controller (FEEDBACK_DOWN_K's stop-hysteresis ratio | a2903494e5 | 346ae68de9 | 0 | R12-SEAM-actuation-feedback |
| #4403 | STATUS: BLOCKED the sound fix is outside the owning seam: re-referencing the stop memory (any form tried) leaves 10 of 12 supply grid cells  | 056d601d6f | 346ae68de9 | 0 | R12-SEAM-actuation-feedback |
| #4404 | STATUS: BLOCKED the sound fix needs a design decision outside the owning seam; the fix the finder's harness rewards is the unsound one | ca4147ac3f | 346ae68de9 | 0 | R12-SEAM-actuation-feedback |
| #4405 | no PREWORK.md | ee81621e7e | 346ae68de9 | 3 | R12-SEAM-actuation-feedback |
| #4406 | STATUS: READY | 00257fc68e | 346ae68de9 | 3 | R12-SEAM-actuation-release |
| #4407 | STATUS: READY | da8778350f | 346ae68de9 | 3 | R12-SEAM-actuation-release |
| #4408 | no PREWORK.md | 3430a87fc8 | 346ae68de9 | 3 | R12-SEAM-actuation-step |
| #4417 | no PREWORK.md | c8be022e6e | 346ae68de9 | 11 | R12-SEAM-config-flow-input |
| #4430 | no PREWORK.md | 70bc82562e | 346ae68de9 | 3 | R12-SEAM-modes |
| #4436 | no PREWORK.md | f188177bb0 | 346ae68de9 | 3 | R12-SEAM-actuation-step |
| #4439 | no PREWORK.md | 3ac9068391 | 346ae68de9 | 2 | R12-SEAM-money-tariff |
| #4457 | STATUS: READY | e5f1b6bb6a | 346ae68de9 | 8 | R12-SEAM-learners-admission |
| #4458 | no PREWORK.md | 328823da2f | 346ae68de9 | 13 | R12-SEAM-actuation-step |
| #4459 | STATUS: READY | 1f6b60e274 | 346ae68de9 | 3 | R12-SEAM-blueprints |
| #4462 | STATUS: READY | 59b679393c | 346ae68de9 | 3 | R12-SEAM-actuation-lifecycle |
| #4463 | STATUS: READY | afe2bef371 | 346ae68de9 | 25 | R12-SEAM-config-validation |
| #4464 | no PREWORK.md | 7d33e151d1 | 346ae68de9 | 3 | R12-SEAM-actuation-lifecycle |
| #4478 | STATUS: READY | ee6ccc8fb8 | 346ae68de9 | 6 | R12-SEAM-actuation-lifecycle |
| #4480 | no PREWORK.md | 6f47bf6078 | 346ae68de9 | 2 | R12-SEAM-store |
| #4491 | STATUS: READY | 1bca86c9e9 | 346ae68de9 | 3 | R12-SEAM-inputs-freshness |
| #4492 | no PREWORK.md | b95490fa63 | 346ae68de9 | 3 | R12-SEAM-inputs-freshness |
| #4496 | STATUS: READY | 0382073437 | 346ae68de9 | 4 | R12-SEAM-store |
| #4587 | no PREWORK.md | e161fc6680 | 346ae68de9 | 5 | R12-SEAM-learners-dhw |
| #4594 | STATUS: READY | 664cdaa277 | 346ae68de9 | 3 | R12-SEAM-test-gates |
| #4595 | STATUS: READY | 66e7040f26 | 346ae68de9 | 3 | R12-GOV-merge-integrity |
| #4596 | STATUS: READY | cff68f72b7 | 346ae68de9 | 4 | R12-GOV-merge-integrity |
| #4598 | STATUS: READY | f44476768a | 346ae68de9 | 2 | R12-GOV-scan-coverage |
| #4645 | STATUS: READY | 1b9537a5fe | 346ae68de9 | 2 | R12-GOV-merge-integrity |
| #4653 | no PREWORK.md | 35563792bb | 346ae68de9 | 10 | R12-SEAM-money-tariff |
| #4670 | no PREWORK.md | 23c1717f9c | 346ae68de9 | 11 | R12-SEAM-learners-dhw |

## Step 4. Groups by owning seam

There are 70 groups: 50 built from the intake register, the six round-11 ACCEPT groups, and 14
from the evaluation cards and the owner's 2026-12-20 rulings (step 8, "Groups from the
evaluation and the rulings"). Lanes: CORE 31, IN 19, C 11, DOCS 6, D3 3. Each class id stays a tag. Two groups that share a
file are ordered in step 8, and that order is not an edge.

| group | lane | size | sev | seam | issues | after | design / ADR | projected start -> finish |
|---|---|---|---|---|---|---|---|---|
| R12-SEAM-kernel-time | CORE | M | medium | shared kernel | 4711, 4569, 4712, 4703, 4497 | - | ADR-R12-001 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-dead-state | CORE | S | low | shared kernel | 4674 | - | ADR-R12-009 | 2026-12-21T00:00 -> 2026-12-22T01:55 |
| R12-SEAM-inputs-freshness | CORE | L | high | input boundary | 4491, 4495, 4488, 4490, 4563, 4493, 4492, 4446, 4487, 4494 | - | ADR-R12-002 | 2026-12-23T22:12 -> 2026-12-25T09:18 |
| R12-SEAM-inputs-guards | CORE | M | medium | input boundary | 4501, 4723, 4720, 4691, 4503 | - | ADR-R12-002 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-entry-config | CORE | M | medium | input boundary | 4710, 4689, 4484, 4505, 4443, 4704 | - | ADR-R12-002 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-store | CORE | M | high | persisted store | 4480, 4481, 4482, 4483, 4486, 4496 | R12-SEAM-kernel-time | ADR-R12-003 | 2026-12-22T09:57 -> 2026-12-23T19:54 |
| R12-SEAM-plant-laws | CORE | L | medium | plant model | 4706, 4656, 4651, 4650, 4649, 4648, 4652, 4693, 4549, 4729, 4695 | - | designer owed | 2026-12-22T11:06 -> 2026-12-23T22:12 |
| R12-SEAM-plant-shape | CORE | M | high | plant model | 4588, 4445, 4433, 4431, 4671, 4716, 4585 | - | ADR-R12-004 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-learners-sysid | CORE | L | high | learners | 4564, 4666, 4699, 4667, 4668, 4554, 4500, 4717, 4360, 4558 | - | designer owed | 2026-12-24T16:13 -> 2026-12-26T03:19 |
| R12-SEAM-learners-admission | CORE | M | high | learners | 4457, 4698, 4697, 4456, 4444, 4722 | - | ADR-R12-005 | 2026-12-26T16:57 -> 2026-12-28T02:54 |
| R12-SEAM-learners-dhw | CORE | M | high | learners | 4669, 4670, 4726, 4587, 4647, 4434 | - | ADR-R12-005 | 2026-12-26T19:15 -> 2026-12-28T05:12 |
| R12-SEAM-money-tariff | CORE | L | high | money | 4653, 4663, 4659, 4692, 4665, 4439, 4725, 4489, 4502 | - | designer owed | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-SEAM-money-settlement | CORE | L | medium | money | 4664, 4662, 4707, 4709, 4571, 4721, 4552, 4559 | R12-SEAM-money-tariff | ADR-R12-006 | 2026-12-22T11:06 -> 2026-12-23T22:12 |
| R12-SEAM-money-scenario-hybrid | CORE | M | medium | money | 4702, 4701, 4700, 4708, 4705 | - | ADR-R12-006 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-solver-objective | CORE | L | medium | solver | 4713, 4451, 4450, 4658, 4690, 4590, 4586, 4570 | - | designer owed | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-SEAM-solver-publish | CORE | M | medium | solver | 4661, 4660, 4657, 4362, 4441, 4361 | - | ADR-R12-007 | 2026-12-28T02:54 -> 2026-12-29T12:51 |
| R12-SEAM-solver-dhw-legs | CORE | M | medium | solver | 4655, 4401, 4724, 4437 | R12-SEAM-plant-laws | ADR-R12-007 | 2026-12-24T17:02 -> 2026-12-26T02:59 |
| R12-SEAM-modes | CORE | M | high | cycle | 4430, 4438, 4727, 4718, 4686, 4452 | - | ADR-R12-007 | 2026-12-27T13:16 -> 2026-12-28T23:13 |
| R12-SEAM-actuation-release | CORE | L | high | actuation | 4400, 4406, 4407, 4399, 4398, 4409, 4589, 4412, 4499 | - | ADR-R12-008 | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-SEAM-actuation-lifecycle | CORE | M | high | actuation | 4478, 4462, 4464, 4485 | R12-SEAM-actuation-release | ADR-R12-008 | 2026-12-25T07:00 -> 2026-12-26T16:57 |
| R12-SEAM-actuation-feedback | CORE | L | medium | actuation | 4402, 4403, 4404, 4405, 4654, 4728 | R12-SEAM-plant-laws | designer owed | 2026-12-23T22:12 -> 2026-12-25T09:18 |
| R12-SEAM-actuation-step | CORE | M | medium | actuation | 4408, 4411, 4410, 4436, 4458, 4719 | R12-SEAM-actuation-release | ADR-R12-008 | 2026-12-25T09:18 -> 2026-12-26T19:15 |
| R12-SEAM-cycle | CORE | M | medium | cycle | 4479, 4565, 4696, 4688, 4687, 4548, 4454 | - | ADR-R12-007 | 2026-12-26T03:19 -> 2026-12-27T13:16 |
| R12-SEAM-config-flow-input | CORE | L | medium | config surface | 4447, 4440, 4435, 4442, 4449, 4448, 4417, 4424, 4422, 4416 | R12-SEAM-entry-config | ADR-R12-010 | 2026-12-22T09:57 -> 2026-12-23T21:03 |
| R12-SEAM-config-validation | CORE | M | medium | config surface | 4463, 4465, 4504, 4498, 4506, 4469 | R12-SEAM-entry-config | ADR-R12-010 | 2026-12-22T09:57 -> 2026-12-23T19:54 |
| R12-SEAM-entity-metadata | CORE | L | low | entity and service surface | 4363, 4366, 4471, 4472, 4473, 4474, 4364, 4365 | - | ADR-R12-011 | 2026-12-22T09:57 -> 2026-12-23T21:03 |
| R12-SEAM-services-repairs | CORE | M | medium | entity and service surface | 4467, 4468, 4453, 4694, 4466, 4470, 4476 | - | ADR-R12-011 | 2026-12-23T21:03 -> 2026-12-25T07:00 |
| R12-SEAM-blueprints | CORE | M | medium | entity and service surface | 4459, 4461, 4460, 4428 | - | ADR-R12-011 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-card-data | CORE | M | medium | card | 4556, 4426, 4418, 4528 | - | ADR-R12-012 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-card-visual | CORE | M | medium | card | 4414, 4415, 4419, 4420, 4421, 4429, 4427 | - | ADR-R12-012 | 2026-12-21T00:00 -> 2026-12-22T09:57 |
| R12-SEAM-test-barriers | D3 | L | low | test suite | 4578, 4572, 4568, 4566, 4561, 4567, 4562, 4557, 4550 | - | ADR-R12-013 | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-SEAM-test-gates | D3 | L | medium | test suite | 4591, 4592, 4593, 4594, 4583, 4584, 4573, 4574, 4555 | - | designer owed | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-SEAM-structure-counters | D3 | L | medium | test suite | 4672, 4673, 4676, 4677, 4683, 4684, 4685, 4577 | - | ADR-R12-014 | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-GOV-merge-integrity | IN | M | critical | governance instruments | 4645, 4596, 4597, 4646, 4612, 4595, 4546 | - | ADR-R12-015 | 2026-12-23T18:18 -> 2026-12-25T01:04 |
| R12-GOV-scan-coverage | IN | L | high | governance instruments | 4598, 4615, 4632, 4639, 4635, 4636, 4633, 4560 | - | ADR-R12-015 | 2026-12-22T06:46 -> 2026-12-23T18:18 |
| R12-GOV-selftest-seat | IN | L | medium | governance instruments | 4621, 4622, 4623, 4624, 4625, 4626, 4627, 4628, 4629, 4630, 4631, 4616, 4638, 4380 | - | ADR-R12-016 | 2026-12-22T09:57 -> 2026-12-23T21:29 |
| R12-GOV-selftest-policy | IN | L | medium | governance instruments | 4613, 4614, 4617, 4618, 4619, 4620, 4640, 4641, 4644 | - | ADR-R12-016 | 2026-12-22T06:46 -> 2026-12-23T18:18 |
| R12-GOV-ci-hazards | IN | M | medium | governance instruments | 4579, 4553, 4582, 4581, 4580, 4551, 4575 | - | ADR-R12-016 | 2026-12-23T18:18 -> 2026-12-25T01:04 |
| R12-GOV-metrics | C | L | medium | governance instruments | 4513, 4515, 4516, 4514, 4517, 4511, 4512, 4510, 4509, 4508, 4507, 4605 | - | designer owed | 2026-12-22T06:46 -> 2026-12-23T18:18 |
| R12-GOV-record-contracts | C | M | medium | governance text | 4604, 4637, 4634, 4606 | - | ADR-R12-016 | 2026-12-21T00:00 -> 2026-12-22T06:46 |
| R12-GOV-policy-dedup | C | M | medium | governance text | 4599, 4600, 4601, 4603, 4602, 4642, 4643 | - | ADR-R12-017 | 2026-12-21T00:00 -> 2026-12-22T06:46 |
| R12-GOV-supply-chain | IN | S | low | governance instruments | 4608, 4610 | - | ADR-R12-015 | 2026-12-23T21:52 -> 2026-12-24T18:11 |
| R12-TEXT-product-strings | DOCS | L | medium | entity and service surface | 4531, 4532, 4533, 4423, 4425, 4547, 4432, 4455, 4545, 4544, 4527 | R12-SEAM-config-flow-input, R12-SEAM-config-validation, R12-SEAM-services-repairs, R12-SEAM-entity-metadata, R12-SEAM-card-data | ADR-R12-018 | 2026-12-25T07:00 -> 2026-12-26T18:06 |
| R12-TEXT-docs-setup | DOCS | L | medium | reader docs | 4376, 4375, 4519, 4576, 4523, 4521, 4367, 4520, 4368, 4537, 4373, 4529, 4475 | R12-SEAM-config-flow-input, R12-SEAM-config-validation, R12-SEAM-money-settlement | ADR-R12-018 | 2026-12-23T22:12 -> 2026-12-25T09:18 |
| R12-TEXT-docs-mechanics | DOCS | L | medium | reader docs | 4369, 4370, 4371, 4372, 4526, 4522, 4525, 4377, 4378, 4379, 4535, 4536, 4534 | R12-SEAM-plant-shape, R12-SEAM-actuation-release, R12-SEAM-money-tariff, R12-SEAM-card-visual, R12-SEAM-blueprints | ADR-R12-018 | 2026-12-22T11:06 -> 2026-12-23T22:12 |
| R12-TEXT-comments-production | DOCS | M | low | outside the package | 4387, 4388, 4389, 4381 | R12-SEAM-money-tariff, R12-SEAM-card-visual | ADR-R12-018 | 2026-12-28T05:12 -> 2026-12-29T15:09 |
| R12-TEXT-comments-tooling | DOCS | L | low | outside the package | 4390, 4391, 4392, 4382, 4383, 4385, 4386, 4396, 4397, 4384, 4393, 4394, 4395 | - | ADR-R12-018 | 2026-12-28T23:13 -> 2026-12-30T10:45 |
| R12-TEXT-dev-docs | DOCS | L | medium | governance text | 4538, 4539, 4541, 4543, 4530, 4607, 4540, 4542, 4477, 4524 | R12-GOV-policy-dedup, R12-GOV-record-contracts | ADR-R12-018 | 2026-12-22T09:57 -> 2026-12-23T21:29 |
| R12-ARCHSCORE-COUNTERS | IN | M | medium | governance instruments | 4675, 4678, 4679, 4680, 4681, 4682 | - | ADR-R12-021 | 2026-12-22T11:06 -> 2026-12-23T17:52 |
| R12-GOV-identity-exemption | C | S | low | governance text | 4609 | - | ADR-R12-023 | 2026-12-23T21:29 -> 2026-12-24T17:48 |
| R12-INSTR-REF-PRIVACY-ATTRIB | IN | S | medium | governance instruments | (triage P805) | - | ADR-R12-022 | 2026-12-24T17:35 -> 2026-12-25T13:54 |
| R12-INSTR-PREPR-SIMPLIFY | IN | M | medium | governance instruments | (triage P806) | - | ADR-R12-022 | 2026-12-23T18:18 -> 2026-12-25T01:04 |
| R12-CI-STRESS-SCOPE | IN | S | medium | governance instruments | (triage P807) | - | ADR-R12-022 | 2026-12-23T20:43 -> 2026-12-24T17:02 |
| R12-RATCHET-LOCAL-ROWS | IN | M | medium | governance instruments | (triage P808) | - | ADR-R12-022 | 2026-12-23T19:54 -> 2026-12-25T02:40 |
| R12-INSTR-OWED-LINES | IN | M | medium | governance instruments | (triage P809) | - | ADR-R12-022 | 2026-12-23T18:18 -> 2026-12-25T01:04 |
| R12-DESIGN-REVIEW-READINESS | IN | L | medium | governance instruments | (triage P810) | - | designer owed | 2026-12-22T01:55 -> 2026-12-23T13:27 |
| R12-EVAL-COVERAGE | C | M | medium | governance text | (triage Card E12-COVERAGE (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71) | - | ADR-R12-025 | 2026-12-22T15:06 -> 2026-12-23T21:52 |
| R12-EVAL-D12 | C | S | medium | governance text | (triage Card E12-D12 (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71) | - | ADR-R12-025 | 2026-12-23T21:03 -> 2026-12-24T17:22 |
| R12-EVAL-D16 | C | S | medium | governance text | (triage Card E12-D16 (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71) | - | ADR-R12-025 | 2026-12-23T21:16 -> 2026-12-24T17:35 |
| R12-INSTR-D5-SEAT-CONTINGENT | IN | S | medium | governance instruments | (triage Contingent (owner ruling R12-PREP-C5, 2026-12-20) | - | ADR-R12-027 | 2026-12-24T17:22 -> 2026-12-25T13:41 |
| R12-0018-TRIM-DEFINITIONS | C | M | medium | governance text | (triage Cards E12-TRIM-INTAKE-ATTRIBUTION (the 365 intake findings count as round-12 finds) | - | ADR-R12-024 | 2026-12-21T00:00 -> 2026-12-22T06:46 |
| R12-EVAL-COVERAGE-READ | IN | S | medium | governance instruments | (triage Card E12-N-COVERAGE-READ: round_metrics.py prints coverage per dimension (least examined/universe over rotation.json's steps; a step with no row and a dimension not run count 0) | R12-0018-TRIM-DEFINITIONS | ADR-R12-025 | 2026-12-23T20:43 -> 2026-12-24T17:02 |
| R12-EVAL-ROUND-METRICS | IN | M | medium | governance instruments | (triage Card E12-ROUND-METRICS: round_baselines passes a POSIX pattern so the read is host-independent, and produce resumes until every concluded main push run and every CI run of the window has its job listing (product_green, restore, runner_s, loop_ledger gate reds read whole) | - | ADR-R12-025 | 2026-12-23T13:27 -> 2026-12-24T20:13 |
| R12-EVAL-CONVERGENCE-FIELDS | C | M | medium | governance text | (triage Card E12-N-CONVERGENCE-FIELDS: the post-merge record writes the fields loop_ledger.py owes (found_by, owned_by, caused_by; family, cm_kind with an rca) | - | ADR-R12-025 | 2026-12-22T11:32 -> 2026-12-23T18:18 |
| R12-EVAL-CLOUD-TRANSCRIPTS | IN | M | medium | governance instruments | (triage Card E12-N-CLOUD-TRANSCRIPTS: a cloud seat publishes at exit its own transcript's usage rows and session_yield.py's count lines to a ref the beat collects, so tokens_per_change and the cloud-class yield rows read. No transcript content beyond usage counts is published (CLAUDE.md, what the repository may carry) | - | ADR-R12-025 | 2026-12-22T11:06 -> 2026-12-23T17:52 |
| R12-EVAL-RULE-YIELD | IN | M | medium | governance instruments | (triage Card E12-N-RULE-YIELD: each bug-class instance carries the date of the merge that introduced it (1227 rows, most derivable from their pull request) | - | ADR-R12-025 | 2026-12-23T17:52 -> 2026-12-25T00:38 |
| R12-EVAL-REGRET-INSTALLS | CORE | L | medium | entity and service surface | (triage Card E12-N-REGRET-INSTALLS: the diagnostics bundle keeps, per decision time, the price and weather forecast as issued, so regret_oracle.py installs --bundle reads C_same per install-day, and D15's step 9 reads it. A product change to what the bundle records (it grows by the horizon's forecast per decision) | - | designer owed | 2026-12-21T00:00 -> 2026-12-22T11:06 |
| R12-EVAL-R-WORKFLOWS | IN | S | medium | governance instruments | (triage Card E12-R-WORKFLOWS: remove the two retired workflow scripts and the references a tracked check holds to them (tests/closure.py's node --check list, the closure records) | - | ADR-R12-025 | 2026-12-23T21:29 -> 2026-12-24T17:48 |
| R12-EVAL-DX0-READ | C | S | medium | governance text | (triage Card E12-N-DX0-READ: DX0 stays unscored in every pushed evaluation by design; its yield is read only in the owner's private record, and the evaluation keeps the row on that NO-READ. One sentence in the brief; nothing about any DX0 finding is pushed. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71) | - | ADR-R12-025 | 2026-12-23T21:22 -> 2026-12-24T17:41 |
| R12-OBJECTIVE-THRESHOLDS | C | S | medium | governance text | (triage Cards E12-T-closure_slip_ceiling, -band_lead_time, -band_closure_slip, -band_tokens_per_change (owner: 'Set 0.2 where proposed') | - | ADR-R12-025 | 2026-12-24T17:41 -> 2026-12-25T14:00 |
| R12-HARN-D15-INPUTS | D3 | M | medium | test suite | (triage D15's inputs: a cold-restart arm in tests/replay.py's run_fixture, so D15.M8's unsolved_publish anomaly reproduces through debug_replay (round 11 D15-s3 unfinished: 'unsolved_publish (needs a cold-restart arm in run_fixture) | - | ADR-R12-028 | 2026-12-22T09:57 -> 2026-12-23T16:43 |
| R12-HARN-D2-M5 | D3 | M | medium | test suite | (triage D2.M5's harness: a live coordinator per layout and an emitter config mapping (floor or radiators) | - | ADR-R12-028 | 2026-12-22T11:06 -> 2026-12-23T17:52 |
| R12-HARN-D6-M2 | D3 | L | medium | test suite | (triage D6.M2's harnesses: a config-flow harness, a coordinator harness and a golden-scenario harness that claim checks run against (round 11 examined 9,742 of 20,782 claim units) | - | ADR-R12-028 | 2026-12-21T00:00 -> 2026-12-22T11:32 |
| R12-HARN-D14-GH | IN | M | medium | governance instruments | (triage D14's GitHub and Actions reading arm: one reader that writes the 7 input rows D14.M3 and D14.M4 lacked (check-runs at recarry heads, reviewed against merged patch ids, the blocked-verdict population and the like) | - | ADR-R12-028 | 2026-12-22T09:57 -> 2026-12-23T16:43 |
| R12-D6-UNIT-ROWS | C | S | medium | governance text | (triage A carry into D6.md by finding-propagation.md: every claim unit gets a row, and no seat leaves units unrowed 'outside the hand checks' (round 11's D6-s3 and D6-s5) | - | ADR-R12-028 | 2026-12-23T19:54 -> 2026-12-24T16:13 |
| R12-CATCHUP-D15-M1 | F | S | medium | finders | (triage Catch-up finder pass for D15.M1 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-HARN-D15-INPUTS | ADR-R12-028 | 2026-12-23T16:43 -> 2026-12-23T20:43 |
| R12-CATCHUP-D15-M8 | F | S | medium | finders | (triage Catch-up finder pass for D15.M8 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-HARN-D15-INPUTS | ADR-R12-028 | 2026-12-23T16:43 -> 2026-12-23T20:43 |
| R12-CATCHUP-D15-M9 | F | S | medium | finders | (triage Catch-up finder pass for D15.M9 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-EVAL-REGRET-INSTALLS | ADR-R12-028 | 2026-12-22T11:06 -> 2026-12-22T15:06 |
| R12-CATCHUP-D2-M5 | F | S | medium | finders | (triage Catch-up finder pass for D2.M5 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-HARN-D2-M5 | ADR-R12-028 | 2026-12-23T17:52 -> 2026-12-23T21:16 |
| R12-CATCHUP-D6-M2 | F | S | medium | finders | (triage Catch-up finder pass for D6.M2 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-HARN-D6-M2, R12-D6-UNIT-ROWS | ADR-R12-028 | 2026-12-24T17:02 -> 2026-12-24T20:56 |
| R12-CATCHUP-D14-M3M4 | F | S | medium | finders | (triage Catch-up finder pass for D14.M3 and D14.M4 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files) | R12-HARN-D14-GH | ADR-R12-028 | 2026-12-23T17:52 -> 2026-12-23T21:22 |

Architect notes, one per group (the same text is the roster draft's `architect_note`):

**R12-SEAM-kernel-time** (M, shared kernel; hot files: none). drift owns every instant: zoned differences and shifts through its UTC helpers, persisted instants through stored_instant, naive-to-aware comparison through comparable_ts, and its parsers bound representable-but-huge input. 4569 (dhw_approach across DST) is merged into 4711: one root, the helpers bypassed. 5 issues (1 merged in), 6 finding ids, size M; class tags P1, P2, P7. Plan: ADR-R12-001 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-dead-state** (S, shared kernel; hot files: config_flow.py, const.py, __init__.py). Test-oracle symbols in production (config_flow menu views, const.PLATFORMS, __init__._LAZY_ATTRS) and two dead name-kept members: the suite reads the owner's own structure instead (_MENU_NODES, __init__.PLATFORM_LIST); nothing the product reaches is removed. 1 issues (0 merged in), 3 finding ids, size S; class tags N-structure-blind. Plan: ADR-R12-009 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-inputs-freshness** (L, input boundary; hot files: coordinator.py, tests/features_inputs.py, freq_control.py, tests/features.py, const.py, tests/features_cycle.py, strings.js, docs/configuration.md). InputReader is the one age gate: every live value the cycle reads (irradiance, PV export price, compressor frequency, meter, DHW inlet, room-source probes, grid-fee entity, external-heat slots) passes its age and its on-change limit, and an unavailable source is reported as missing, never replaced by an invented value (4446 merged into 4492: one fallback trajectory). Prework: prework/r12/4491 READY is the start; prework/r12/4492 (no STATUS line) is a delta the fixer re-verifies before use. 10 issues (1 merged in), 10 finding ids, size L; class tags N-no-expiry, N-staleness, N12-fabricated-fallback, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-inputs-guards** (M, input boundary; hot files: inputs.py, tests/features_inputs.py, tests/features.py, wood_fuel.py). InputReader's finiteness guard runs after unit conversion, read_state publishes None for an absent mode entity, a step-0 set-point entity cannot divide by zero, read/read_state share one recorded-begin block, and the what-if wood override parsers refuse non-finite numbers. 5 issues (0 merged in), 5 finding ids, size M; class tags I1, N-duplicated-rule, P1. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-entry-config** (M, input boundary; hot files: entry_config.py, coordinator.py, docs/configuration.md). EntryConfig is the one parser of a stored option: raw float()/or-default readers and the coordinator's ten inline readers go through it, a migrated list/dict choice is normalised, credentials and required sources live in entry.data, a settings reset keeps the room-source kind and combi flag, and on/off vocabularies are inputs.parse_bool's. 6 issues (0 merged in), 6 finding ids, size M; class tags N-duplicated-rule, N-entry-data-placement, N12-reset-scope, P1, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-store** (M, persisted store; hot files: defrost.py, legionella.py, dhw_learning.py, room_record.py, tests/features_inputs.py, tests/finite_boundary.py). A load admits a record whole or refuses it loudly: an indexed key missing raises no setup failure, ahead-of-clock instants (ISO and epoch, 4482 merged into 4481) are bounded at load, scrubbed leaves and unreadable grids log once, and a loader read failure never saves its default over the record. Prework: prework/r12/4496 READY is the start; prework/r12/4480 (no STATUS line) is re-verified before use. 6 issues (1 merged in), 6 finding ids, size M; class tags N-future-instant, N-swallowed-failure, N12-default-overwrites-store, P1. Plan: ADR-R12-003 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-plant-laws** (L, plant model; hot files: coordinator.py, scenario_savings.py, sysid.py, thermal_model.py, tests/features_model.py, tests/mutation_table.py, wood_fuel.py). One owner per physical law: delivered heat everywhere through the part-load law (4656 merged into 4706), the resistive floor after the derate, a supply ceiling on unvalved direct plants, an inlet floor on combi stores, energy conserved in apply_dhw_coil, COP cells bounded by Carnot, the three laws spelled in scalar, batch and valve_store paths shared, battery's three copied rules one, wood_fuel.night_advice's no-advice record one, and the preset derive keeps upstairs slab mass. Hot-file order behind round 11's R11-OWNER-TWO-TANK-COUPLING-COP (thermal_model.py, valve_store.py). 11 issues (1 merged in), 11 finding ids, size L; class tags I1, N-duplicated-rule, N-wrong-law, N12-energy-not-conserved, N12-missing-physical-bound, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-plant-shape** (M, plant model; hot files: thermal_model.py, pump_arbiter.py, docs/configuration.md, tests/features.py, topology.py, www/heatpump-optimizer-card.js). The configured plant decides which features are on: switch-only plants never plan below p_min, saving upper/lower heat loss at Automatic turns the two-zone model on, saved hot-water windows turn dhw on, the one-zone direct curve reads the configured heat loss, a declared pump estimate does not earn measured_heat, holiday hot-water windows default to everyday, and the sensor advisor lists only probes the plant has. 7 issues (0 merged in), 7 finding ids, size M; class tags I1, N-dead-input, N12-feature-ungated, P2. Plan: ADR-R12-004 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-learners-sysid** (L, learners; hot files: sysid.py, tests/features.py, coordinator.py, services.py, tests/guard_pins.py, room_record.py, sensor.py). The adoption gate prices every error it can be told (COP, outdoor reading, drifting room sensor), the arm-time predictor reads the slab's settle hold, the heat-loss scale and internal-gain clip are not confounded, refit adoption waits for the thermal store read, replay failures log, zero-heat intervals never fold into the COP learner, room separability returns no value on an empty ring, and the least-squares fit leaves the event loop. Prework: prework/r12/4360 (no STATUS line) is re-verified before use. 10 issues (0 merged in), 10 finding ids, size L; class tags I1, N-confounded-learner, N-restore-race, N-swallowed-failure, N12-empty-collection-raise, P10, P5. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-learners-admission** (M, learners; hot files: climate.py, coordinator.py, tests/entities.py, tests/features_actuation.py, tests/features_model.py, tests/harness.py, accuracy.py, tests/features.py). learning_freeze is the one predicate on which interval a learner takes: the setpoint override goes through it, a hybrid source owning DHW freezes the PLANT-kind tank learners, a thermostat override reaches the comfort learner after a reload, an armed experiment survives a restart, and a learned-values reset clears the room-source coefficient. Prework: prework/r12/4457 READY is the start. 6 issues (0 merged in), 8 finding ids, size M; class tags I1, N-restart, N12-reset-scope, P2. Plan: ADR-R12-005 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-learners-dhw** (M, learners; hot files: dhw_learning.py, coordinator.py, strings.json, translations/da.json, translations/de.json, translations/en.json, translations/fi.json, translations/nb.json, translations/sv.json, tests/features.py ...). A hot-water event is booked where it happened: the ChargeSettle window anchors on the charge, floor-censored draws do not pass the ceiling guard, an unseen DHW charge on a counter-metered pump is not space heat, a sub-1 K run is not replayed into the slab, a rollback restores the 24-hour draw profile, and a booster run between two cycles is booked as a hot-water rescue. Prework: prework/r12/4670 and prework/r12/4587 (no STATUS line) are re-verified before use. 6 issues (0 merged in), 6 finding ids, size M; class tags I1, N-confounded-learner, N-event-misattribution, N12-sampled-event-miss, N12-unscaled-threshold. Plan: ADR-R12-005 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-money-tariff** (L, money; hot files: coordinator.py, tests/closures.json, tests/features.py, tests/features_model.py, tests/guard_pins.py, grid_fee.py, docs/configuration.md, tests/features_plan.py, price_model.py). Prices and fees are priced where they are owned: the capacity cap at the COP of its own evidence, the k-th peak against what is already billed, one smooth top-k with one logistic kernel, rules-mode fee edges piecewise, grid-fee rate lines parsed per line, a price reply that covers no step at now refused, and external rows bounded by plausibility, not finiteness only. Prework: prework/r12/4653 and prework/r12/4439 (no STATUS line) are re-verified before use. 9 issues (0 merged in), 10 finding ids, size L; class tags I1, N-duplicated-rule, N-inverted-aggregate, N-no-expiry, N12-scope-mismatch, P1, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-money-settlement** (L, money; hot files: coordinator.py, optimizer.py, ledger.py, scenario_savings.py, tests/features.py, tests/guard_pins.py, scenario_offer.py). The ledger owns settlement, not the coordinator: a settled interval is booked piecewise at its own prices, fee and month, surplus-covered kWh at the export price, plan spend and savings percentage computed once, the scenario meter floor judged on the scenario's lines, the cop_degradation repair projects only with coverage, and every figure_currency call passes the adopted currency. 8 issues (0 merged in), 9 finding ids, size L; class tags I1, N-partial-window-extrapolation, N12-scope-mismatch, P2, P8. Plan: ADR-R12-006 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-money-scenario-hybrid** (M, money; hot files: scenario_offer.py, scenario_savings.py, wood_fuel.py). scenario_offer reads units and currency rules from their owners, once; hybrid_source decides 'source heat cheaper' and coerces its cost by one rule; the scenario train modules gain behavioural pins. 5 issues (0 merged in), 5 finding ids, size M; class tags I1, N-duplicated-rule, P2. Plan: ADR-R12-006 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-solver-objective** (L, solver; hot files: optimizer.py, strings.js, docs/configuration.md, thermal_model.py). The objective prices what the plan does: a cheaper two-zone basin found, day comfort held to day_end_hour, max_temperature priced like the minimum, terminal credit at the horizon's own refill price, combined grid draw spelled once, the priced duty switch not multiplying multi-starts, a valve hold with no write entity not planned, and the solve certificate run on DHW-enabled cells. 8 issues (0 merged in), 9 finding ids, size L; class tags N-duplicated-rule, N-solve-recompute, N12-feature-ungated, N12-objective-shape, P4. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-solver-publish** (M, solver; hot files: optimizer.py, docs/configuration.md, coordinator.py). What a plan publishes is what it solved: the unvalved two-zone buffer trajectory, the valved buffer in single-zone stored heat, predicted_cost on one draw basis, a preheat_weather label only on a weather change, a silent-mode cap named as such, and schedule rows carrying the DHW share. Each coordinator.data key this group corrects is declared in a package TypedDict on its path to coordinator.data (ADR-R12-007), which is the round's planned P6 move (untyped_payload_keys). 6 issues (0 merged in), 6 finding ids, size M; class tags N-dead-input, N12-partial-component-publish, N12-reason-misattribution, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-solver-dhw-legs** (M, solver; hot files: duty_switch.py, pump_arbiter.py, tests/features_plan.py, tests/guard_pins.py, tests/features.py, away.py, docs/how-it-works.md). duty_legs owns a both step's legs: a step collapsed to hot water prices no space draw, the hot-water leg is not decided by float noise or a leg measured from now, the planner's shortcuts are pinned, and away charges the tank for the away draw profile. Prework: prework/r12/4401 (no STATUS line) is re-verified before use. 4 issues (0 merged in), 6 finding ids, size M; class tags I1, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-modes** (M, cycle; hot files: away.py, optimizer.py, const.py, tests/features.py, coordinator.py, docs/how-it-works.md, tests/features_inputs.py, tests/mutation_table.py, tests/guard_pins.py, tests/entities.py ...). Away, holiday, comfort and manual modes each own one floor: the economy clamp never raises an away floor or lowers a night floor below its own, the away recovery ramp is sized to the comfort at the return time, comfort_band's pair checks are one, manual-plan pins act in comfort and boost, and the setback boundaries are pinned. Prework: prework/r12/4430 (no STATUS line) is re-verified before use. 6 issues (0 merged in), 8 finding ids, size M; class tags I1, N-duplicated-rule, N12-scope-mismatch, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-actuation-release** (L, actuation; hot files: off_restore.py, heat_curve.py, pump_arbiter.py, tests/features.py, tests/features_actuation.py, coordinator.py, tests/features_plan.py, docs/heat-curve.md, tests/features_model.py, tests/features_cycle.py ...). A write is landed only when read back: restore and release never count a call to an unavailable entity, heat_curve.publish answers False on a failed send and retries, the W3 latch releases, displace consumers are handed back when the plan lets go, a cycle failing in its reads hands back a stale plan's writes, a step-tail write is retried in its step, displace attributes publish only with a heat-curve surface, disinfection does not re-send off to a switch read back off, and a failing write logs once. Prework: prework/r12/4400, 4406, 4407 READY are the start, in that order (heat_curve.py and off_restore.py are shared); prework/r12/4398 (no STATUS line) is re-verified before use. 9 issues (0 merged in), 13 finding ids, size L; class tags N-log-flood, N-unreleased-hold, N12-unverified-write. Plan: ADR-R12-008 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-actuation-lifecycle** (M, actuation; hot files: coordinator.py, heat_curve.py, off_restore.py, pump_arbiter.py, tests/features_actuation.py, legionella.py, disinfection.py, tests/features.py, duty_switch.py). Unload is the lifecycle's last write: the supply restore waits for every armed write in flight, an unloaded entry's coordinator is released by the arbiter, the dhw_disinfection_switch_lost repair is deleted when it clears, and an unreadable duty-switch record warns once. Prework: prework/r12/4478 and 4462 READY are the start; prework/r12/4464 (no STATUS line) is re-verified before use. 4 issues (0 merged in), 4 finding ids, size M; class tags N-log-flood, N-registry-leak, N-restore-race, N-uncleared-issue. Plan: ADR-R12-008 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-actuation-feedback** (L, actuation; hot files: pump_arbiter.py, freq_control.py, tests/features.py, tests/features_plan.py, tests/mutation_table.py). The flow set-point feedback loop's authority is undecided: prework/r12/4402, 4403 and 4404 are BLOCKED on a design (the loop's down authority on an inlet-integrating controller; a stop memory the loop does not read; a dhw-only step on a tank above set-point less hysteresis, where the harness rewards the unsound fix). The designer states what the loop may move, what the arbiter books, and how a step the pump cannot start is dropped (dhw_start.drop_unstartable) rather than forced; frequency choice and the both-step heating leg follow the same booked-equals-delivered rule. Prework: prework/r12/4405 (no STATUS line) is re-verified before use. 6 issues (0 merged in), 6 finding ids, size L; class tags I1, N12-delivered-not-booked, N12-unrealisable-step. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-actuation-step** (M, actuation; hot files: pump_arbiter.py, tests/features.py, tests/features_actuation.py, coordinator.py, docs/configuration.md, README.md). Each step's writes belong to that step: an idle row in a held minimum run does not raise the tank set-point, partial-from-idle lands its set-points with the switch, a late actuation after a boundary does not re-publish step k-1, the 90-min hot-water cap counts DHW from both steps, Block Space Heating under duty control leaves the pump out of Heating, and the ECL110 displace window edges are pinned. Prework: prework/r12/4408, 4436, 4458 (no STATUS line) are re-verified before use. 6 issues (0 merged in), 6 finding ids, size M; class tags I1, N-mode-coupled-write, N-stale-step-actuation, P2. Plan: ADR-R12-008 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-cycle** (M, cycle; hot files: coordinator.py, thermal_model.py, docs/configuration.md). The cycle owns when and with what a solve runs: a what-if pair reads one snapshot, replay jobs get their own thermal model, a replaced context is read after the await, shutdown leaves the done callbacks' set alone, prices come through price_model's public reader, a refresh during the disinfection follower is queued, and the fewer-than-four-price-steps refusal is reachable or removed. 7 issues (0 merged in), 7 finding ids, size M; class tags N-dropped-refresh, N-restore-race, N-shared-config, N12-guard-wrong-quantity. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-config-flow-input** (L, config surface; hot files: config_flow.py, docs/configuration.md, quick_setup.py, topology.py, freq_control.py, comfort_band.py, strings.json, translations/da.json, translations/de.json, translations/en.json ...). A flow step writes only the fields it rendered: Continue setup keeps Quick setup and Pre-fill answers, a DSO product re-applies its row only when chosen, the discarded After-saving choice goes, Quick setup takes answers changed to no, the review lists every assigned slot, the Pre-fill page shows its documented fields, compressor Hz min/max are ordered, tibber_token is required where it is required, related fields sit together, and money fields go through _money. Prework: prework/r12/4417 (no STATUS line) is re-verified before use. 10 issues (0 merged in), 11 finding ids, size L; class tags N-dead-input, N12-flow-discards-input, N12-incomplete-enumeration, P2, P8. Plan: ADR-R12-010 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-config-validation** (M, config surface; hot files: config_flow.py, strings.json, translations/da.json, translations/de.json, translations/en.json, translations/fi.json, translations/nb.json, translations/sv.json, docs/configuration.md, tests/config_flow_steps.py ...). Every source a flow accepts is tested before it is stored: an entity price source, a plant identity another entry holds, a Tibber token's failure kinds logged; the assistant's parsers refuse hostile shapes and its sanitiser is linear; per-entry state moves to entry.runtime_data. Prework: prework/r12/4463 READY is the start (26 files: re-measure its footprint at the baseline). 6 issues (0 merged in), 6 finding ids, size M; class tags N-swallowed-failure, P1, P2. Plan: ADR-R12-010 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-entity-metadata** (L, entity and service surface; hot files: sensor.py, README.md, tests/entities.py, strings.js, coordinator.py, docs/configuration.md, docs/setup.md). Entity metadata states what the entity is: no reserved 'unknown' option, ENUM where the state set is closed, device class and entity category where they apply, a two-state icon for stateful binary sensors, distinct display names, and a second entry's names and entity_ids distinct from the first's. 8 issues (0 merged in), 8 finding ids, size L; class tags N-entity-metadata, N12-duplicate-display-name. Plan: ADR-R12-011 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-services-repairs** (M, entity and service surface; hot files: services.py, coordinator.py, tests/doc_claims.py). Action handlers raise without a WARNING first (4468 merged into 4467: one rule, log or raise), apply_topology validates after its own toggles, one validator per setting, diagnostics carry no bare Infinity, the accuracy_drift repair states its action, and entry parameters are typed. 7 issues (1 merged in), 7 finding ids, size M; class tags I5, N-duplicated-rule, N-log-flood, P1. Plan: ADR-R12-011 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-blueprints** (M, entity and service surface; hot files: inputs.py, ledger.py). Blueprints behave as documented: notify_on_manual_plan sends once per change, the notifications blueprint takes a future timestamp and renders the wood-without-price sentence, and entity selectors carry the integration filter. Prework: prework/r12/4459 READY is the start. 4 issues (0 merged in), 4 finding ids, size M; class tags P1. Plan: ADR-R12-011 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-card-data** (M, card; hot files: www/heatpump-optimizer-card.js, services.py, docs/dashboard-card.md, sensor.py). The card reads its data at the owner's units: the manual-setpoint step matches the stored mixing_valve_target grid, setConfig refuses a non-string currency, a wrong plan-sensor id is reported, and the valve advisor converts Fahrenheit before applying. 4 issues (0 merged in), 4 finding ids, size M; class tags N-step-grid, P1, P8. Plan: ADR-R12-012 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-card-visual** (M, card; hot files: www/heatpump-optimizer-card.js). The card paints from its tokens: slot-editor lanes and the savings chip at 3:1 or better, tick labels and Configure chip lines apart, Tab order by drawn position, type tokens for every text, helper text on the editor's fields. Hot-file order behind round 11's R11-OWNER-SETUP-PROCESS-VIEW if it is carried. 7 issues (0 merged in), 8 finding ids, size M; class tags P9. Plan: ADR-R12-012 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-test-barriers** (L, test suite; hot files: tests/entities.py, accuracy.py, tests/features.py, heat_energy.py, tests/finite_boundary.py). Each barrier in tests/entities.py, tests/features.py and tests/finite_boundary.py recognises every spelling of its rule, with a planted positive per spelling the finding names; two barriers are new (broad except below WARNING, a jump out of finally). 9 issues (0 merged in), 9 finding ids, size L; class tags N-finally-return, N-move-stale-path, N-structure-blind, N-swallowed-failure. Plan: ADR-R12-013 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-test-gates** (L, test suite; hot files: tests/stress.py, sensor.py, tests/replay.py, tests/closure.py, tests/doc_claims.py, tests/mutation_table.py, __init__.py, tests/entities.py). Each gate lane sees what it claims: cycle_lane's retained-bytes floor and loop_calls cover the whole cycle, the stress gate meters the warm-start path and a long-lived worker's retained growth per solve, replay judges state_class and temperature_delta units, closure.strace keeps node children, mutation_table gains an added-handler operator, and the claimnotes driver accepts a pre-stamp branch. Prework: prework/r12/4594 READY is the start; hot-file order with R12-CI-STRESS-SCOPE (tests/stress.py). 9 issues (0 merged in), 9 finding ids, size L; class tags I1, I2, N-stamp-claim-conflict, N12-detector-blind-spot. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-SEAM-structure-counters** (L, test suite; hot files: tests/structure.py, const.py, __init__.py). tests/structure.py's counters see every spelling their docstrings claim. The tools/audit/archscore paths the findings cite are read as evidence and never edited (ADR-R12-021). A counter that sees more raises a measured count: each re-record carries its reason in the commit, and any budget raise waits for the owner's confirmation before the push (CLAUDE.md rule 2). 8 issues (0 merged in), 18 finding ids, size L; class tags N-structure-blind. Plan: ADR-R12-014 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-merge-integrity** (M, governance instruments; hot files: tools/audit/seat/merge_pr.sh, dev/governance/roles/orchestrator.md, dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md, tests/closures.json, tools/audit/seat/proof_watch.py, tools/policy/budget_raise_gate.py, dev/governance/roles/COMMON.md, dev/programme/HANDOVER.md, tools/audit/seat/merge_train.py, tools/audit/seat/orchestrator_tick.py). No path lands a pull request on main without a green gate and an approving review at its head: the ruleset-toggle admin merge (4645, critical) refuses red-gate and unreviewed heads, a non-author verdict at head is provable, a window merge carries a postable approval, mandate_state refuses a grant whose body says an agent posted it, the live rulesets have an in-tree drift check, CODEOWNERS covers COMMON.md and the six ratchet graders, and the approval gates' head binding gets a stated diff-carry rule. Prework: prework/r12/4645, 4596, 4595 READY are the start, 4645 first. CODEOWNERS and the gates are policy: merges on the owner's approving review. 7 issues (0 merged in), 12 finding ids, size M; class tags I3, N-approval-rebuy. Plan: ADR-R12-015 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-scan-coverage** (L, governance instruments; hot files: dev/governance/roles/fixer.md, tools/audit/seat/ref_privacy.py, .github/workflows/governance.yml, tests/harness_headers.py, dev/audit/config/scopes.json, dev/audit/config/bugclasses.json, tools/audit/fold_ledger.py). Every scanner covers the scope it names: tmp_paths.py --check scans dev/audit/harnesses, the tmp_paths and ref_privacy self-tests assert the refusal exit, harness_headers runs dev/audit/harnesses, scopes.json passes its own live check in a CI step, mutation harnesses run under mutant_guard and fail on no match, and bugclasses detectors carry positive controls. Prework: prework/r12/4598 READY is the start; hot-file order after R12-INSTR-REF-PRIVACY-ATTRIB (ref_privacy.py). 8 issues (0 merged in), 8 finding ids, size L; class tags I1, I3, I5. Plan: ADR-R12-015 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-selftest-seat** (L, governance instruments; hot files: tools/audit/fold_ledger.py, tools/audit/seat/ci_probe.py, tools/audit/text_ledger.py, tools/audit/seat/plan_audit.py, tools/audit/seat/r10_deeplink_mutants.py, tools/audit/seat/merge_pr.sh, tools/audit/seat/bus.sh, tools/audit/seat/orchestrator_tick.py). One live control per documented refusal in tools/audit/seat and its neighbours (fold_ledger, agy_dispatch_brief, agy_compact_done, ci_pause, ci_probe, agy_cloud_dispatch, text_ledger, plan_audit, worktree_gc, the dead mutant drivers, scorecard, merge_pr.sh HEAD MOVED, inherited_red). Light carries: a self-test row each. #4380 is a code defect, not a comment: orchestrator_tick.py parses --grace-hours (line 6094 at b29766d502) and no caller passes args.grace_hours to Tick; the fix wires or removes the flag, with a self-test row, and corrects its stale comments. 14 issues (0 merged in), 14 finding ids, size L; class tags I1, I3, I5. Plan: ADR-R12-016 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-selftest-policy** (L, governance instruments; hot files: tools/policy/policy_lint.mjs, tools/policy/budget_raise_gate.py, tools/release/stamp.py, tools/pr/app_push.sh, .github/workflows/governance.yml). One live control per documented refusal in tools/policy, tools/release, tools/pr, the .claude hooks and the arch-score gate's one-sided refusal (a control beside gate.py; score.py, vector.py, weights and calibration untouched). Light carries. 9 issues (0 merged in), 13 finding ids, size L; class tags I1. Plan: ADR-R12-016 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-ci-hazards** (M, governance instruments; hot files: .github/workflows/nightly.yml, tools/audit/seat/merge_train.py, tools/pr/app_push.sh, tools/pr/prepr.sh, tools/audit/seat/ci_probe.py, tools/audit/seat/pr_args.sh, tools/audit/seat/bus.sh, tools/audit/text_ledger.py, tools/policy/agreement.mjs, tools/audit/seat/postmerge.py). CI-reading instruments read only final state: record_row's automerge guard waits for a live ci.yml run, the recarry path grades a main merge into a reviewed head, ci_probe cancel has a live-head and namespace guard, shell_hazard judges whole files and the HOME-before-shim self-test, text_ledger's C-like scanner keeps newlines, and agreement.mjs finds a grammar wherever it is declared. 7 issues (0 merged in), 7 finding ids, size M; class tags I4, N-host-platform-unrun, N-instrument-locator, N-livehead-operator-cancel, N-postreview-merge-red, N-provisional-gate-red-read-final. Plan: ADR-R12-016 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-metrics** (L, governance instruments; hot files: .github/workflows/nightly.yml, .github/workflows/ci.yml, tools/audit/seat/bus.sh, tools/policy/policy_lint.mjs, .github/workflows/governance.yml). The process metrics read what they name: CFR keyed per workflow on a stable name, merge-keyed CFR counting only the gate's own runs, cfr_exclusions matching the delivered job, governance_cost counting body rounds and the merge-commit run, VERDICT_CLASSES teaching every class word in use, the friction keyer following moved contracts, policy_lint --stats typing group-id lanes, reading a verdict below the first line, retrying a 5xx and printing its histogram, and the friction detector seeing every recurring id. 12 issues (0 merged in), 16 finding ids, size L; class tags I4, N-move-stale-path, N-silent-zero, N-vocabulary-drift, N12-detector-blind-spot. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-record-contracts** (M, governance text; hot files: tools/audit/seat/orchestrator_tick.py, dev/governance/rules/defect-root-cause.md, tools/audit/fold_ledger.py, tools/policy/policy_lint.mjs, dev/audit/README.md, dev/governance/roles/COMMON.md, tests/harness_headers.py). A record shape a policy states is checked by a script: the #3394 disposition line per merge (record merges included), the root-cause record shape, the harness contract's thread-pin and RESULT shapes; and the three friction items past the third instance get their RCA records. The #3394 line is posted by tools/audit/seat/postmerge.py, which R12-INSTR-OWED-LINES also edits: if this fix lands there, it goes after that group in the hot-file order. Policy text merges on the owner's approving review. 4 issues (0 merged in), 4 finding ids, size M; class tags N-silent-stop, N12-unchecked-contract. Plan: ADR-R12-016 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-policy-dedup** (M, governance text; hot files: dev/governance/rules/defect-root-cause.md, dev/governance/dimensions/D9.md, dev/governance/roles/orchestrator.md, dev/governance/decisions/0011-app-authored-identity.md, dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md, tools/policy/budget_raise_gate.py, README.md, tools/policy/rules_sync.mjs). Each mandate is stated once, in its owner's file, and cited elsewhere: the steward skill, six duplicated mandates, decisions against their contracts, RULINGS.md entries now policy, decision status lines checked, stop-selfcheck's POLICY_PREFIXES matching policy_lint, and pre-edit.sh refusing .claude/rules/**. Policy: merges on the owner's approving review. 7 issues (0 merged in), 14 finding ids, size M; class tags I4, N-duplicated-rule. Plan: ADR-R12-017 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-supply-chain** (S, governance instruments; hot files: none). release.yml and codeql.yml grant write per job, not at top level; the release zip carries a provenance attestation. Workflow changes: the owner reviews .github/. 2 issues (0 merged in), 3 finding ids, size S; class tags none. Plan: ADR-R12-015 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-product-strings** (L, entity and service surface; hot files: price_model.py, strings.js, comfort_band.py, assistant_flow.py, docs/configuration.md, services.py, entry_config.py, sensor.py, climate.py, topology.py ...). strings.json, the translations, topology captions, card notes and entry_config texts state what the code does, after the behaviour groups that change it. Light text carries. 11 issues (0 merged in), 24 finding ids, size L; class tags I5, N-copy-style, N12-translation-drop. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-docs-setup** (L, reader docs; hot files: README.md, ledger.py, docs/setup.md, sysid.py, tests/doc_claims.py, tests/harness.py, scenario_offer.py, quick_setup.py, docs/configuration.md, config_flow.py ...). README.md, docs/setup.md, docs/configuration.md and docs/CONTRIBUTING.md state the shipped flow (4520 merged into 4367: the finish menu's count in two places). After the config and money behaviour groups, and after round 11's R11-DOCS-TRUTH-DELTA carries if carried. 13 issues (1 merged in), 22 finding ids, size L; class tags I5. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-docs-mechanics** (L, reader docs; hot files: docs/heat-curve.md, docs/how-it-works.md, docs/configuration.md, grid_fee.py, thermal_model.py, sysid.py, strings.js, docs/dashboard-card.md, www/heatpump-optimizer-card.js, README.md ...). docs/how-it-works.md, heat-curve.md, dashboard-card.md, architecture.md and the blueprint pages state the mechanics the code runs, with every figure's basis; long sentences split; the unreachable ecl110 stub linked or dropped from the count. 13 issues (0 merged in), 15 finding ids, size L; class tags I5, N-comment-style, N-orphan-doc. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-comments-production** (M, outside the package; hot files: www/heatpump-optimizer-card.js, optimizer.py, thermal_model.py, coordinator.py, config_flow.py, const.py, __init__.py, defrost.py, dhw_learning.py). Production comments that contradict code or name dead references, and sentences over 40 words, in the card and the package (4388 merged into 4387). After the behaviour groups touching the same files, by hot-file order. 4 issues (1 merged in), 65 finding ids, size M; class tags I5, N-comment-style. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-comments-tooling** (L, outside the package; hot files: tools/audit/seat/merge_train.py, tools/audit/seat/r10_deeplink_mutants.py, tools/audit/seat/plan_audit.py, tools/audit/seat/pr_args.sh, tools/audit/seat/proof_watch.py, tools/policy/agreement.mjs, tools/policy/policy_lint.mjs, tools/pr/prepr.sh, tools/release/stamp.py, tools/plan/replan.py ...). Comments in tools/, dev/audit/harnesses, tests/hastub and the test suite that contradict code or name dead references, and sentences over 40 words (4392 into 4391, 4394 into 4393). Hot-file order, not edges: after R12-GOV-selftest-seat, R12-GOV-ci-hazards and R12-SEAM-test-barriers on the files they share (tests/entities.py, tests/finite_boundary.py, tools/audit/seat/*). 13 issues (2 merged in), 188 finding ids, size L; class tags I5, N-comment-style. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-TEXT-dev-docs** (L, governance text; hot files: dev/governance/dimensions/D17.md, dev/governance/dimensions/D7.md, tests/features.py, dev/governance/roles/fixer.md, dev/governance/decisions/0011-app-authored-identity.md, dev/governance/roles/orchestrator.md, .github/workflows/ci.yml, dev/audit/README.md, dev/programme/HANDOVER.md, tools/policy/policy_lint.mjs ...). Development-record text states the tree: dimension briefs, policy citations, HANDOVER.md traps, dev/README and dev/audit/README, the plan-2026-09 page, tests/README.md, the seat instrument pages, the strict-typing row, and the two release-note bodies that miscount merges (bodies only; headings are stamp.py's). Policy files merge on the owner's approving review. 10 issues (0 merged in), 30 finding ids, size L; class tags I5. Plan: ADR-R12-018 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-ARCHSCORE-COUNTERS** (M, governance instruments; hot files: tests/structure.py, tests/entities.py). The six archscore counter blind spots (unread_private_globals, hub_solve_writes, untyped_payload_keys, family_splits, unused_boundary_imports, card_dead_definitions) are fixed at round 12's start (owner ruling on card C1, 2026-12-20). Weights and calibration are untouched. The round's end-to-end dS is read with the scorer taken from <BASE>; the corrected scorer's reading of the same pair is recorded beside it (ADR-R12-021). Each counter carries a planted spelling that reads 0 before and 1 after, and a seen spelling whose count does not move. 6 issues (0 merged in), 14 finding ids, size M; class tags N-structure-blind. Plan: ADR-R12-021 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-GOV-identity-exemption** (S, governance text; hot files: tools/release/stamp.py, dev/governance/decisions/0011-app-authored-identity.md). CLAUDE.md Identity records an exemption naming the two commit classes that reach main without a pull request: the stamp push over the deploy key and the record pushes (owner ruling on card C2, option a, 2026-12-20). The Scorecard reading stays as measured; the exemption names each class, and a planted direct push by any other identity still counts. Policy: approved by the orchestrator under mandate 7761231887 once its reviewer returns merge (relayed ruling, ADR-R12-023). 1 issues (0 merged in), 1 finding ids, size S; class tags I3. Plan: ADR-R12-023 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

**R12-INSTR-REF-PRIVACY-ATTRIB** (S, governance instruments; hot files: tools/audit/seat/ref_privacy.py, tools/policy/agreement.mjs). ref_privacy's ATTRIBUTION classes widen to any Co-authored-by trailer naming a tool account and any agent session link, both readers held to one answer by agreement.mjs; control: a human co-author trailer with a numbered noreply address stays accepted (triage P805). Source: dev/programme/triage/r11-roundend.md P805. gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-INSTR-PREPR-SIMPLIFY** (M, governance instruments; hot files: tools/pr/prepr.sh, tools/audit/seat/cloud_relay.sh). The scoped prepr is the default for openers, updaters and the relay; a full run takes an explicit opt-in naming its reason; a check_scopes arm runs only when the diff touches a D5 or D6 ledger file; update_pr.sh's author check (P811) is decided here (triage P806). Source: dev/programme/triage/r11-roundend.md P806 (+P811, P822 carry 3, P839, P840, P841). gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-CI-STRESS-SCOPE** (S, governance instruments; hot files: tests/stress.py). The stress lane runs on a pull request whose diff touches tests/stress.py or tests/stress_budgets.json, and a static check refuses a memory record under 1.0 MiB; control: a planted 0.2 MiB row is refused, the current rows pass (triage P807). Source: dev/programme/triage/r11-roundend.md P807 (+P845; P831 deferred to it). gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-RATCHET-LOCAL-ROWS** (M, governance instruments; hot files: tests/structure.py). For a ratchet row absent from the merge base, pass iff measure(HEAD) - measure(merge base) is within the allowed delta; control: #3735's run pair reads red under the absolute rule and green under the delta. It changes what CLAUDE.md rule 2 reads, so it merges only on the owner's approving review (triage P808). Source: dev/programme/triage/r11-roundend.md P808 (+R11-RATCHET-NEW-ROW-OWN-PR by P826). gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-INSTR-OWED-LINES** (M, governance instruments; hot files: tools/audit/seat/bus.sh, tools/audit/seat/postmerge.py). DESIGNER OWED on a revise verdict with no newer designer dispatch (verdict file read case-insensitively), a postmerge step marking each non-required red OWNED, INHERITED or OWED, and a PR-UNOWNED board line; each arm with a self-test row and an unreadable arm (triage P809). Source: dev/programme/triage/r11-roundend.md P809 (+P846). gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-DESIGN-REVIEW-READINESS** (L, governance instruments; hot files: tools/audit/seat/bus.sh, tools/audit/seat/merge_train.py). A design group (designer.md): one readiness verdict read by the review gate and the train, the CI sources it accepts (GitHub checks, a ciproxy result at the exact head) and the bot commits a result survives; its inputs (block share, head-to-reviewer median) are re-measured at round 12's start (triage P810). Source: dev/programme/triage/r11-roundend.md P810 (+P833 to P838, P847). gates_finders false (owner ruling 2026-12-19 ~14:45Z).

**R12-EVAL-COVERAGE** (M, governance text; hot files: dev/audit/config/scopes.json, dev/governance/dimensions/D14.md, dev/governance/dimensions/D15.md, dev/governance/dimensions/D17.md, dev/governance/dimensions/D6.md, dev/governance/dimensions/D7.md, dev/governance/dimensions/D9.md). Card E12-COVERAGE (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71): scopes.json is what audit-find.js dispatches from; more finder seats on the steps below 1, and the D5/D6 re-split owed at the baseline is the same edit of scopes.json (finder-cut README step 0). Built beside the finders during the round. The D5/D6 re-split at the baseline stays with the start evaluation (finder-cut README step 0), not this group. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-D12** (S, governance text; hot files: none). Card E12-D12 (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71): D12's cell ledger in the format product_reads.py generality reads, one row per cell, and pair cells counted only on a run whose generator drew them. Built beside the finders. Until D12.md and D16.md merge, the ledger format is carried in the finder prompts by cut_prompts.py (handoff/r12-finder-cut 1ddb3cc11f). Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-D16** (S, governance text; hot files: none). Card E12-D16 (accepted; non-gating since the owner's ruling of 2026-12-20 ~10:20Z, transcribed at handoff/r12-evaluation 15632f0f71): D16's report carries its cell ledger in product_reads.py operation's format, re-cut to the universe enumerate.py d16-writes --cells prints at the baseline; the seed ledger's moved site re-keyed or dropped. Built beside the finders. Until D12.md and D16.md merge, the ledger format is carried in the finder prompts by cut_prompts.py (handoff/r12-finder-cut 1ddb3cc11f). Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-INSTR-D5-SEAT-CONTINGENT** (S, governance instruments; hot files: dev/audit/config/scopes.json). Contingent (owner ruling R12-PREP-C5, 2026-12-20): runs only if a D5 seat reads above ledger.max_units 4500 at the <BASE> candidate (`python3 -I tools/audit/check_scopes.py --repo . --ref <candidate> --round 12` and finder-cut glob_units.py). Then it adds a seat (audit-find.js BOXES) or splits tests/features.py on the file axis (D5-s7 read 4456 units at the dry run, D5-s9 4460), and lands before <BASE>. If no seat is over, the group closes as not needed with the reading. Plan: ADR-R12-027 is its approved shape.

**R12-0018-TRIM-DEFINITIONS** (M, governance text; hot files: none). Cards E12-TRIM-INTAKE-ATTRIBUTION (the 365 intake findings count as round-12 finds) and E12-TRIM-COVERAGE option (b) (a cell outside W counts as examined when the intake sweep at 20d2f3a9 examined it and neither it nor any file its closure reads has changed since). Two 0018 paragraphs (escapes, coverage), the escapes ledger's new column, and a null control per credited dimension where one can be built (a cell changed since 20d2f3a9 is not credited; a dimension the sweep did not run is not credited). gates_finders false: both cards carry gates_finders false in the evaluation, so check_scopes.py --round 12 prints them PARALLEL and does not require them merged at <BASE>. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-024 is its approved shape.

**R12-EVAL-COVERAGE-READ** (S, governance instruments; hot files: tools/audit/seat/round_metrics.py). Card E12-N-COVERAGE-READ: round_metrics.py prints coverage per dimension (least examined/universe over rotation.json's steps; a step with no row and a dimension not run count 0), carrying the intake sweep's rows under 0018's option (b) once R12-0018-TRIM-DEFINITIONS lands. Prototype: dev/audit/rounds/round12/evaluation/coverage_read.py. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-ROUND-METRICS** (M, governance instruments; hot files: tools/audit/seat/round_metrics.py). Card E12-ROUND-METRICS: round_baselines passes a POSIX pattern so the read is host-independent, and produce resumes until every concluded main push run and every CI run of the window has its job listing (product_green, restore, runner_s, loop_ledger gate reds read whole). Hot-file order with R12-EVAL-COVERAGE-READ on round_metrics.py. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-CONVERGENCE-FIELDS** (M, governance text; hot files: dev/governance/roles/orchestrator.md). Card E12-N-CONVERGENCE-FIELDS: the post-merge record writes the fields loop_ledger.py owes (found_by, owned_by, caused_by; family, cm_kind with an rca) by roster_edit.py set-field, and the round's close refuses while loop_ledger.py prints an owing group unrecorded. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-CLOUD-TRANSCRIPTS** (M, governance instruments; hot files: none). Card E12-N-CLOUD-TRANSCRIPTS: a cloud seat publishes at exit its own transcript's usage rows and session_yield.py's count lines to a ref the beat collects, so tokens_per_change and the cloud-class yield rows read. No transcript content beyond usage counts is published (CLAUDE.md, what the repository may carry). Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-RULE-YIELD** (M, governance instruments; hot files: dev/audit/config/bugclasses.json, tools/audit/fold_ledger.py). Card E12-N-RULE-YIELD: each bug-class instance carries the date of the merge that introduced it (1227 rows, most derivable from their pull request) and each rule names the class it bars, so fold_ledger.py prints instances after the rule merged. Hot-file order with R12-GOV-scan-coverage on bugclasses.json. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-REGRET-INSTALLS** (L, entity and service surface; hot files: dev/governance/dimensions/D15.md). Card E12-N-REGRET-INSTALLS: the diagnostics bundle keeps, per decision time, the price and weather forecast as issued, so regret_oracle.py installs --bundle reads C_same per install-day, and D15's step 9 reads it. A product change to what the bundle records (it grows by the horizon's forecast per decision): designer owed (new behaviour), D12 combination matrix and null control (regret reads 0 on a flat price). The edited product files are the design's to name; diagnostics.py is the expected one. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: designer owed (designer.md), design review before the fixer.

**R12-EVAL-R-WORKFLOWS** (S, governance instruments; hot files: tests/closure.py, tests/closures.json). Card E12-R-WORKFLOWS: remove the two retired workflow scripts and the references a tracked check holds to them (tests/closure.py's node --check list, the closure records). Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-EVAL-DX0-READ** (S, governance text; hot files: none). Card E12-N-DX0-READ: DX0 stays unscored in every pushed evaluation by design; its yield is read only in the owner's private record, and the evaluation keeps the row on that NO-READ. One sentence in the brief; nothing about any DX0 finding is pushed. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-OBJECTIVE-THRESHOLDS** (S, governance text; hot files: none). Cards E12-T-closure_slip_ceiling, -band_lead_time, -band_closure_slip, -band_tokens_per_change (owner: 'Set 0.2 where proposed'): each `thresholds.<key>.value` becomes 0.2. band_model_gap stays null: no value was proposed and its card was not accepted. objective.json is owner-only (its _rule; CODEOWNERS). Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.

**R12-HARN-D15-INPUTS** (M, test suite; hot files: tests/replay.py, dev/governance/dimensions/D15.md). D15's inputs: a cold-restart arm in tests/replay.py's run_fixture, so D15.M8's unsolved_publish anomaly reproduces through debug_replay (round 11 D15-s3 unfinished: 'unsolved_publish (needs a cold-restart arm in run_fixture)'), and a second diagnostics bundle for D15.M1 (round 11 had only the 2026-11-16 download). The bundle stays on the owner's host with D15's local seats (privacy placement); the tree carries only the arm and how a seat names a bundle. Beside R12-EVAL-REGRET-INSTALLS, which serves D15.M9. gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

**R12-HARN-D2-M5** (M, test suite; hot files: none). D2.M5's harness: a live coordinator per layout and an emitter config mapping (floor or radiators) for the booked-against-metered check of _accumulate_energy; round 11's D2-s3 reached 19 of 29 M5 cells and left the 10 layout x emitter cells unreached ('needs a live coordinator per layout and an emitter config mapping ... no harness written'). gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

**R12-HARN-D6-M2** (L, test suite; hot files: none). D6.M2's harnesses: a config-flow harness, a coordinator harness and a golden-scenario harness that claim checks run against (round 11 examined 9,742 of 20,782 claim units). Claims whose only evidence is GitHub history stay outside D6. gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

**R12-HARN-D14-GH** (M, governance instruments; hot files: dev/governance/dimensions/D14.md). D14's GitHub and Actions reading arm: one reader that writes the 7 input rows D14.M3 and D14.M4 lacked (check-runs at recarry heads, reviewed against merged patch ids, the blocked-verdict population and the like) to a file the D14 seat reads, so the seat itself still does not read GitHub. D14.md names the file. gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

**R12-D6-UNIT-ROWS** (S, governance text; hot files: dev/governance/dimensions/D6.md). A carry into D6.md by finding-propagation.md: every claim unit gets a row, and no seat leaves units unrowed 'outside the hand checks' (round 11's D6-s3 and D6-s5). Hot-file order after R12-EVAL-COVERAGE on D6.md. gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

**R12-CATCHUP-D15-M1** (S, finders; hot files: none). Catch-up finder pass for D15.M1 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-HARN-D15-INPUTS merges, the orchestrator dispatches a catch-up seat for exactly D15.M1's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (D15-s1 4.0 h; one seat (local, privacy placement)).

**R12-CATCHUP-D15-M8** (S, finders; hot files: none). Catch-up finder pass for D15.M8 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-HARN-D15-INPUTS merges, the orchestrator dispatches a catch-up seat for exactly D15.M8's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (D15-s3 4.0 h; one seat (local, privacy placement)).

**R12-CATCHUP-D15-M9** (S, finders; hot files: none). Catch-up finder pass for D15.M9 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-EVAL-REGRET-INSTALLS merges, the orchestrator dispatches a catch-up seat for exactly D15.M9's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (D15-s3 4.0 h; one seat (local, privacy placement)).

**R12-CATCHUP-D2-M5** (S, finders; hot files: none). Catch-up finder pass for D2.M5 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-HARN-D2-M5 merges, the orchestrator dispatches a catch-up seat for exactly D2.M5's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (D2-s3 3.4 h; one seat).

**R12-CATCHUP-D6-M2** (S, finders; hot files: none). Catch-up finder pass for D6.M2 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-HARN-D6-M2, R12-D6-UNIT-ROWS merges, the orchestrator dispatches a catch-up seat for exactly D6.M2's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (the fired D6 seats in parallel, each on its own M2 cells: D6-s1 2.6 h, D6-s2 3.5 h, D6-s3 3.5 h, D6-s5 3.9 h, D6-s7 2.5 h; the group's minutes are the longest, 3.9 h).

**R12-CATCHUP-D14-M3M4** (S, finders; hot files: none). Catch-up finder pass for D14.M3 and D14.M4 (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator). When R12-HARN-D14-GH merges, the orchestrator dispatches a catch-up seat for exactly D14.M3 and D14.M4's cells, at the merge SHA, restricted to the round-12 cut. Its findings enter the register through audit-find.js's catch-up batch (args.defer, the 'catch-up batch' intake). It holds neither <BASE> nor the other finders, and it must finish before the round's register closes. A finder seat, not a pull request: priced from round 11's seat estimate (the D14 seats in parallel: D14-s1 2.5 h, D14-s2 3.5 h, D14-s3 3.5 h; the group's minutes are the longest, 3.5 h).

**The prerequisite graph** (`after` edges, Mikado style). An edge means the later group
reads something the earlier one establishes:

- R12-SEAM-kernel-time -> R12-SEAM-store: the store's instant bound reads `drift.stored_instant`.
- R12-SEAM-entry-config -> R12-SEAM-config-flow-input and -config-validation: flows store through `EntryConfig`.
- R12-SEAM-money-tariff -> R12-SEAM-money-settlement: piecewise booking reads the fee owner's piecewise edge.
- R12-SEAM-plant-laws -> R12-SEAM-solver-dhw-legs and -actuation-feedback: both read the part-load law owner.
- Behaviour -> text (ADR-R12-018): every R12-TEXT group after the behaviour groups that change its text.

Ten edges considered were cut, because each shared only a file. Each is a hot-file order instead:

- learners-admission -> learners-sysid
- settlement -> scenario-hybrid
- solver-objective -> solver-publish
- actuation-release -> actuation-lifecycle
- actuation-release -> actuation-step
- card-data -> card-visual
- REF-PRIVACY -> scan-coverage
- (revision 1) test-barriers, GOV-selftest-seat and GOV-ci-hazards -> TEXT-comments-tooling,
  which share only `tests/entities.py`, `tests/finite_boundary.py` and `tools/audit/seat/*`

## Step 5. ADRs

ADR-R12-001 to ADR-R12-027 are in `ADRS.md`. Forty-three of the 50 register groups have an
ADR that fixes their shape, so the designer is not dispatched for them. The designer is owed
for nine groups (R12-EVAL-REGRET-INSTALLS, a product change to the diagnostics bundle, is the ninth). The first seven are L groups whose shape an ADR cannot fix before
re-verification. The eighth is a group the triage made a design group:

| group | why a design |
|---|---|
| R12-SEAM-actuation-feedback | prework #4402, #4403 and #4404 are BLOCKED. The loop's down authority, a stop memory referenced to a supply the loop does not read, and a dhw-only step the pump cannot start are each outside an in-seam fix. #4404's harness rewards the unsound fix (forcing a start against `dhw_start.drop_unstartable`). Fable for the most complex architectural work (owner ruling 2026-11-15). |
| R12-SEAM-plant-laws | 11 issues over one law owner each, in `thermal_model.py`, which round 11's #4333 is still changing |
| R12-SEAM-learners-sysid | the adoption gate's error pricing (class P5, roll-up #4752) |
| R12-SEAM-money-tariff | the capacity cap's COP (#4653, high, a prework delta with no PREWORK.md) |
| R12-SEAM-solver-objective | objective shape (#4450, #4451) against the CPU budget (#4590) |
| R12-SEAM-test-gates | new memory and retention channels for the gate (#4591, #4594) |
| R12-GOV-metrics | the CFR keying model (#4513, #4515, #4516) |
| R12-DESIGN-REVIEW-READINESS | the triage made it a design group (P810) |
| R12-EVAL-REGRET-INSTALLS | a product change to what the diagnostics bundle records (new behaviour: design first, D12 matrix and null control) |

## Step 6. Moves to the programme target

The target is `score.py --diff <BASE> <main after the last merge>` at dS >= +22.7, read
admissible, with the counters on, attributed per move, spread over at least three scored
classes, and with no holdout regressing (`architect-planner.md`). **Every dS in this draft is
`pending-baseline`.** Neither the vector at the fork nor a move's prediction can be read before
`<BASE>` exists. These instruments are also not run on this machine (brief). Commands to run at
`<BASE>`, on a cloud seat:

```bash
python3 tools/audit/archscore/vector.py <BASE checkout> > fork.json        # the fork vector
python3 tools/audit/archscore/score.py --diff <BASE> <group head>          # each move, by its fixer
python3 tools/audit/seat/plan_audit.py end-to-end --fork <BASE> --head origin/main --target 22.7
```

Findings come first. There are 25 moves from finding groups plus 3 Stage A moves (revision 7, ADR-R12-032, -034, -035), each naming the scored metrics
its ADR should move:

| group | ADR | metrics it should move | predicted dS |
|---|---|---|---|
| R12-SEAM-kernel-time | ADR-R12-001 | dup_pairs | pending-baseline |
| R12-SEAM-dead-state | ADR-R12-009 | dead_by_reachability, public_unused | pending-baseline |
| R12-SEAM-inputs-freshness | ADR-R12-002 | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-inputs-guards | ADR-R12-002 | dup_pairs | pending-baseline |
| R12-SEAM-entry-config | ADR-R12-002 | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-plant-laws | design owed | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-plant-shape | ADR-R12-004 | dup_pairs | pending-baseline |
| R12-SEAM-learners-sysid | design owed | coord_footprint | pending-baseline |
| R12-SEAM-learners-admission | ADR-R12-005 | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-learners-dhw | ADR-R12-005 | coord_footprint | pending-baseline |
| R12-SEAM-money-tariff | design owed | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-money-settlement | ADR-R12-006 | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-money-scenario-hybrid | ADR-R12-006 | dup_pairs | pending-baseline |
| R12-SEAM-solver-objective | design owed | dup_pairs | pending-baseline |
| R12-SEAM-solver-publish | ADR-R12-007 | dup_pairs, coord_footprint, untyped_payload_keys | pending-baseline |
| R12-SEAM-solver-dhw-legs | ADR-R12-007 | dup_pairs | pending-baseline |
| R12-SEAM-modes | ADR-R12-007 | dup_pairs | pending-baseline |
| R12-SEAM-actuation-release | ADR-R12-008 | coord_footprint | pending-baseline |
| R12-SEAM-actuation-lifecycle | ADR-R12-008 | coord_footprint | pending-baseline |
| R12-SEAM-actuation-step | ADR-R12-008 | dup_pairs, coord_footprint | pending-baseline |
| R12-SEAM-cycle | ADR-R12-007 | shared_inplace_writes, hub_solve_writes | pending-baseline |
| R12-SEAM-config-flow-input | ADR-R12-010 | dup_pairs | pending-baseline |
| R12-SEAM-config-validation | ADR-R12-010 | dup_pairs | pending-baseline |
| R12-SEAM-entity-metadata | ADR-R12-011 | coord_footprint | pending-baseline |
| R12-SEAM-services-repairs | ADR-R12-011 | dup_pairs, coord_footprint | pending-baseline |
| R12-NZONE-SCHEMA | ADR-R12-032 | dup_pairs | pending-baseline |
| R12-NZONE-LEARNER | ADR-R12-034 | coord_footprint | pending-baseline |
| R12-NZONE-CYCLE-SURFACE | ADR-R12-035 | coord_footprint, untyped_payload_keys | pending-baseline |

**Spread and concentration** (counts from `PLAN.json` `moves` against `weights.json`
`classes`; `coord_footprint`, `dead_by_reachability` and `public_unused` are `floor_metrics`,
not a weighted class):

| weighted class (weights.json) | metric | moves naming it |
|---|---|---|
| P2+P3 | dup_pairs | 19 of 28 |
| N-shared-config | shared_inplace_writes, hub_solve_writes | 1 (R12-SEAM-cycle) |
| P6 | untyped_payload_keys | 2 (R12-SEAM-solver-publish, ADR-R12-007; R12-NZONE-CYCLE-SURFACE, ADR-R12-035) |
| N-name-sort | family_splits | 0 (a non-worsening fitness on R12-SEAM-entity-metadata only) |

By plan, the moves now reach three weighted classes. That is a plan, not a reading: the
size of each move is pending-baseline. A P6 move that types zero keys would leave two
classes. The 40% rule is a share of dS, so it cannot be read before the fork vector. Its
risk is plain: 18 of the 25 moves name only `dup_pairs` among weighted metrics, so P2+P3
is likely to supply most of the dS. Options, for the post-baseline revision once the fork vector is read:

- (a) Add a refactor group with no finding on the P6 contract: declare the remaining
  untyped `coordinator.data` keys. Evidence would be the fork's `untyped_payload_keys`
  count and its key list, and the scenario served is S-D7-a.
- (b) Widen R12-SEAM-cycle's single-snapshot move to the other solve-hub writers. The
  evidence would be the fork's `hub_solve_writes` site list (N-shared-config).
- (c) If neither moves enough, state the shortfall at the stamp. The target is then not
  met, and the round still closes its findings. Findings and the target are not traded
  (step 10).

The plan does not choose among these before the fork vector exists. Whether the findings
alone reach +22.7 is also unknown until then. If they fall short, the post-baseline revision adds refactor groups chosen for
architectural value. Each such group carries evidence: a harness, a prototype or a
prediction, and the scenario it serves. The likeliest such group is the coordinator's
remaining settlement and reader code, because coordinator.py is the file 18 groups list after narrowing.
The plan never deletes behaviour, renames to dodge a counter, splits or merges to move a
count, or edits the scorer, its weights or its calibration (ADR-R12-021).

## Step 7. Fitness functions

Beside `fixer.md`'s checks, every move is accepted against these:

1. `tests/structure.py` and the 21 budgets in `tests/structure_budgets.json`. No metric
   rises, except a sighted counter's re-record (ADR-R12-014).
2. The archscore gate-only tripwires: none worsens, read by `score.py --diff` at each
   head.
3. The behaviour inventory (entities, services, options, card pages) from
   `plan_audit.py snapshot`: nothing is removed without an ADR naming it.
4. The mutation kill rate (`tests/mutation_ledger`): no fall.
5. Change coupling over the last PR merges (`plan_audit.py snapshot`'s window): no rise
   on the coordinator.
6. Per class: the roll-up's sweep (bugclasses detector) reads 0 live members in the group's
   seam after its merge.
7. Counters known to be gameable: `dup_pairs` (folding two unrelated bodies), `dead_*`
   (deleting what only tests read, ADR-R12-009) and `coord_footprint` (moving code into a
   helper that the coordinator still drives). Each is reviewed as `metric-gamed` if it
   moves without its ADR's stated cause (`fix-review.md` step 14).

The fork's holdouts (pending-baseline):
`python3 tools/audit/seat/plan_audit.py snapshot --ref <BASE> --instrument <BASE> --out dev/audit/rounds/round12/plan/holdouts/fork.json`.

## Step 8. Roster

The draft is `wave-r12-groups.draft.json`, 130 groups (revision 7). Sizes: S 24, M 59, L 44, XL 3 (the
three XL are reserve groups, revision 5; revision 6 added `R12-LEDGERED-SURVIVORS` (L); revision 7 added the 7 Stage A `R12-NZONE-*` groups, 3 M and 4 L). Size is set
by issue count (3 or fewer S, 4 to 7 M, 8 to 12 L) and raised to L for a design group.
Light text and self-test groups are held at L by kind (owner ruling 2026-11-13 on carries by
kind).

**Edges and depth.** The longest `after` chain is 9 groups (revision 7):
`R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`.

**Projection** (replan.py at origin/main; durations blob `d6ece5958f`; start
2026-12-21T00:00:00Z, assumed until `<BASE>` is known; 20 slots):

| coordinator cap | groups | critical path | wall | closure | binding chain | file |
|---|---|---|---|---|---|---|
| 3 (owner ruling 2026-12-20) | 130 | 306.98 h | 308.97 h | 2027-01-02T20:58Z | R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV | `PROJECTION-draft.json` |
| 2 (comparison) | 130 | 306.98 h | 379.6 h | 2027-01-05T19:36Z | same critical chain | `PROJECTION-cap2.json` |

**The path to `<BASE>`.** `<BASE>` is outside replan.py's model, because the model has no
milestone. Since the owner's ruling of 2026-12-20 ~10:20Z, E12-COVERAGE, E12-D12 and E12-D16
are non-gating (transcribed at `handoff/r12-evaluation` 15632f0f71). Their three groups build
beside the finders: in this projection they run 2026-12-22T11:06Z to 2026-12-24T14:11Z.
Until D12.md and D16.md merge, `cut_prompts.py` carries the D12 and D16 ledger formats in the
finder prompts (`handoff/r12-finder-cut` 1ddb3cc11f). One plan group stays on the path:

- Without the D5 seat: no plan group. The path is the start evaluation's merge, the D5/D6
  re-split (finder-cut README step 0) and the green gate run `<BASE>` needs, none of which
  replan.py models.
- With the D5 seat: R12-INSTR-D5-SEAT-CONTINGENT, S, 20.32 h (1219 min, the model's S
  instrument basis), dispatched at round 12's start ahead of `<BASE>`. It runs only if a
  D5 seat reads over ledger.max_units 4500 at the `<BASE>` candidate.

Re-verification runs on 21 opus cloud seats (`REVERIFY.tsv` seats R12V-*). The trim encoding
is confirmed as written on `handoff/r12-finder-cut`. The re-verify seats start at `<BASE>`.

**Groups from the evaluation and the rulings** (`EVALUATION.json` on `handoff/r12-evaluation`
at 15632f0f71; owner rulings 2026-12-20 ~09:15Z and ~10:20Z):

| group | size | lane | gates finders | card / ruling | approval |
|---|---|---|---|---|---|
| R12-EVAL-COVERAGE | M | C | false (since ~10:20Z) | E12-COVERAGE | owner review (dimension briefs) |
| R12-EVAL-D12 | S | C | false (since ~10:20Z) | E12-D12 | owner review |
| R12-EVAL-D16 | S | C | false (since ~10:20Z) | E12-D16 | owner review |
| R12-INSTR-D5-SEAT-CONTINGENT | S | IN | true (contingent) | R12-PREP-C5 | none beyond review |
| R12-0018-TRIM-DEFINITIONS | M | C | false | E12-TRIM-INTAKE-ATTRIBUTION, E12-TRIM-COVERAGE (b) | mandate 7761231887, relayed (ADR-R12-024) |
| R12-EVAL-COVERAGE-READ | S | IN | false | E12-N-COVERAGE-READ | none beyond review |
| R12-EVAL-ROUND-METRICS | M | IN | false | E12-ROUND-METRICS | none beyond review |
| R12-EVAL-CONVERGENCE-FIELDS | M | C | false | E12-N-CONVERGENCE-FIELDS | owner review (orchestrator.md) |
| R12-EVAL-CLOUD-TRANSCRIPTS | M | IN | false | E12-N-CLOUD-TRANSCRIPTS | none beyond review |
| R12-EVAL-RULE-YIELD | M | IN | false | E12-N-RULE-YIELD | none beyond review |
| R12-EVAL-REGRET-INSTALLS | L | CORE | false | E12-N-REGRET-INSTALLS | owner review (D15.md); designer owed |
| R12-EVAL-R-WORKFLOWS | S | IN | false | E12-R-WORKFLOWS | none beyond review |
| R12-EVAL-DX0-READ | S | C | false | E12-N-DX0-READ | owner review (DX0.md) |
| R12-OBJECTIVE-THRESHOLDS | S | C | false | E12-T-* (four keys to 0.2; band_model_gap stays null) | owner review (objective.json) |
| R12-ARCHSCORE-COUNTERS | M | IN | false | card C1 | none beyond review |
| R12-GOV-identity-exemption | S | C | false | card C2 (a) | mandate 7761231887, relayed (ADR-R12-024) |

R12-0018-TRIM-DEFINITIONS does not gate the finders. Both of its cards carry `gates_finders:
false` in the evaluation, and `check_scopes.py --round 12` requires an accepted card to be
merged at `--ref` only when its `gates_finders` is true. It prints a false one as `PARALLEL
<card>` (the module docstring, lines 32 to 38 at b29766d502). The approval column has no
effect on the projection, because replan.py models no owner-review wait.

Notes on the projection:

- **Narrowing.** Revision 0 listed `coordinator.py` in 26 groups and projected a wall of
  485.78 h. Revision 1 narrows `coordinator.py`, `optimizer.py` and `config_flow.py`. A
  group keeps one of these files only if one of four things holds:
  - one of its issues has that file as its primary evidence path (the defect site), unless
    the group is in the tests lane;
  - a prework branch of its issues edits the file;
  - the group's seam owns the module (cycle, solver, config surface);
  - it is a comment group, whose evidence files are its edit sites.

  The 12 narrowed groups are listed in `PLAN.json` `hot_files_narrowed`. Seventeen groups
  still list `coordinator.py`. At cap 2 the wall fell 172.05 h, from 485.78 h to 313.73 h.
  Raising the cap to 3 (revision 2) takes it to 210.73 h.
- **Against round 11.** Round 11's projection A at its plan read a critical path of
  139.68 h and a wall of 190.78 h. At cap 3 this round's wall is 210.73 h, 1.1 times round 11's, for 70 groups. The
  slack on the binding chain is 103.44 h.
- **Coordinator cap options.** If re-verification still leaves it binding:
  - (a) keep the cap and accept the wall;
  - (b) raise the cap for this round, which is an owner ruling;
  - (c) cut the coordinator's settlement and reader code first (ADR-R12-002, -006).

  Option (c) is a planned move. The choice between (a) and (b) is the owner's.
- **Design time.** replan.py treats the `design` stage like any other stage, so design
  time is not in these hours.

**Lanes.** CORE (production, 30), IN (instruments, 12), DOCS (text, 6), D3 (tests, 3),
C (governance and records, 3). The six ACCEPT groups and the R12-GOV groups run in IN and C
from round 12's start, in parallel with the re-verification seats. They gate no finder
(ADR-R12-022), and ADR-R12-019 covers the R12-GOV groups.

**Critical path first.** R12-GOV-merge-integrity holds #4645 (critical). Its READY prework is
first in IN at the start. The 16 high issues sit in: inputs-freshness (#4491, #4492),
store (#4480, #4496), actuation-release (#4398, #4400), actuation-lifecycle (#4478),
learners-admission (#4457), learners-dhw (#4670), modes (#4430), money-tariff (#4653),
plant-shape (#4716), learners-sysid (#4717), merge-integrity (#4595, #4596) and
scan-coverage (#4598). Each is a candidate for the critical-path tier at dispatch.

**Hot-file order.** The order is the projection's start order, with two overrides. A TEXT
group goes after every behaviour group on a shared file (ADR-R12-018). A READY prework
branch is taken in the order ADR-R12-008 names. The 30 most-shared files follow; the full
list is regenerated by the post-baseline revision:

- coordinator.py (18): R12-SEAM-entry-config -> R12-SEAM-money-tariff -> R12-SEAM-actuation-release -> R12-SEAM-entity-metadata -> R12-SEAM-plant-laws -> R12-SEAM-money-settlement -> R12-SEAM-services-repairs -> R12-SEAM-inputs-freshness -> R12-SEAM-learners-sysid -> R12-SEAM-actuation-lifecycle -> R12-SEAM-actuation-step -> R12-SEAM-cycle -> R12-SEAM-learners-admission -> R12-SEAM-learners-dhw -> R12-SEAM-modes -> R12-SEAM-solver-publish -> R12-TEXT-comments-production -> R12-TEXT-comments-tooling
- tests/features.py (16): R12-SEAM-inputs-guards -> R12-SEAM-plant-shape -> R12-SEAM-money-tariff -> R12-SEAM-actuation-release -> R12-SEAM-test-barriers -> R12-TEXT-dev-docs -> R12-SEAM-money-settlement -> R12-SEAM-inputs-freshness -> R12-SEAM-learners-sysid -> R12-SEAM-solver-dhw-legs -> R12-SEAM-actuation-feedback -> R12-SEAM-actuation-lifecycle -> R12-SEAM-actuation-step -> R12-SEAM-learners-admission -> R12-SEAM-learners-dhw -> R12-SEAM-modes
- docs/configuration.md (15): R12-SEAM-entry-config -> R12-SEAM-plant-shape -> R12-SEAM-money-tariff -> R12-SEAM-solver-objective -> R12-SEAM-config-flow-input -> R12-SEAM-config-validation -> R12-SEAM-entity-metadata -> R12-TEXT-docs-mechanics -> R12-SEAM-inputs-freshness -> R12-TEXT-docs-setup -> R12-TEXT-product-strings -> R12-SEAM-actuation-step -> R12-SEAM-cycle -> R12-SEAM-learners-dhw -> R12-SEAM-solver-publish
- tests/entities.py (9): R12-SEAM-test-barriers -> R12-SEAM-test-gates -> R12-SEAM-config-flow-input -> R12-SEAM-entity-metadata -> R12-ARCHSCORE-COUNTERS -> R12-SEAM-learners-admission -> R12-SEAM-learners-dhw -> R12-SEAM-modes -> R12-TEXT-comments-tooling
- thermal_model.py (7): R12-SEAM-plant-shape -> R12-SEAM-solver-objective -> R12-SEAM-plant-laws -> R12-TEXT-docs-mechanics -> R12-TEXT-product-strings -> R12-SEAM-cycle -> R12-TEXT-comments-production
- README.md (7): R12-GOV-policy-dedup -> R12-SEAM-entity-metadata -> R12-TEXT-dev-docs -> R12-TEXT-docs-mechanics -> R12-TEXT-docs-setup -> R12-SEAM-actuation-step -> R12-SEAM-modes
- pump_arbiter.py (6): R12-SEAM-plant-shape -> R12-SEAM-actuation-release -> R12-SEAM-solver-dhw-legs -> R12-SEAM-actuation-feedback -> R12-SEAM-actuation-lifecycle -> R12-SEAM-actuation-step
- www/heatpump-optimizer-card.js (6): R12-SEAM-plant-shape -> R12-SEAM-card-data -> R12-SEAM-card-visual -> R12-TEXT-docs-mechanics -> R12-TEXT-product-strings -> R12-TEXT-comments-production
- sensor.py (6): R12-SEAM-card-data -> R12-SEAM-test-gates -> R12-SEAM-entity-metadata -> R12-SEAM-learners-sysid -> R12-TEXT-docs-setup -> R12-TEXT-product-strings
- tools/policy/policy_lint.mjs (6): R12-GOV-record-contracts -> R12-GOV-selftest-policy -> R12-GOV-metrics -> R12-TEXT-dev-docs -> R12-TEXT-docs-setup -> R12-TEXT-comments-tooling
- config_flow.py (5): R12-SEAM-dead-state -> R12-SEAM-config-flow-input -> R12-SEAM-config-validation -> R12-TEXT-docs-setup -> R12-TEXT-comments-production
- const.py (5): R12-SEAM-dead-state -> R12-SEAM-structure-counters -> R12-SEAM-inputs-freshness -> R12-SEAM-modes -> R12-TEXT-comments-production
- tests/features_inputs.py (5): R12-SEAM-inputs-guards -> R12-SEAM-store -> R12-SEAM-inputs-freshness -> R12-SEAM-learners-dhw -> R12-SEAM-modes
- strings.js (5): R12-SEAM-solver-objective -> R12-SEAM-entity-metadata -> R12-TEXT-docs-mechanics -> R12-SEAM-inputs-freshness -> R12-TEXT-product-strings
- tests/mutation_table.py (5): R12-SEAM-test-gates -> R12-SEAM-plant-laws -> R12-SEAM-actuation-feedback -> R12-SEAM-learners-dhw -> R12-SEAM-modes
- services.py (5): R12-SEAM-card-data -> R12-TEXT-docs-mechanics -> R12-SEAM-services-repairs -> R12-SEAM-learners-sysid -> R12-TEXT-product-strings
- tests/guard_pins.py (5): R12-SEAM-money-tariff -> R12-SEAM-money-settlement -> R12-SEAM-learners-sysid -> R12-SEAM-solver-dhw-legs -> R12-SEAM-modes
- optimizer.py (5): R12-SEAM-solver-objective -> R12-SEAM-money-settlement -> R12-SEAM-modes -> R12-SEAM-solver-publish -> R12-TEXT-comments-production
- tools/audit/seat/bus.sh (5): R12-DESIGN-REVIEW-READINESS -> R12-GOV-selftest-seat -> R12-GOV-metrics -> R12-GOV-ci-hazards -> R12-INSTR-OWED-LINES
- __init__.py (4): R12-SEAM-dead-state -> R12-SEAM-test-gates -> R12-SEAM-structure-counters -> R12-TEXT-comments-production
- sysid.py (4): R12-SEAM-plant-laws -> R12-TEXT-docs-mechanics -> R12-SEAM-learners-sysid -> R12-TEXT-docs-setup
- tests/features_model.py (4): R12-SEAM-money-tariff -> R12-SEAM-actuation-release -> R12-SEAM-plant-laws -> R12-SEAM-learners-admission
- tests/features_actuation.py (4): R12-SEAM-actuation-release -> R12-SEAM-actuation-lifecycle -> R12-SEAM-actuation-step -> R12-SEAM-learners-admission
- tests/features_plan.py (4): R12-SEAM-money-tariff -> R12-SEAM-actuation-release -> R12-SEAM-solver-dhw-legs -> R12-SEAM-actuation-feedback
- comfort_band.py (4): R12-SEAM-config-flow-input -> R12-TEXT-docs-setup -> R12-TEXT-product-strings -> R12-SEAM-modes
- tests/doc_claims.py (4): R12-SEAM-test-gates -> R12-SEAM-config-validation -> R12-SEAM-services-repairs -> R12-TEXT-docs-setup
- dev/governance/roles/orchestrator.md (4): R12-GOV-policy-dedup -> R12-TEXT-dev-docs -> R12-EVAL-CONVERGENCE-FIELDS -> R12-GOV-merge-integrity
- tools/audit/seat/merge_train.py (4): R12-DESIGN-REVIEW-READINESS -> R12-GOV-merge-integrity -> R12-GOV-ci-hazards -> R12-TEXT-comments-tooling
- .github/workflows/governance.yml (4): R12-GOV-scan-coverage -> R12-GOV-selftest-policy -> R12-GOV-metrics -> R12-TEXT-dev-docs
- tools/audit/fold_ledger.py (4): R12-GOV-record-contracts -> R12-GOV-scan-coverage -> R12-GOV-selftest-seat -> R12-EVAL-RULE-YIELD

**Designs owed:** the nine groups in step 5. The three BLOCKED prework branches feed
R12-SEAM-actuation-feedback's design note at `design/R12-SEAM-actuation-feedback`.

## Step 9. Risks

1. **The coordinator cap and the Stage A critical chain** (step 8): 20 groups list `coordinator.py`
   after narrowing (18 prior + **only 2** Stage A groups, `R12-NZONE-LEARNER` and
   `R12-NZONE-CYCLE-SURFACE`, which are sequenced by `after:` so they never contend under
   `--coordinator-cap 3`). At cap 3 the wall is 308.97 h against a 306.98 h critical path
   (379.6 h at cap 2; revision 7). Check: at the re-cut, count the groups whose designs name `coordinator.py`
   as an edited file, and re-project.
2. **The register is stale by one round's tail.** The intake was judged at `20d2f3a9e5`.
   Round 11 is still merging (#4333 and the process-view and two-tank stack). Check: the
   REVERIFY seats at `<BASE>`. Expect closures in plant-laws, plant-shape and card.
3. **Prework is based on `346ae68de9`.** READY means READY at that base only. Check: the
   fixer re-runs the harness at both ends after the rebase (`fixer.md` steps 2-8). A
   no-status branch may be a seat's unfinished checkpoint. Read its tip again at `<BASE>`.
4. **The score could read better than the code.**
   - `dup_pairs` falls if two unrelated bodies are folded.
   - `dead_by_reachability` and `public_unused` fall by deleting test views (ADR-R12-009).
   - `coord_footprint` falls if coordinator code moves into a helper the coordinator still
     drives.
   Check: fitness 7 and the per-move attribution (`plan_audit.py ledger`).
5. **Sighted counters raise budgets** (ADR-R12-014). Each raise needs the owner's
   confirmation before the push. Check: `tests/structure.py` before and after, per counter.
6. **Seams likely to need redesign:** the actuation feedback loop (three BLOCKED), the
   capacity cap's pricing (#4653), and the sysid adoption gate (P5). Check: design review
   verdicts. A third revise sends the designer to re-cut (`design-review.md`).
7. **Instrument work at round 12's start** (ADR-R12-019, decided by the owner). Eleven
   groups (93 issues) and 14 evaluation and ruling groups share the IN and C lanes with the
   six ACCEPT groups from the start. Check: the IN lane's projected finish in
   `PROJECTION-draft.json`.
8. **D11's coverage reads low again.** E12-COVERAGE (scopes.json and 14 dimension briefs,
   D11.md among them) now lands during the round, not before the finders. D11 runs whole
   scope (finder-cut rule (d)) on round 11's briefs and scopes, so its coverage term is
   likely to read low again, as at round 11. Check: `round_metrics.py` coverage per dimension
   (card E12-N-COVERAGE-READ) at the round's close, D11's row.
9. **The text tail.** Six DOCS groups end the chain behind behaviour groups.
   R12-TEXT-comments-tooling is the binding chain in the build-at-start projection. Check: the post-baseline projection.
10. **The finder delta** adds findings in the seams round 11's tail changed (146 changed
   files, 177 in W, at the dry run). Check: the post-baseline revision groups them into these seams before
   adding a group.
11. **The objective check cannot run yet** (step 10). Check: run it at the post-baseline revision.
12. **The reserve is sized on a whole-scope round.** Round 11's 215 accepted findings came
   from finders over the whole scope; round 12's finders read the delta (`handoff/r12-finder-cut`)
   plus the catch-up passes. Check: R12-P3-REPLAN removes every unused reserve group with the
   count in its body, and re-projects; a judge count above 215 adds groups there, never a deferral.
13. **The class closures rest on round 11's #4518** (`tools/audit/classes/ratchet.py`), which is
   open. Check: at R12-CLASS-R11-RESIDUE's dispatch, `git ls-tree origin/main tools/audit/classes/`;
   if absent, ADR-R12-029's fallback (member fixes and a cited sweep) applies.
14. **The projection starts the re-plan too early.** replan.py has no verify/judge milestone, so
   R12-P3-REPLAN starts when the catch-ups and the D5 seat finish (2026-12-23T16:56Z) and the reserve
   runs 2026-12-24T14:37Z to 2026-12-28T17:09Z. Check: the re-plan re-projects from the judge's
   real fold time.

## Step 10. Handoff at `plan/r12`

Everything steps 1 to 9 produced is in this directory, on branch `plan/r12`. What this draft
cannot do yet:

- **The objective check.** `plan_audit.py objective-check` cannot pass at this SHA, for two
  reasons. The baseline record `dev/audit/yardstick/round11/OBJECTIVE.json` does not exist at
  origin/main `b29766d502` (only `EVALUATION.json` does), because round 11's closeout writes it
  at the stamp. And `roster_lib.roster_round` refuses any roster basename that is not
  `wave-r<N>-groups.json`, which this draft's name is not, by decision 0016's placement. The
  block was checked in-process instead: `plan_audit.check_block` over this PLAN.json,
  `REGISTER-r12pre.json`, objective.json's terms and the draft projection returned 0 refusals.
  The baseline refusals are the two expected ones (no record). The exact command for the post-baseline revision,
  after the round-12 roster lands at `dev/programme/rosters/wave-r12-groups.json`:
  `python3 -I tools/audit/seat/plan_audit.py objective-check --ref <plan sha> --plan dev/audit/rounds/round12/plan/PLAN.json --register <the R12 judge register> --write`
  (marked `pending-baseline`).
- **Every dS and the holdouts**: `pending-baseline` (step 6).
- **The objective terms**: all 13 are `undecided`. Their builder is round 11's OBJECTIVE.json,
  because the baseline reads none of them yet.

Findings and target are not traded. If the post-baseline revision shows that the findings and the +22.7
target cannot both fit the round's hours, it states the options. It does not shrink either.

## Revision 1 (plan review `revise` at 35048615)

| # | review point | answer |
|---|---|---|
| 1 | comments-tooling's edges rest on shared files only | The three `after` edges are removed and become hot-file order (step 4). The plan is re-projected (step 8). |
| 2 | #4380 is a code defect | #4380 moves to R12-GOV-selftest-seat. `orchestrator_tick.py` line 6094 at b29766d502 parses `--grace-hours`, and no caller passes `args.grace_hours` to `Tick` (`grep -n grace_hours tools/audit/seat/orchestrator_tick.py`: the constructor default at 291, and reads at 308 and 1585). The fix wires or removes the flag, with a self-test row. |
| 3 | narrow evidence-only hot files | The narrowing rule is in step 8, and 12 groups are narrowed (`PLAN.json` `hot_files_narrowed`). Groups listing `coordinator.py` fall from 26 to 17. The wall falls from 485.78 h to 313.73 h. |
| 4 | spread and 40% | A planned P6 move in R12-SEAM-solver-publish (ADR-R12-007) makes three weighted classes by plan. The 40% concentration risk and the options are stated in step 6. Neither can be read before the fork vector. |
| 5 | ADR fields | All 22 ADRs now have context, decision, alternatives, consequences and scenarios (`ADRS.md`). |
| 6 | ADR-R12-019 | The 11 groups (93 issues) carry `owner_gate` in the draft. Both options are projected: 313.73 h against 311.0 h of wall. |
| 7 | deferrals | `DECISION-CARDS.md` cards C1 to C3 give options, what each moves, cost and a null control. Revision 1 named a later-round destination for #4609 and #4611. Revision 2 replaces it with the owner's rulings, resolved in round 12. |

Round-11 groups stay "pending round-11 closeout disposition". The closeout's disposition
report did not exist when this revision was written (coordinator's message, 2026-12-20).

## Revision 2 (owner rulings, 2026-12-20 ~09:15Z, relayed by the round-12 coordinator)

| ruling | applied |
|---|---|
| 0: no deferral to a later round | No item names a later round. Defer is 0, and every card resolves in round 12. |
| C1 | R12-ARCHSCORE-COUNTERS (M, IN, `gates_finders: false`). dS is read with the `<BASE>` scorer, and the corrected reading is recorded beside it (ADR-R12-021). |
| C2 (a) | R12-GOV-identity-exemption (S, C, `gates_finders: false`), a policy PR (ADR-R12-023). |
| C3 (a) | #4611 is `decided` and closes with its reason. No build. |
| ADR-R12-019 / P1 | The 11 groups (93 issues) are built at the start. Their `owner_gate` is removed. R12-GOV-merge-integrity, -policy-dedup, -record-contracts, -supply-chain and R12-TEXT-dev-docs keep the owner-review gate. |
| coordinator cap 3 | Re-projected: critical path 105.29 h, wall 210.73 h, closure 2026-12-29T18:44Z (ADR-R12-026). |
| R12-PREP-C5 | R12-INSTR-D5-SEAT-CONTINGENT, built before `<BASE>` only if a D5 seat reads over 4500 units (ADR-R12-027). |
| trim encoding, re-verify seats | Both are recorded in step 8: the encoding as written on `handoff/r12-finder-cut`, re-verification on 21 opus cloud seats. |
| E12 rulings | Fourteen groups are added (step 8). Revision 2 had three plus the contingent seat gating the finders. Since revision 3, only the contingent seat does. R12-0018-TRIM-DEFINITIONS does not gate them, by check_scopes.py. The thresholds are set to 0.2, and band_model_gap stays null. |
| addendum: mandate approval | R12-0018-TRIM-DEFINITIONS and R12-GOV-identity-exemption are approved by the orchestrator under mandate 7761231887 once their reviewer returns merge, with no owner-review wait. This is recorded as relayed in ADR-R12-024, with its source. |

Line 590's "revision 1" named the revision that reads the fork vector. Revision 2 does not
read it, so that line and every other forward reference now say "the post-baseline
revision".

## Revision 3 (owner ruling, 2026-12-20 ~10:20Z, relayed by the round-12 coordinator)

| ruling | applied |
|---|---|
| E12-COVERAGE, E12-D12, E12-D16 non-gating | The three groups now carry `gates_finders: false` and build beside the finders. Each keys its card in the objective, so its rank is 1. |
| D12 and D16 ledger formats in the prompts | Recorded in step 8 (`handoff/r12-finder-cut` 1ddb3cc11f). |
| D5 seat stays on the path | R12-INSTR-D5-SEAT-CONTINGENT is the only finder-gating group. Its `after` edge to R12-EVAL-COVERAGE is removed, because COVERAGE no longer lands before `<BASE>`. |
| re-projection at cap 3 | Critical path 105.29 h, wall 210.73 h, closure 2026-12-29T18:44Z. These match revision 2: the three groups were not on the binding chain. |
| path to `<BASE>` | No plan group without the D5 seat; 20.32 h with it (step 8). |
| D11 coverage | Risk 8. |

## Revision 4 (owner ruling, 2026-12-20, round 11's coverage gaps; relayed by the round-12 coordinator)

Each of the five groups below is a round-12 group with `gates_finders: false`, and the
round-12 finders use it within the round once it lands. Each harness group has a catch-up
finder pass, modelled as a roster group with an `after` edge from its group and included in
the projection (ADR-R12-028).

| group | size | lane | what it adds | catch-up pass (after) | catch-up minutes |
|---|---|---|---|---|---|
| R12-HARN-D15-INPUTS | M | D3 | a cold-restart arm in `run_fixture` for D15.M8's unsolved_publish; a second diagnostics bundle for D15.M1, kept on the owner's host | R12-CATCHUP-D15-M1, R12-CATCHUP-D15-M8 | 240, 240 |
| R12-EVAL-REGRET-INSTALLS (revision 2) | L | CORE | the bundle's issued forecasts, for D15.M9 | R12-CATCHUP-D15-M9 | 240 |
| R12-HARN-D2-M5 | M | D3 | a live coordinator per layout plus an emitter config mapping (10 booked-against-metered cells; D2-s3 reached 19 of 29) | R12-CATCHUP-D2-M5 | 204 |
| R12-HARN-D6-M2 | L | D3 | flow, coordinator and golden-scenario harnesses for claim checks (9,742 of 20,782 examined); GitHub-only history stays outside D6 | R12-CATCHUP-D6-M2 (also after R12-D6-UNIT-ROWS) | 234 |
| R12-HARN-D14-GH | M | IN | a GitHub and Actions reading arm for the 7 input rows of D14.M3 and D14.M4, written to a file the seat reads | R12-CATCHUP-D14-M3M4 | 210 |
| R12-D6-UNIT-ROWS | S | C | the D6.md carry (finding-propagation.md): every claim unit gets a row | none (not a harness) | - |

**How the catch-up minutes are set.** Each figure is round 11's seat estimate, `r11_est_h` in
`SEATS-dryrun-b29766d5.tsv` on `handoff/r12-finder-cut`, for the seat that owns the step. It
goes on the roster as `owner_price_minutes`, with the ruling as the citation, so replan.py
plans those minutes and not a pull request's size:

- D15-s1 4.0 h (M1).
- D15-s3 4.0 h (M8, M9).
- D2-s3 3.4 h (M5).
- D6.M2 runs on every fired D6 seat in parallel, so the group takes the longest of D6-s1
  2.6, s2 3.5, s3 3.5, s5 3.9 and s7 2.5 h, which is 3.9 h.
- D14.M3/M4 runs on D14-s1 2.5, s2 3.5 and s3 3.5 h in parallel, so 3.5 h.

A seat's estimate covers all of that seat's steps, so it bounds one step from above.

**The rule.** When a harness group merges, the orchestrator dispatches a catch-up seat for
exactly the affected step's cells, at the merge SHA, restricted to the round-12 cut. Its
findings enter the register through `audit-find.js`'s catch-up batch (`args.defer`). It holds
neither `<BASE>` nor the other finders, and it must finish before the round's register
closes.

In the projection the six catch-ups run between 2026-12-22T11:06Z and 2026-12-24T20:56Z. The
register-close milestone is outside replan.py's model, as `<BASE>` is.

**Projection at cap 3 (81 groups):**

- Critical path: 105.29 h.
- Wall: 228.75 h, up 18.02 h from revision 3's 210.73 h.
- Closure: 2026-12-30T12:45Z.
- CI: 6975.0 min over 47 batches.

Two limits of replan.py apply. It prices each catch-up as a merge and gates it like one, so the
CI minutes and batch count over-count by up to six gate runs. It also places lane `F`
(finders) in its "Core model" lane. The path to `<BASE>` is unchanged: no plan group without
the D5 seat, 20.32 h with it.

**Cuts the trim shrinks, so no re-cut.** Two kinds of round-11 row are cuts that the round-12
trim shrinks: D3.M2's mutant drive, and D14's "not built for time" rows. Examples of the
latter, from D14-s1's REPORT.json `unfinished`, are N-period-rollover, N-confounded-learner
and N-order-coupling. They get no group and no re-cut.

**Re-check at `<BASE>`.** Count D3.M2's mutants on the changed files in W. If the count exceeds
what one seat drives in its window, split M2 across the D3 seats. Round 11's rate was about 6
mutants an hour. Each D3 seat's window is in `SEATS-<BASE>.tsv` (`window_min`).

## Revision 5 (owner ruling, 2026-12-20: close every issue not round 11's, and the finder phase's)

The ruling, relayed by the round-12 coordinator: "Make sure the plan will close all issues not
belonging to round 11 plus the new ones that will be found in the finder phase." Every count
below is in `COMPLETENESS.txt` with the command that printed it.

**Completeness against the live tracker (ADR-R12-029).**

- 449 open issues.
- Less 3 that are round 11's own: #3768, #3789 and #3790. R11-CLOSEOUT-CLEANUP holds them,
  the hand-off group does not, and #4518 reports each at 0.
- Less 1 standing record issue, #3394, which neither round closes.
- That leaves 445 that are round 12's: the 409 intake issues (365 + 44) and 36 issues that
  R11-POSTCLOSE-HANDOFF hands over. The 36 are 28 round-11 class issues and 8 friction
  issues.
- None of the four round-11 PRs carries a closing reference.
- At revision 4, `recount.py` found 80 of the 445 in no group: the 44 roll-ups and the 36
  handed issues.
- Now 444 sit in exactly one group each, and #4611 is decided with its reason.
  `recount.py` exits 0.

| new or extended | issues | runs after |
|---|---|---|
| 23 member groups | the roll-up whose members are all in that group, plus 6 round-11 counterparts | - |
| R12-CLASS-CLOSE-PRODUCT (M, CORE) | 13 roll-ups spanning groups, plus 6 round-11 counterparts | every member group |
| R12-CLASS-CLOSE-GOV (M, IN) | 8 roll-ups spanning groups, plus 6 round-11 counterparts | every member group |
| R12-CLASS-R11-RESIDUE (M, IN) | 10 round-11 classes with no round-12 roll-up | - (needs #4518 on main) |
| R12-TRIAGE-FRICTION (S, IN) | 8 governance-cron friction issues (round-end triage entry P827) | - (dispatch rule: at the round-end triage) |

A class issue closes at its group's merge on the class enumerator's 0, or on a count held in
`class_ratchet.json` with its reason. With no enumerator, it closes on the member fixes and a
cited sweep. Ambiguous ownership is named in `COMPLETENESS.txt` section 5: the 36 issues
listed both by R11-CLOSEOUT-CLEANUP and by the hand-off, and #3768, #3789 and #3790 if round
11 leaves them open.

**Finder-phase findings (ADR-R12-030).** R12-P3-REPLAN is the planned P3 step after round
12's verify and judge.

- It places every accepted new finding, catch-up findings included, in a round-12 group:
  on its owning seam, in a reserve group, or in R12-CLASS-CLOSE-*.
- It re-runs replan.py at cap 3 and the objective check, and goes to plan review before the
  fix phase.

The reserve is measured from round 11, not guessed:

- Round 11 had 215 accepted findings (170 verified + 45 weakened).
- 152 of them sat in 25 fix groups, sized S 2, M 11, L 10, XL 2.
- Those 25 PRs took 111970 open-to-merge minutes, 736.6 per finding.
- The reserve is 36 groups, R12-RESERVE-01..36: XL 3, L 14, M 16, S 3, each after
  R12-P3-REPLAN.
- At round 11's rate this is 158378 open-to-merge group-minutes.

**Register closure (ADR-R12-031).** Round 12's register closes only when two things hold:

- every accepted round-12 finding (intake, finder phase and catch-up passes) sits in a
  merged round-12 group;
- every issue `recount.py` counts as round 12's is closed.

Nothing goes to round 13. Both rules are in `PLAN.json` `finder_phase`.

**Projection at cap 3 (122 groups).**

- Critical path: 136.06 h, up from 105.29 h.
- Wall: 241.6 h, up 12.85 h from revision 4's 228.75 h.
- Closure: 2026-12-31T01:36Z.
- CI: 12150.0 min over 80 batches.
- Binding chain: R12-TEXT-comments-tooling -> R12-CLASS-CLOSE-GOV.

At cap 2: 356.45 h, closure 2027-01-04T20:27Z.

The in-process `check_block` returns 0 refusals. Two notes on it:

- It takes as known cards the 17 accepted cards, all of which it finds in `EVALUATION.json`
  at 15632f0f71.
- Following the existing groups, the objective entries of the new groups name only classes
  that are in `bugclasses.json`. The `N12-*` classes stay in the roster's `classes`.

The path to `<BASE>` is unchanged.

## Limits of this draft

- **Objective check, revision 2.** The in-process `check_block` passes with 0 refusals. As
  its known cards it takes the 17 accepted cards, none of which gates the finders since
  15632f0f71, from `EVALUATION.json` on `handoff/r12-evaluation`, because that file is not on main and
  `check_scopes.py --open-cards` cannot read it yet.

- **Owning seam.** Each finding's file was read from the first package path its evidence
  section names, then corrected by reading each title. A finding whose evidence names the
  coordinator but whose concern is elsewhere sits with the concern's owner. Re-verification
  may move a finding between groups.
- **Malformed finding ids.** In `INTAKE.json`, `finding_ids` carries free text on 19 issues
  (D4's "(verifier votes ... see Harness)", D6 #4531's "(duplicates folded in)", D5 #4367,
  D17 #4430). `REGISTER-r12pre.json` keeps each id's leading `D<k>-k<n>-<x>` token. The
  intake's own `intake_list.py` produced the free text. This is recorded here and not filed,
  because the re-verify seats read the issue, not this field.
- **Register.** The rank derivation in the objective uses the r12pre judges'
  `stop_rule_class` where they recorded one, which is 322 of 702 ids. The post-baseline revision uses the R12
  judge register.

---

## Appendix A. Triage, one row per intake issue

| issue | dim | sev | finding ids | class | verdict | into / round | condition and reason |
|---|---|---|---|---|---|---|---|
| #4360 | D8 | medium | D8-k1-1 | N12-empty-collection-raise | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4361 | D8 | low | D8-k1-2 | N12-partial-component-publish | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4362 | D8 | medium | D8-k1-3 | N12-reason-misattribution | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4363 | D8 | low | D8-k1-4 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4364 | D8 | low | D8-k2-1 | N12-duplicate-display-name | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4365 | D8 | low | D8-k2-2 | N12-duplicate-display-name | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4366 | D8 | low | D8-k3-2 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4367 | D5 | low | D5-k1-1, D5-k2-36 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4368 | D5 | low | D5-k1-2, D5-k2-37 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4369 | D5 | low | D5-k1-3, D5-k2-41 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4370 | D5 | low | D5-k1-4 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4371 | D5 | low | D5-k2-39, D5-k2-40 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4372 | D5 | low | D5-k2-43 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4373 | D5 | low | D5-k1-5 | NONE | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4375 | D5 | low | D5-k1-6 | NONE | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4376 | D5 | medium | D5-k2-35 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4377 | D5 | low | D5-k2-38 | N-orphan-doc | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4378 | D5 | low | D5-k2-42 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4379 | D5 | low | D5-k2-44 | N-comment-style | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4380 | D5 | low | D5-k2-28 | I5 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4381 | D5 | low | D5-k3-16 | I5 | keep | R12-TEXT-comments-production | outside the package seam; conditional on re-verification at <BASE> |
| #4382 | D5 | low | D5-k2-1, D5-k2-2, D5-k2-21, D5-k2-22, D5-k2-24, D5-k2-25, D5-k3-45, D5-k3-48, D5-k3-97 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4383 | D5 | low | D5-k3-89, D5-k3-90, D5-k3-91, D5-k3-92, D5-k3-93, D5-k3-98, D5-k3-99, D5-k3-100, D5-k3-101 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4384 | D5 | low | D5-k3-137, D5-k3-138, D5-k3-139, D5-k3-140, D5-k3-141, D5-k3-142, D5-k3-143, D5-k3-144, D5-k3-145, D5-k3-146 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4385 | D5 | low | D5-k1-38, D5-k1-39, D5-k1-40, D5-k1-41, D5-k1-42, D5-k1-43, D5-k1-44, D5-k1-45, D5-k1-46, D5-k1-47 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4386 | D5 | low | D5-k2-31, D5-k2-32, D5-k2-33, D5-k2-34, D5-k3-126 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4387 | D5 | low | D5-k1-7, D5-k1-8, D5-k1-9, D5-k1-10, D5-k1-11, D5-k1-12, D5-k1-13, D5-k1-15, D5-k1-16, D5-k1-17, D5-k1-18, D5-k1-19, D5-k1-20, D5-k1-21, D5-k1-22, D5-k1-23, D5-k1-24, D5-k1-25, D5-k1-26, D5-k1-27, D5-k1-28 | I5 | keep | R12-TEXT-comments-production | outside the package seam; conditional on re-verification at <BASE> |
| #4388 | D5 | low | D5-k1-29, D5-k1-30, D5-k3-1, D5-k3-2, D5-k3-3, D5-k3-4, D5-k3-5, D5-k3-6, D5-k3-7, D5-k3-8, D5-k3-9, D5-k3-14, D5-k3-19, D5-k3-20, D5-k3-23, D5-k3-28, D5-k3-29, D5-k3-33, D5-k3-37, D5-k3-38, D5-k3-177 | I5 | merge -> #4387 | R12-TEXT-comments-production | same root at one seam as #4387; conditional on re-verification at <BASE> |
| #4389 | D5 | low | D5-k1-14, D5-k1-31, D5-k1-32, D5-k1-33, D5-k3-10, D5-k3-11, D5-k3-12, D5-k3-13, D5-k3-15, D5-k3-17, D5-k3-18, D5-k3-21, D5-k3-22, D5-k3-24, D5-k3-25, D5-k3-26, D5-k3-27, D5-k3-30, D5-k3-31, D5-k3-32, D5-k3-35, D5-k3-36 | N-comment-style | keep | R12-TEXT-comments-production | outside the package seam; conditional on re-verification at <BASE> |
| #4390 | D5 | low | D5-k2-23, D5-k2-26, D5-k2-27, D5-k2-29, D5-k2-30, D5-k3-55, D5-k3-60, D5-k3-61, D5-k3-63, D5-k3-66, D5-k3-69, D5-k3-73, D5-k3-77, D5-k3-83, D5-k3-85, D5-k3-86, D5-k3-87, D5-k3-88, D5-k3-94, D5-k3-95, D5-k3-96 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4391 | D5 | low | D5-k3-51, D5-k3-52, D5-k3-53, D5-k3-54, D5-k3-56, D5-k3-57, D5-k3-58, D5-k3-59, D5-k3-62, D5-k3-64, D5-k3-65, D5-k3-67, D5-k3-68, D5-k3-70, D5-k3-71, D5-k3-72, D5-k3-74, D5-k3-75, D5-k3-76, D5-k3-78 | N-comment-style | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4392 | D5 | low | D5-k3-79, D5-k3-80, D5-k3-81, D5-k3-82, D5-k3-84, D5-k3-102, D5-k3-103, D5-k3-104, D5-k3-105, D5-k3-106, D5-k3-107, D5-k3-108, D5-k3-109, D5-k3-110, D5-k3-111, D5-k3-113, D5-k3-114, D5-k3-115, D5-k3-116, D5-k3-117 | N-comment-style | merge -> #4391 | R12-TEXT-comments-tooling | same root at one seam as #4391; conditional on re-verification at <BASE> |
| #4393 | D5 | low | D5-k1-34, D5-k1-35, D5-k1-36, D5-k1-37, D5-k2-3, D5-k2-4, D5-k2-5, D5-k2-6, D5-k2-7, D5-k2-8, D5-k2-9, D5-k2-10, D5-k2-11, D5-k2-12, D5-k2-13, D5-k2-14, D5-k2-15, D5-k2-16, D5-k2-17, D5-k2-18, D5-k2-19, D5-k2-20 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4394 | D5 | low | D5-k3-123, D5-k3-147, D5-k3-148, D5-k3-149, D5-k3-150, D5-k3-151, D5-k3-152, D5-k3-153, D5-k3-154, D5-k3-155, D5-k3-156, D5-k3-157, D5-k3-161, D5-k3-162, D5-k3-163, D5-k3-164, D5-k3-165, D5-k3-166, D5-k3-167, D5-k3-168, D5-k3-169, D5-k3-178 | I5 | merge -> #4393 | R12-TEXT-comments-tooling | same root at one seam as #4393; conditional on re-verification at <BASE> |
| #4395 | D5 | low | D5-k3-128, D5-k3-158, D5-k3-159, D5-k3-160, D5-k3-170, D5-k3-171, D5-k3-172, D5-k3-173, D5-k3-174, D5-k3-175, D5-k3-176 | N-comment-style | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4396 | D5 | low | D5-k1-48, D5-k1-49, D5-k1-50, D5-k3-124, D5-k3-125, D5-k3-127 | I5 | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4397 | D5 | low | D5-k1-51, D5-k2-45, D5-k3-39, D5-k3-40, D5-k3-41, D5-k3-42, D5-k3-43, D5-k3-44, D5-k3-46, D5-k3-47, D5-k3-49, D5-k3-50, D5-k3-119, D5-k3-120, D5-k3-121, D5-k3-122, D5-k3-129, D5-k3-131, D5-k3-132, D5-k3-133, D5-k3-134, D5-k3-135, D5-k3-136 | N-comment-style | keep | R12-TEXT-comments-tooling | outside the package seam; conditional on re-verification at <BASE> |
| #4398 | D16 | high | D16-k1-1, D16-k3-1 | N-unreleased-hold | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4399 | D16 | medium | D16-k1-3, D16-k3-4 | N-unreleased-hold | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4400 | D16 | high | D16-k3-2 | N12-unverified-write | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4401 | D16 | medium | D16-k1-2, D16-k2-9 | NONE | keep | R12-SEAM-solver-dhw-legs | solver seam; conditional on re-verification at <BASE> |
| #4402 | D16 | medium | D16-k2-1 | N12-delivered-not-booked | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4403 | D16 | medium | D16-k2-2 | N12-delivered-not-booked | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4404 | D16 | medium | D16-k2-3 | N12-unrealisable-step | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4405 | D16 | medium | D16-k2-8 | N12-delivered-not-booked | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4406 | D16 | medium | D16-k2-4 | N12-unverified-write | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4407 | D16 | medium | D16-k3-3 | N12-unverified-write | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4408 | D16 | medium | D16-k2-11 | N-mode-coupled-write | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4409 | D16 | low | D16-k2-5, D16-k2-6 | N12-unverified-write | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4410 | D16 | low | D16-k2-7 | N-stale-step-actuation | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4411 | D16 | low | D16-k2-10 | N-stale-step-actuation | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4412 | D16 | low | D16-k3-5 | NONE | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4414 | D4 | medium | D4-k3-1 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4415 | D4 | medium | D4-k3-2 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4416 | D4 | medium | D4-k2-A1 | P8 | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4417 | D4 | medium | D4-k2-A2 | P2 | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4418 | D4 | medium | D4-k2-C1 | P1 | keep | R12-SEAM-card-data | card seam; conditional on re-verification at <BASE> |
| #4419 | D4 | low | D4-k1-1 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4420 | D4 | low | D4-k1-2 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4421 | D4 | low | D4-k1-3 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4422 | D4 | low | D4-k2-A3, D4-k2-A4 | NONE | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4423 | D4 | low | D4-k2-A5, D4-k2-B1 | NONE | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4424 | D4 | low | D4-k2-A6 | P2 | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4425 | D4 | low | D4-k2-B2 | N12-translation-drop | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4426 | D4 | low | D4-k2-C2 | P1 | keep | R12-SEAM-card-data | card seam; conditional on re-verification at <BASE> |
| #4427 | D4 | low | D4-k2-C3 | NONE | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4428 | D4 | low | D4-k2-C4 | NONE | keep | R12-SEAM-blueprints | entity and service surface seam; conditional on re-verification at <BASE> |
| #4429 | D4 | low | D4-k3-3, D4-k3-4 | P9 | keep | R12-SEAM-card-visual | card seam; conditional on re-verification at <BASE> |
| #4430 | D17 | high | D17-k1-C1, D17-k2-7, D17-k3-3 | N12-scope-mismatch | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4431 | D17 | medium | D17-k1-A1 | N-dead-input | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4432 | D17 | low | D17-k1-A2 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4433 | D17 | medium | D17-k1-B1 | P2 | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4434 | D17 | low | D17-k1-B2 | N12-sampled-event-miss | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4435 | D17 | low | D17-k1-B3 | N12-flow-discards-input | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4436 | D17 | medium | D17-k1-B4 | P2 | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4437 | D17 | medium | D17-k1-C2 | P2 | keep | R12-SEAM-solver-dhw-legs | solver seam; conditional on re-verification at <BASE> |
| #4438 | D17 | medium | D17-k1-C3 | N12-scope-mismatch | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4439 | D17 | medium | D17-k1-D1 | NONE | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4440 | D17 | medium | D17-k1-D2 | N12-flow-discards-input | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4441 | D17 | low | D17-k1-D3 | N12-reason-misattribution | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4442 | D17 | medium | D17-k1-E1 | N12-flow-discards-input | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4443 | D17 | medium | D17-k1-E2 | N12-reset-scope | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4444 | D17 | medium | D17-k1-E3 | N12-reset-scope | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4445 | D17 | low | D17-k1-E4 | N-dead-input | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4446 | D17 | low | D17-k2-1 | N12-fabricated-fallback | merge -> #4492 | R12-SEAM-inputs-freshness | same root at one seam as #4492; conditional on re-verification at <BASE> |
| #4447 | D17 | medium | D17-k2-2 | N12-flow-discards-input | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4448 | D17 | low | D17-k2-3 | N-dead-input | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4449 | D17 | low | D17-k2-4 | N12-incomplete-enumeration | keep | R12-SEAM-config-flow-input | config surface seam; conditional on re-verification at <BASE> |
| #4450 | D17 | low | D17-k2-5 | N12-objective-shape | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4451 | D17 | low | D17-k2-6 | N12-objective-shape | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4452 | D17 | low | D17-k3-1 | P2 | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4453 | D17 | medium | D17-k3-2 | NONE | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4454 | D17 | low | D17-k3-4 | N12-guard-wrong-quantity | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4455 | D17 | low | D17-k3-5 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4456 | D17 | low | D17-k3-6 | N-restart | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4457 | D17 | high | D17-k3-7 | N-restart | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4458 | D17 | medium | D17-k3-8 | P2 | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4459 | D17 | medium | D17-k3-9 | NONE | keep | R12-SEAM-blueprints | entity and service surface seam; conditional on re-verification at <BASE> |
| #4460 | D17 | low | D17-k3-10 | NONE | keep | R12-SEAM-blueprints | entity and service surface seam; conditional on re-verification at <BASE> |
| #4461 | D17 | low | D17-k3-11 | P1 | keep | R12-SEAM-blueprints | entity and service surface seam; conditional on re-verification at <BASE> |
| #4462 | D10 | medium | D10-k1-4 | N-registry-leak | keep | R12-SEAM-actuation-lifecycle | actuation seam; conditional on re-verification at <BASE> |
| #4463 | D10 | medium | D10-k1-6 | P1 | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4464 | D10 | medium | D10-k2-2 | N-uncleared-issue | keep | R12-SEAM-actuation-lifecycle | actuation seam; conditional on re-verification at <BASE> |
| #4465 | D10 | low | D10-k1-5 | P2 | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4466 | D10 | low | D10-k2-4 | P1 | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4467 | D10 | low | D10-k1-1 | N-log-flood | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4468 | D10 | low | D10-k1-7 | N-log-flood | merge -> #4467 | R12-SEAM-services-repairs | same root at one seam as #4467; conditional on re-verification at <BASE> |
| #4469 | D10 | low | D10-k1-3 | NONE | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4470 | D10 | low | D10-k2-3 | NONE | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4471 | D10 | low | D10-k2-5 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4472 | D10 | low | D10-k2-6 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4473 | D10 | low | D10-k2-7 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4474 | D10 | low | D10-k2-8 | N-entity-metadata | keep | R12-SEAM-entity-metadata | entity and service surface seam; conditional on re-verification at <BASE> |
| #4475 | D10 | low | D10-k2-9 | NONE | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4476 | D10 | low | D10-k3-1 | I5 | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4477 | D10 | low | D10-k3-2 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4478 | D1 | high | D1-k1-1 | N-restore-race | keep | R12-SEAM-actuation-lifecycle | actuation seam; conditional on re-verification at <BASE> |
| #4479 | D1 | medium | D1-k1-3 | N-shared-config | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4480 | D1 | high | D1-k2-1 | P1 | keep | R12-SEAM-store | persisted store seam; conditional on re-verification at <BASE> |
| #4481 | D1 | medium | D1-k2-2 | N-future-instant | keep | R12-SEAM-store | persisted store seam; conditional on re-verification at <BASE> |
| #4482 | D1 | low | D1-k2-3 | N-future-instant | merge -> #4481 | R12-SEAM-store | same root at one seam as #4481; conditional on re-verification at <BASE> |
| #4483 | D1 | low | D1-k2-4 | N-swallowed-failure | keep | R12-SEAM-store | persisted store seam; conditional on re-verification at <BASE> |
| #4484 | D1 | low | D1-k2-5 | P1 | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4485 | D1 | medium | D1-k2-6 | N-log-flood | keep | R12-SEAM-actuation-lifecycle | actuation seam; conditional on re-verification at <BASE> |
| #4486 | D1 | low | D1-k2-7 | N-swallowed-failure | keep | R12-SEAM-store | persisted store seam; conditional on re-verification at <BASE> |
| #4487 | D1 | medium | D1-k2-8 | N12-fabricated-fallback | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4488 | D1 | medium | D1-k2-9 | N-no-expiry | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4489 | D1 | medium | D1-k2-10, D1-k3-3 | N-no-expiry | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4490 | D1 | low | D1-k2-11 | N-no-expiry | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4491 | D1 | high | D1-k2-12 | N-no-expiry | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4492 | D1 | high | D1-k2-13 | N12-fabricated-fallback | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4493 | D1 | medium | D1-k2-14 | N-staleness | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4494 | D1 | medium | D1-k2-15 | P2 | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4495 | D1 | low | D1-k2-16 | N-no-expiry | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4496 | D1 | high | D1-k3-1 | N12-default-overwrites-store | keep | R12-SEAM-store | persisted store seam; conditional on re-verification at <BASE> |
| #4497 | D1 | medium | D1-k3-2 | P1 | keep | R12-SEAM-kernel-time | shared kernel seam; conditional on re-verification at <BASE> |
| #4498 | D1 | low | D1-k3-4 | P1 | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4499 | D1 | low | D1-k3-5 | N-log-flood | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4500 | D1 | low | D1-k3-7 | N-swallowed-failure | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4501 | D1 | low | D1-k3-10 | P1 | keep | R12-SEAM-inputs-guards | input boundary seam; conditional on re-verification at <BASE> |
| #4502 | D1 | low | D1-k3-11 | P1 | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4503 | D1 | low | D1-k3-12 | P1 | keep | R12-SEAM-inputs-guards | input boundary seam; conditional on re-verification at <BASE> |
| #4504 | D1 | low | D1-k3-6 | N-swallowed-failure | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4505 | D10 | low | D10-k1-8 | N-entry-data-placement | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4506 | D1 | low | D1-k3-13 | NONE | keep | R12-SEAM-config-validation | config surface seam; conditional on re-verification at <BASE> |
| #4507 | D13 | medium | D13-k1-1, D13-k1-5 | N-silent-zero | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4508 | D13 | low | D13-k1-2 | N-silent-zero | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4509 | D13 | low | D13-k1-3 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4510 | D13 | low | D13-k1-4 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4511 | D13 | medium | D13-k2-1 | N-vocabulary-drift | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4512 | D13 | medium | D13-k2-2 | N-move-stale-path | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4513 | D13 | medium | D13-k3-1 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4514 | D13 | low | D13-k3-2 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4515 | D13 | medium | D13-k3-3, D13-k3-4 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4516 | D13 | medium | D13-k3-5 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4517 | D13 | medium | D13-k3-6, D13-k3-7, D13-k3-8 | I4 | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4519 | D6 | low | D6-k1-1, D6-k1-3 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4520 | D6 | low | D6-k1-2 | I5 | merge -> #4367 | R12-TEXT-docs-setup | same root at one seam as #4367; conditional on re-verification at <BASE> |
| #4521 | D6 | low | D6-k1-4, D6-k1-6, D6-k1-7, D6-k1-8 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4522 | D6 | low | D6-k1-9 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4523 | D6 | medium | D6-k1-10, D6-k1-11, D6-k1-12 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4524 | D6 | low | D6-k1-13 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4525 | D6 | low | D6-k1-14 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4526 | D6 | low | D6-k1-15 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4527 | D6 | low | D6-k1-16, D6-k1-17 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4528 | D6 | medium | D6-k1-18 | P8 | keep | R12-SEAM-card-data | card seam; conditional on re-verification at <BASE> |
| #4529 | D6 | low | D6-k1-19 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4530 | D6 | low | D6-k1-20, D6-k1-21, D6-k1-22 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4531 | D6 | low | D6-k3-1, D6-k2-35, D6-k2-36, D6-k2-9, D6-k3-8, D6-k2-34 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4532 | D6 | low | D6-k3-2, D6-k3-3, D6-k1-23, D6-k2-33, D6-k2-37 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4533 | D6 | medium | D6-k2-7 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4534 | D6 | low | D6-k2-8 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4535 | D6 | medium | D6-k2-1 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4536 | D6 | low | D6-k2-10 | I5 | keep | R12-TEXT-docs-mechanics | reader docs seam; conditional on re-verification at <BASE> |
| #4537 | D6 | low | D6-k2-11, D6-k2-13 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4538 | D6 | medium | D6-k2-2, D6-k2-14, D6-k2-15, D6-k2-16, D6-k2-17, D6-k2-18, D6-k2-19 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4539 | D6 | low | D6-k2-20, D6-k2-24, D6-k2-25, D6-k2-26 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4540 | D6 | medium | D6-k2-3 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4541 | D6 | medium | D6-k2-4 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4542 | D6 | medium | D6-k2-5, D6-k2-6, D6-k2-27, D6-k2-28, D6-k2-29, D6-k2-30, D6-k2-31, D6-k2-32 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4543 | D6 | low | D6-k2-21, D6-k2-22, D6-k2-23 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4544 | D6 | low | D6-k3-4 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4545 | D6 | low | D6-k3-5, D6-k3-6, D6-k3-7 | I5 | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4546 | D14 | low | D14-k1-1 | N-approval-rebuy | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4547 | D14 | low | D14-k1-3 | N-copy-style | keep | R12-TEXT-product-strings | entity and service surface seam; conditional on re-verification at <BASE> |
| #4548 | D14 | medium | D14-k1-4 | N-dropped-refresh | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4549 | D14 | low | D14-k1-5 | N-duplicated-rule | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4550 | D14 | low | D14-k1-6 | N-finally-return | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4551 | D14 | medium | D14-k1-7 | N-instrument-locator | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4552 | D14 | medium | D14-k1-8 | N-partial-window-extrapolation | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4553 | D14 | medium | D14-k1-9 | N-postreview-merge-red | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4554 | D14 | low | D14-k1-11 | N-restore-race | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4555 | D14 | low | D14-k1-12 | N-stamp-claim-conflict | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4556 | D14 | low | D14-k1-13 | N-step-grid | keep | R12-SEAM-card-data | card seam; conditional on re-verification at <BASE> |
| #4557 | D14 | low | D14-k1-14 | N-swallowed-failure | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4558 | D14 | low | D14-k1-16 | P10 | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4559 | D14 | low | D14-k1-17 | P8 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4560 | D14 | low | D14-k2-1 | I5 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4561 | D14 | low | D14-k2-A2 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4562 | D14 | low | D14-k2-A3 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4563 | D14 | low | D14-k2-A4 | N-staleness | keep | R12-SEAM-inputs-freshness | input boundary seam; conditional on re-verification at <BASE> |
| #4564 | D14 | medium | D14-k2-B1 | P5 | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4565 | D14 | low | D14-k2-B2 | N-shared-config | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4566 | D14 | low | D14-k2-B3 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4567 | D14 | low | D14-k2-B4 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4568 | D14 | low | D14-k2-B5 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4569 | D14 | low | D14-k2-C1 | P7 | merge -> #4711 | R12-SEAM-kernel-time | same root at one seam as #4711; conditional on re-verification at <BASE> |
| #4570 | D14 | medium | D14-k2-C2 | P4 | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4571 | D14 | medium | D14-k2-C3 | P2 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4572 | D14 | low | D14-k2-C4 | N-structure-blind | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4573 | D14 | low | D14-k2-D1 | I2 | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4574 | D14 | medium | D14-k2-D2 | I1 | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4575 | D14 | low | D14-k2-D3 | I4 | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4576 | D14 | low | D14-k2-D4 | I5 | keep | R12-TEXT-docs-setup | reader docs seam; conditional on re-verification at <BASE> |
| #4577 | D14 | low | D14-k2-D5 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4578 | D14 | low | D14-k2-D6 | N-move-stale-path | keep | R12-SEAM-test-barriers | test suite seam; conditional on re-verification at <BASE> |
| #4579 | D14 | medium | D14-k2-E1 | N-provisional-gate-red-read-final | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4580 | D14 | low | D14-k2-E2 | N-host-platform-unrun | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4581 | D14 | low | D14-k2-E3 | N-host-platform-unrun | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4582 | D14 | low | D14-k2-E5 | N-livehead-operator-cancel | keep | R12-GOV-ci-hazards | governance instruments seam; conditional on re-verification at <BASE> |
| #4583 | D14 | low | D14-k3-1 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4584 | D14 | low | D14-k3-2 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4585 | D12 | low | D12-k1-1 | N12-feature-ungated | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4586 | D12 | medium | D12-k2-3 | N12-feature-ungated | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4587 | D12 | medium | D12-k3-1 | N-event-misattribution | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4588 | D12 | medium | D12-k3-2 | N12-feature-ungated | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4589 | D12 | low | D12-k2-2, D12-k3-3 | N12-unverified-write | keep | R12-SEAM-actuation-release | actuation seam; conditional on re-verification at <BASE> |
| #4590 | D9 | medium | D9-k1-1 | N-solve-recompute | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4591 | D9 | medium | D9-k3-1 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4592 | D9 | low | D9-k3-2 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4593 | D9 | low | D9-k3-4 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4594 | D9 | medium | D9-k3-5 | N12-detector-blind-spot | keep | R12-SEAM-test-gates | test suite seam; conditional on re-verification at <BASE> |
| #4595 | D11 | high | D11-k1-3, D11-k3-1, D11-k1-1 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4596 | D11 | high | D11-k2-11 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4597 | D11 | medium | D11-k2-6 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4598 | D11 | high | D11-k3-20 | I3 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4599 | D11 | medium | D11-k2-13, D11-k2-15 | I4 | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4600 | D11 | low | D11-k2-16, D11-k2-17, D11-k2-18, D11-k2-19, D11-k2-20, D11-k2-21 | N-duplicated-rule | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4601 | D11 | low | D11-k2-22 | N-duplicated-rule | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4602 | D11 | low | D11-k2-14, D11-k2-27 | I4 | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4603 | D11 | low | D11-k2-23 | N-duplicated-rule | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4604 | D11 | medium | D11-k2-12 | N-silent-stop | keep | R12-GOV-record-contracts | governance text seam; conditional on re-verification at <BASE> |
| #4605 | D11 | medium | D11-k2-25 | N12-detector-blind-spot | keep | R12-GOV-metrics | governance instruments seam; conditional on re-verification at <BASE> |
| #4606 | D11 | low | D11-k2-26 | NONE | keep | R12-GOV-record-contracts | governance text seam; conditional on re-verification at <BASE> |
| #4607 | D11 | low | D11-k2-29 | I5 | keep | R12-TEXT-dev-docs | governance text seam; conditional on re-verification at <BASE> |
| #4608 | D11 | low | D11-k2-1 | NONE | keep | R12-GOV-supply-chain | governance instruments seam; conditional on re-verification at <BASE> |
| #4609 | D11 | low | D11-k2-2 | I3 | keep | R12-GOV-identity-exemption | governance text seam; conditional on re-verification at <BASE> |
| #4610 | D11 | low | D11-k2-3, D11-k2-8 | NONE | keep | R12-GOV-supply-chain | governance instruments seam; conditional on re-verification at <BASE> |
| #4611 | D11 | low | D11-k2-4 | NONE | decided | decided: round 12, card C3 | owner ruling on card C3, option a (tvofi, 2026-12-20 ~09:15Z, relayed): strict up-to-date checks and last-push approval stay off on main; strict checks re-run every open pull request's gate after each main merge, which the owner's CI rulings bound. The issue closes as a recorded decision with this reason; no build.; conditional on re-verification at <BASE> |
| #4612 | D11 | medium | D11-k1-2 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4613 | D11 | medium | D11-k1-4, D11-k3-2, D11-k3-3, D11-k3-4 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4614 | D11 | medium | D11-k3-5 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4615 | D11 | medium | D11-k1-5 | I1 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4616 | D11 | low | D11-k1-6 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4617 | D11 | medium | D11-k1-7 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4618 | D11 | low | D11-k1-8, D11-k1-9 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4619 | D11 | low | D11-k1-10 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4620 | D11 | medium | D11-k3-6 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4621 | D11 | medium | D11-k3-7 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4622 | D11 | medium | D11-k3-10 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4623 | D11 | medium | D11-k3-11 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4624 | D11 | medium | D11-k3-12 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4625 | D11 | medium | D11-k3-13 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4626 | D11 | medium | D11-k3-14 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4627 | D11 | medium | D11-k3-15 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4628 | D11 | medium | D11-k3-16 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4629 | D11 | medium | D11-k3-17 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4630 | D11 | low | D11-k3-18 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4631 | D11 | low | D11-k3-19 | I1 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4632 | D11 | low | D11-k3-21 | I3 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4633 | D11 | medium | D11-k3-22 | I1 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4634 | D11 | low | D11-k3-23 | N12-unchecked-contract | keep | R12-GOV-record-contracts | governance text seam; conditional on re-verification at <BASE> |
| #4635 | D11 | medium | D11-k3-24 | NONE | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4636 | D11 | low | D11-k3-25 | I1 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4637 | D11 | medium | D11-k3-26 | N12-unchecked-contract | keep | R12-GOV-record-contracts | governance text seam; conditional on re-verification at <BASE> |
| #4638 | D11 | medium | D11-k3-27 | I3 | keep | R12-GOV-selftest-seat | governance instruments seam; conditional on re-verification at <BASE> |
| #4639 | D11 | low | D11-k3-28 | I3 | keep | R12-GOV-scan-coverage | governance instruments seam; conditional on re-verification at <BASE> |
| #4640 | D11 | medium | D11-k3-29 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4641 | D11 | medium | D11-k3-30 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4642 | D11 | low | D11-k3-31 | I4 | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4643 | D11 | low | D11-k3-32 | I4 | keep | R12-GOV-policy-dedup | governance text seam; conditional on re-verification at <BASE> |
| #4644 | D11 | medium | D11-k3-33 | I1 | keep | R12-GOV-selftest-policy | governance instruments seam; conditional on re-verification at <BASE> |
| #4645 | D11 | critical | D11-k2-7, D11-k2-10, D11-k3-9, D11-k3-8 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4646 | D11 | medium | D11-k2-5 | I3 | keep | R12-GOV-merge-integrity | governance instruments seam; conditional on re-verification at <BASE> |
| #4647 | D2 | low | D2-k1-1 | N12-unscaled-threshold | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4648 | D2 | low | D2-k1-2 | N12-energy-not-conserved | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4649 | D2 | low | D2-k1-3 | P2 | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4650 | D2 | low | D2-k1-4 | N12-missing-physical-bound | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4651 | D2 | low | D2-k2-1 | N-wrong-law | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4652 | D2 | low | D2-k2-2 | N12-missing-physical-bound | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4653 | D2 | high | D2-k2-3 | P2 | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4654 | D2 | medium | D2-k2-4 | N12-delivered-not-booked | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4655 | D2 | low | D2-k2-5 | P2 | keep | R12-SEAM-solver-dhw-legs | solver seam; conditional on re-verification at <BASE> |
| #4656 | D2 | low | D2-k2-6 | P2 | merge -> #4706 | R12-SEAM-plant-laws | same root at one seam as #4706; conditional on re-verification at <BASE> |
| #4657 | D2 | medium | D2-k3-1 | P2 | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4658 | D2 | medium | D2-k3-2 | NONE | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4659 | D2 | low | D2-k3-3 | NONE | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4660 | D2 | low | D2-k3-4 | N-dead-input | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4661 | D2 | medium | D2-k3-5 | P2 | keep | R12-SEAM-solver-publish | solver seam; conditional on re-verification at <BASE> |
| #4662 | D2 | medium | D2-k3-6 | N12-scope-mismatch | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4663 | D2 | low | D2-k3-7 | N-inverted-aggregate | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4664 | D2 | medium | D2-k3-8 | P2 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4665 | D2 | low | D2-k3-9 | N12-scope-mismatch | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4666 | D2 | low | D2-k3-10 | P5 | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4667 | D2 | medium | D2-k3-11 | N-confounded-learner | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4668 | D2 | low | D2-k3-12 | N-confounded-learner | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4669 | D2 | medium | D2-k3-13 | N-event-misattribution | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4670 | D2 | high | D2-k3-14 | N-confounded-learner | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4671 | D2 | low | D2-k3-15 | P2 | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4672 | D7 | medium | D7-k1-1, D7-k3-4, D7-k1-9, D7-k1-2, D7-k1-7, D7-k1-11, D7-k1-12 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4673 | D7 | low | D7-k1-4, D7-k1-3 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4674 | D7 | low | D7-k3-3, D7-k1-8, D7-k3-5 | N-structure-blind | keep | R12-SEAM-dead-state | shared kernel seam; conditional on re-verification at <BASE> |
| #4675 | D7 | medium | D7-k1-10 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4676 | D7 | low | D7-k1-5, D7-k1-6 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4677 | D7 | low | D7-k1-28, D7-k1-17, D7-k1-29 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4678 | D7 | low | D7-k1-13, D7-k1-14, D7-k1-15, D7-k1-16 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4679 | D7 | low | D7-k1-18, D7-k1-19, D7-k1-26 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4680 | D7 | low | D7-k1-20, D7-k1-21 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4681 | D7 | low | D7-k1-22, D7-k1-23 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4682 | D7 | low | D7-k1-24, D7-k1-25 | N-structure-blind | keep | R12-ARCHSCORE-COUNTERS | governance instruments seam; conditional on re-verification at <BASE> |
| #4683 | D7 | low | D7-k1-27 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4684 | D7 | low | D7-k1-30 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4685 | D7 | low | D7-k1-31 | N-structure-blind | keep | R12-SEAM-structure-counters | test suite seam; conditional on re-verification at <BASE> |
| #4686 | D7 | low | D7-k1-32 | N-duplicated-rule | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4687 | D7 | low | D7-k1-33 | NONE | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4688 | D7 | low | D7-k1-34 | NONE | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4689 | D7 | low | D7-k1-35 | N-duplicated-rule | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4690 | D7 | low | D7-k1-36 | N-duplicated-rule | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4691 | D7 | low | D7-k1-37 | N-duplicated-rule | keep | R12-SEAM-inputs-guards | input boundary seam; conditional on re-verification at <BASE> |
| #4692 | D7 | low | D7-k1-38 | N-duplicated-rule | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4693 | D7 | low | D7-k1-39 | N-duplicated-rule | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4694 | D7 | low | D7-k1-40 | N-duplicated-rule | keep | R12-SEAM-services-repairs | entity and service surface seam; conditional on re-verification at <BASE> |
| #4695 | D7 | low | D7-k1-41 | N-duplicated-rule | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4696 | D7 | low | D7-k2-1 | N-restore-race | keep | R12-SEAM-cycle | cycle seam; conditional on re-verification at <BASE> |
| #4697 | D7 | low | D7-k2-2 | P2 | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4698 | D7 | low | D7-k2-3 | P2 | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4699 | D7 | medium | D7-k2-5 | P5 | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4700 | D7 | low | D7-k3-1 | I1 | keep | R12-SEAM-money-scenario-hybrid | money seam; conditional on re-verification at <BASE> |
| #4701 | D7 | low | D7-k3-2 | N-duplicated-rule | keep | R12-SEAM-money-scenario-hybrid | money seam; conditional on re-verification at <BASE> |
| #4702 | D7 | medium | D7-k3-7 | P2 | keep | R12-SEAM-money-scenario-hybrid | money seam; conditional on re-verification at <BASE> |
| #4703 | D7 | low | D7-k3-8 | P2 | keep | R12-SEAM-kernel-time | shared kernel seam; conditional on re-verification at <BASE> |
| #4704 | D7 | low | D7-k3-9 | P2 | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4705 | D7 | low | D7-k3-10 | P2 | keep | R12-SEAM-money-scenario-hybrid | money seam; conditional on re-verification at <BASE> |
| #4706 | D7 | medium | D7-k3-11 | P2 | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |
| #4707 | D7 | low | D7-k3-12 | P2 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4708 | D7 | low | D7-k3-13 | P2 | keep | R12-SEAM-money-scenario-hybrid | money seam; conditional on re-verification at <BASE> |
| #4709 | D7 | low | D7-k3-14 | P2 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4710 | D7 | medium | D7-k3-15 | P2 | keep | R12-SEAM-entry-config | input boundary seam; conditional on re-verification at <BASE> |
| #4711 | D7 | medium | D7-k3-16, D7-k3-17 | P7 | keep | R12-SEAM-kernel-time | shared kernel seam; conditional on re-verification at <BASE> |
| #4712 | D7 | low | D7-k3-18 | P2 | keep | R12-SEAM-kernel-time | shared kernel seam; conditional on re-verification at <BASE> |
| #4713 | D0 | low | D0-k1-1, D0-k2-1 | P4 | keep | R12-SEAM-solver-objective | solver seam; conditional on re-verification at <BASE> |
| #4716 | D3 | high | D3-k1-5 | I1 | keep | R12-SEAM-plant-shape | plant model seam; conditional on re-verification at <BASE> |
| #4717 | D3 | high | D3-k1-7 | I1 | keep | R12-SEAM-learners-sysid | learners seam; conditional on re-verification at <BASE> |
| #4718 | D3 | medium | D3-k1-1 | I1 | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4719 | D3 | medium | D3-k1-8 | I1 | keep | R12-SEAM-actuation-step | actuation seam; conditional on re-verification at <BASE> |
| #4720 | D3 | medium | D3-k2-2 | I1 | keep | R12-SEAM-inputs-guards | input boundary seam; conditional on re-verification at <BASE> |
| #4721 | D3 | medium | D3-k2-1, D3-k2-6 | I1 | keep | R12-SEAM-money-settlement | money seam; conditional on re-verification at <BASE> |
| #4722 | D3 | low | D3-k2-3, D3-k2-5, D3-k2-7 | I1 | keep | R12-SEAM-learners-admission | learners seam; conditional on re-verification at <BASE> |
| #4723 | D3 | low | D3-k2-9 | I1 | keep | R12-SEAM-inputs-guards | input boundary seam; conditional on re-verification at <BASE> |
| #4724 | D3 | low | D3-k1-2, D3-k1-3 | I1 | keep | R12-SEAM-solver-dhw-legs | solver seam; conditional on re-verification at <BASE> |
| #4725 | D3 | low | D3-k1-4 | I1 | keep | R12-SEAM-money-tariff | money seam; conditional on re-verification at <BASE> |
| #4726 | D3 | medium | D3-k3-1 | I1 | keep | R12-SEAM-learners-dhw | learners seam; conditional on re-verification at <BASE> |
| #4727 | D3 | medium | D3-k3-2 | I1 | keep | R12-SEAM-modes | cycle seam; conditional on re-verification at <BASE> |
| #4728 | D3 | medium | D3-k3-4 | I1 | keep | R12-SEAM-actuation-feedback | actuation seam; conditional on re-verification at <BASE> |
| #4729 | D3 | medium | D3-k3-7 | I1 | keep | R12-SEAM-plant-laws | plant model seam; conditional on re-verification at <BASE> |

## Appendix B. Class roll-ups

| roll-up | class | members | owning groups | disposition |
|---|---|---|---|---|
| #4730 | R12-I5 | #4376, #4523, #4533, #4535, #4538, #4540, #4541, #4542, #4367, #4368, #4369, #4370, #4371, #4372, #4378, #4380, #4381, #4382, #4383, #4384, #4385, #4386, #4387, #4388, #4390, #4393, #4394, #4396, #4432, #4455, #4476, #4477, #4519, #4520, #4521, #4522, #4524, #4525, #4526, #4527, #4529, #4530, #4531, #4532, #4534, #4536, #4537, #4539, #4543, #4544, #4545, #4560, #4576, #4607 | R12-GOV-scan-coverage, R12-GOV-selftest-seat, R12-SEAM-services-repairs, R12-TEXT-comments-production, R12-TEXT-comments-tooling, R12-TEXT-dev-docs, R12-TEXT-docs-mechanics, R12-TEXT-docs-setup, R12-TEXT-product-strings | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4731 | R12-I1 | #4716, #4717, #4574, #4613, #4614, #4615, #4617, #4620, #4621, #4622, #4623, #4624, #4625, #4626, #4627, #4628, #4629, #4633, #4640, #4641, #4644, #4718, #4719, #4720, #4721, #4726, #4727, #4728, #4729, #4616, #4618, #4619, #4630, #4631, #4636, #4700, #4722, #4723, #4724, #4725 | R12-GOV-scan-coverage, R12-GOV-selftest-policy, R12-GOV-selftest-seat, R12-SEAM-actuation-feedback, R12-SEAM-actuation-step, R12-SEAM-inputs-guards, R12-SEAM-learners-admission, R12-SEAM-learners-dhw, R12-SEAM-learners-sysid, R12-SEAM-modes, R12-SEAM-money-scenario-hybrid, R12-SEAM-money-settlement, R12-SEAM-money-tariff, R12-SEAM-plant-laws, R12-SEAM-plant-shape, R12-SEAM-solver-dhw-legs, R12-SEAM-test-gates | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4732 | R12-P2 | #4653, #4417, #4433, #4436, #4437, #4458, #4494, #4571, #4657, #4661, #4664, #4702, #4706, #4710, #4424, #4452, #4465, #4649, #4655, #4656, #4671, #4697, #4698, #4703, #4704, #4705, #4707, #4708, #4709, #4712 | R12-SEAM-actuation-step, R12-SEAM-config-flow-input, R12-SEAM-config-validation, R12-SEAM-entry-config, R12-SEAM-inputs-freshness, R12-SEAM-kernel-time, R12-SEAM-learners-admission, R12-SEAM-modes, R12-SEAM-money-scenario-hybrid, R12-SEAM-money-settlement, R12-SEAM-money-tariff, R12-SEAM-plant-laws, R12-SEAM-plant-shape, R12-SEAM-solver-dhw-legs, R12-SEAM-solver-publish | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4733 | R12-N-structure-blind | #4672, #4675, #4561, #4562, #4566, #4567, #4568, #4572, #4577, #4673, #4674, #4676, #4677, #4678, #4679, #4680, #4681, #4682, #4683, #4684, #4685 | R12-ARCHSCORE-COUNTERS, R12-SEAM-dead-state, R12-SEAM-structure-counters, R12-SEAM-test-barriers | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4734 | R12-N-duplicated-rule | #4549, #4600, #4601, #4603, #4686, #4689, #4690, #4691, #4692, #4693, #4694, #4695, #4701 | R12-GOV-policy-dedup, R12-SEAM-entry-config, R12-SEAM-inputs-guards, R12-SEAM-modes, R12-SEAM-money-scenario-hybrid, R12-SEAM-money-tariff, R12-SEAM-plant-laws, R12-SEAM-services-repairs, R12-SEAM-solver-objective | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4735 | R12-I4 | #4513, #4515, #4516, #4517, #4599, #4509, #4510, #4514, #4575, #4602, #4642, #4643 | R12-GOV-ci-hazards, R12-GOV-metrics, R12-GOV-policy-dedup | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4736 | R12-P1 | #4480, #4418, #4463, #4497, #4426, #4461, #4466, #4484, #4498, #4501, #4502, #4503 | R12-SEAM-blueprints, R12-SEAM-card-data, R12-SEAM-config-validation, R12-SEAM-entry-config, R12-SEAM-inputs-guards, R12-SEAM-kernel-time, R12-SEAM-money-tariff, R12-SEAM-services-repairs, R12-SEAM-store | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4737 | R12-I3 | #4645, #4595, #4596, #4598, #4597, #4612, #4638, #4646, #4609, #4632, #4639 | R12-GOV-identity-exemption, R12-GOV-merge-integrity, R12-GOV-scan-coverage, R12-GOV-selftest-seat | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4738 | R12-N12-detector-blind-spot | #4591, #4594, #4605, #4583, #4584, #4592, #4593 | R12-GOV-metrics, R12-SEAM-test-gates | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4739 | R12-N-comment-style | #4379, #4389, #4391, #4392, #4395, #4397 | R12-TEXT-comments-production, R12-TEXT-comments-tooling, R12-TEXT-docs-mechanics | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4740 | R12-N-entity-metadata | #4363, #4366, #4471, #4472, #4473, #4474 | R12-SEAM-entity-metadata | keep; closes at the merge of R12-SEAM-entity-metadata (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4741 | R12-P9 | #4414, #4415, #4419, #4420, #4421, #4429 | R12-SEAM-card-visual | keep; closes at the merge of R12-SEAM-card-visual (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4742 | R12-N-no-expiry | #4491, #4488, #4489, #4490, #4495 | R12-SEAM-inputs-freshness, R12-SEAM-money-tariff | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4743 | R12-N-swallowed-failure | #4483, #4486, #4500, #4504, #4557 | R12-SEAM-config-validation, R12-SEAM-learners-sysid, R12-SEAM-store, R12-SEAM-test-barriers | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4744 | R12-N12-unverified-write | #4400, #4406, #4407, #4409, #4589 | R12-SEAM-actuation-release | keep; closes at the merge of R12-SEAM-actuation-release (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4745 | R12-N-dead-input | #4431, #4445, #4448, #4660 | R12-SEAM-config-flow-input, R12-SEAM-plant-shape, R12-SEAM-solver-publish | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4746 | R12-N-log-flood | #4485, #4467, #4468, #4499 | R12-SEAM-actuation-lifecycle, R12-SEAM-actuation-release, R12-SEAM-services-repairs | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4747 | R12-N12-delivered-not-booked | #4402, #4403, #4405, #4654 | R12-SEAM-actuation-feedback | keep; closes at the merge of R12-SEAM-actuation-feedback (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4748 | R12-N12-flow-discards-input | #4440, #4442, #4447, #4435 | R12-SEAM-config-flow-input | keep; closes at the merge of R12-SEAM-config-flow-input (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4749 | R12-N12-scope-mismatch | #4430, #4438, #4662, #4665 | R12-SEAM-modes, R12-SEAM-money-settlement, R12-SEAM-money-tariff | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4750 | R12-N-confounded-learner | #4670, #4667, #4668 | R12-SEAM-learners-dhw, R12-SEAM-learners-sysid | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4751 | R12-N-restore-race | #4478, #4554, #4696 | R12-SEAM-actuation-lifecycle, R12-SEAM-cycle, R12-SEAM-learners-sysid | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4752 | R12-P5 | #4564, #4699, #4666 | R12-SEAM-learners-sysid | keep; closes at the merge of R12-SEAM-learners-sysid (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4753 | R12-P8 | #4416, #4528, #4559 | R12-SEAM-card-data, R12-SEAM-config-flow-input, R12-SEAM-money-settlement | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4754 | R12-N12-fabricated-fallback | #4492, #4487, #4446 | R12-SEAM-inputs-freshness | keep; closes at the merge of R12-SEAM-inputs-freshness (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4755 | R12-N12-feature-ungated | #4586, #4588, #4585 | R12-SEAM-plant-shape, R12-SEAM-solver-objective | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4756 | R12-N-event-misattribution | #4587, #4669 | R12-SEAM-learners-dhw | keep; closes at the merge of R12-SEAM-learners-dhw (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4757 | R12-N-future-instant | #4481, #4482 | R12-SEAM-store | keep; closes at the merge of R12-SEAM-store (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4758 | R12-N-host-platform-unrun | #4580, #4581 | R12-GOV-ci-hazards | keep; closes at the merge of R12-GOV-ci-hazards (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4759 | R12-N-move-stale-path | #4512, #4578 | R12-GOV-metrics, R12-SEAM-test-barriers | keep; closes at the merge of R12-CLASS-CLOSE-GOV (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4760 | R12-N-restart | #4457, #4456 | R12-SEAM-learners-admission | keep; closes at the merge of R12-SEAM-learners-admission (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4761 | R12-N-shared-config | #4479, #4565 | R12-SEAM-cycle | keep; closes at the merge of R12-SEAM-cycle (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4762 | R12-N-silent-zero | #4507, #4508 | R12-GOV-metrics | keep; closes at the merge of R12-GOV-metrics (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4763 | R12-N-stale-step-actuation | #4410, #4411 | R12-SEAM-actuation-step | keep; closes at the merge of R12-SEAM-actuation-step (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4764 | R12-N-staleness | #4493, #4563 | R12-SEAM-inputs-freshness | keep; closes at the merge of R12-SEAM-inputs-freshness (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4765 | R12-N-unreleased-hold | #4398, #4399 | R12-SEAM-actuation-release | keep; closes at the merge of R12-SEAM-actuation-release (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4766 | R12-P4 | #4570, #4713 | R12-SEAM-solver-objective | keep; closes at the merge of R12-SEAM-solver-objective (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4767 | R12-P7 | #4711, #4569 | R12-SEAM-kernel-time | keep; closes at the merge of R12-SEAM-kernel-time (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4768 | R12-N12-duplicate-display-name | #4364, #4365 | R12-SEAM-entity-metadata | keep; closes at the merge of R12-SEAM-entity-metadata (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4769 | R12-N12-missing-physical-bound | #4650, #4652 | R12-SEAM-plant-laws | keep; closes at the merge of R12-SEAM-plant-laws (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4770 | R12-N12-objective-shape | #4450, #4451 | R12-SEAM-solver-objective | keep; closes at the merge of R12-SEAM-solver-objective (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4771 | R12-N12-reason-misattribution | #4362, #4441 | R12-SEAM-solver-publish | keep; closes at the merge of R12-SEAM-solver-publish (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4772 | R12-N12-reset-scope | #4443, #4444 | R12-SEAM-entry-config, R12-SEAM-learners-admission | keep; closes at the merge of R12-CLASS-CLOSE-PRODUCT (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |
| #4773 | R12-N12-unchecked-contract | #4637, #4634 | R12-GOV-record-contracts | keep; closes at the merge of R12-GOV-record-contracts (revision 5, ADR-R12-029); its sweep is a fitness function of each owning group |

## Revision 6 (2026-12-21): Ledgered mutation survivors

- Owner ruling (2026-12-21): added `R12-LEDGERED-SURVIVORS` to `wave-r12-groups.draft.json` and `PLAN.json` to triage and fix every ledgered survivor in `tests/mutation_survivors.json` (live count derived at merge base; never hardcode a literal). Each entry receives either a behavioural test killing the mutant (`tests/mutation_ledger/killed_by/`) or, only when provably equivalent, a recorded equivalence proof (`tests/mutation_ledger/survivor_triage/` via `tests/mutation_table.py`). Never automated (`ci-autofix.md`); split into seam-owned sub-parts at `R12-P3-REPLAN` if needed.

## Revision 7 (2026-12-21): Stage A (`Zone groups`) and Round 13 Stage B (`One zone per room`) readiness

Owner ruling (2026-12-21): incorporate Stage A (`Zone groups`, 7 `R12-NZONE-*` groups) in Round 12 while locking every Stage A schema, physics, solver, learner, and actuation/surface contract to be **Stage-B-ready for Round 13 (`One zone per room`)**, keeping `R12-LEDGERED-SURVIVORS` (Revision 6) verbatim intact. Note: `#4333` (`R11-OWNER-TWO-TANK-COUPLING-COP`) and `#4359` (`R11-OWNER-SETUP-PROCESS-VIEW`) are already merged on `origin/main` (`7cb371d3e1`).

### Stage A groups added (`123 -> 130` groups)

| group | size | lane | seam | touches `coordinator.py` | design / ADR | `after` edges | projected start -> finish (cap 3) |
|---|---|---|---|---|---|---|---|
| `R12-NZONE-SCHEMA` | M | CORE | input boundary | no | `ADR-R12-032` (approved shape) | `R12-SEAM-entry-config`, `R12-SEAM-store` | `2026-12-23T19:54Z` -> `2026-12-25T05:51Z` |
| `R12-NZONE-LEARNER` | L | CORE | learners | **yes (1 of 2)** | `designer.md` owed (`ADR-R12-034`) | `R12-NZONE-SCHEMA`, `R12-SEAM-learners-sysid`, `R12-SEAM-learners-admission` | `2026-12-25T07:00Z` -> `2026-12-26T18:06Z` |
| `R12-NZONE-PHYSICS` | L | CORE | plant model | no | **umbrella `designer.md` owed in Wave 1** (`ADR-R12-033`) | `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, `R12-SEAM-plant-laws` | `2026-12-25T05:51Z` -> `2026-12-26T16:57Z` |
| `R12-NZONE-SOLVER` | L | CORE | solver | no | `designer.md` owed (`ADR-R12-033`) | `R12-NZONE-PHYSICS`, `R12-SEAM-solver-objective`, `R12-SEAM-money-settlement`, `R12-SEAM-modes` | `2026-12-26T16:57Z` -> `2026-12-28T04:03Z` |
| `R12-NZONE-CYCLE-SURFACE` | L | CORE | cycle | **yes (2 of 2)** | `designer.md` owed (`ADR-R12-035`) | `R12-NZONE-SOLVER`, `R12-NZONE-LEARNER`, `R12-SEAM-solver-publish`, `R12-SEAM-inputs-freshness`, `R12-SEAM-cycle`, `R12-SEAM-entity-metadata`, `R12-SEAM-services-repairs` | `2026-12-28T04:03Z` -> `2026-12-29T15:09Z` |
| `R12-NZONE-CONFIG-FLOW` | M | CORE | config surface | no | `ADR-R12-032` (approved shape) | `R12-NZONE-SCHEMA`, `R12-SEAM-config-flow-input`, `R12-SEAM-config-validation` | `2026-12-25T09:21Z` -> `2026-12-26T19:18Z` |
| `R12-NZONE-CARD-DOCS` | M | DOCS | card | no | `ADR-R12-036` (approved shape) | `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-SEAM-card-data`, `R12-SEAM-card-visual` | `2026-12-29T15:09Z` -> `2026-12-31T01:06Z` |

### Stage-B readiness contracts locked for Round 13 (`One zone per room`)

1. **Schema & ID stability (`ADR-R12-032`)**: `ZoneGroupSpec` carries a stable `group_id`, `rooms: tuple[str, ...]` from `CONF_ROOM_TEMPERATURE_ENTITIES` (`1 room = 1 group` requires zero migration), per-group comfort bounds, and an inactive schema-reserved `actuation_slot` (`ZoneActuationSlot | None`) persisted losslessly through `EntryConfig` and `store.DOMAINS` (hidden from Stage A wizard forms unless zero UX noise).
2. **Physics & solver scalability (`ADR-R12-033`)**: unconditionally monotone exact matrix-exponential or implicit `K x K` state-transition step over symmetric `[K, K]` `inter_zone_transfer` coupling, eliminating explicit-Euler stiffness at `K=4..32` (`ROOMS_MAX`) on Raspberry-Pi-class targets (`D9`); clean separation of total compressor electrical draw `P_elec[B, n]` from per-group thermal allocation `Q_group[B, K, n]`; `[B, K, n]` `(A_step, B_step)` boundary ready for Round 13 analytic adjoint gradients or a convex QP/LP per-room subproblem (never black-box `K*n` finite-difference L-BFGS-B); a house that stores no groups stays bit for bit (ADR-R12-033 as amended).
3. **Learner & live identifiability evidence (`ADR-R12-034`)**: `inter_zone_transfer` remains strictly topology-derived (never online-fitted); per-group UA/solar learning gated on `identifiability_report` (`|r| < 0.9`, `t >= 3.0`) and `learning_freeze`; `_async_learn_lower_floor_loss` retired out of `coordinator.py`; per-group identifiability, collinearity, and call-share diagnostics emitted in `diagnostics.py` so Round 12 installs feed Round 13 Stage B's entry gate.
4. **Actuation & surface seam readiness (`ADR-R12-035`)**: typed `ZoneView` / `zones` slice in `payload.py`; `UpperFloorTempSensor` / `LowerFloorTempSensor` `unique_id`s preserved as Zone 0/1 aliases; single static HA service device preserved (`README.md:330-333` on `origin/main` `7cb371d3e1`); `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` target descriptors kept parameterized for Round 13 multi-`climate` write/read-back/hold/restore (`ADR-R12-008`) while Stage A writes exclusively to the heat pump. (superseded by the amendment of ADR-R12-035)
5. **Zero-budget-raise pure-module architecture (`ADR-R12-036`)**: four pure domain modules (`<2,000 LOC` net new across pure helpers after retiring inline two-zone branches) hold all 21 `tests/structure_budgets.json` metrics, `coord_footprint`, `services.py` `.const <= 50` (`const_modules_over_50`), `card_clone_copies`, and `card_rule_copies` with zero budget raises, enabling Round 13's 3-group Stage B blueprint (`R13-PER-ROOM-SOLVER-ALLOC`, `R13-PER-ROOM-ACTUATION-CLIMATE`, `R13-PER-ROOM-FLOW-CARD`) without rewriting Stage A.

### Sequencing and coordinator-cap discipline

- **No merge into intake physics/solver groups**: `R12-SEAM-plant-laws` and `R12-SEAM-solver-objective` stay separate prerequisite groups ahead of `R12-NZONE-PHYSICS` and `R12-NZONE-SOLVER`.
- **Text-after-behaviour (`ADR-R12-018`)**: `R12-TEXT-product-strings`, `R12-TEXT-docs-setup`, and `R12-TEXT-comments-production` add `after: [..., "R12-NZONE-CONFIG-FLOW", "R12-NZONE-CARD-DOCS"]`; `R12-TEXT-docs-mechanics` adds `after: [..., "R12-NZONE-CARD-DOCS"]`; `R12-CLASS-CLOSE-PRODUCT` adds all 7 `R12-NZONE-*` groups to `after:`.
- **Roadmap (`ROADMAP.md`)**: `ROADMAP.md` (INERT in `tests/closure.py`) is updated in Revision 7 to state the Stage A (`Zone groups`, Round 12, heat-pump-only writes + live identifiability diagnostics + Stage-B-ready contracts) and Stage B (`One zone per room`, Round 13, per-room `climate` / valve actuation and adjoint/QP allocation) phased rollout; when `R12-NZONE-CARD-DOCS` merges at the end of Stage A, it retires `Zone groups` from future work in `ROADMAP.md` leaving Stage B.
- **Coordinator cap (`--coordinator-cap 3`)**: **only 2** of the 7 `R12-NZONE-*` groups (`R12-NZONE-LEARNER` and `R12-NZONE-CYCLE-SURFACE`) touch `coordinator.py`, and `R12-NZONE-CYCLE-SURFACE` waits on `R12-NZONE-LEARNER`, so Stage A adds zero concurrent coordinator contention. At cap 3, the 308.97 h wall equals the 306.98 h critical path plus the 2 h closure lead (no coordinator-cap stall on the critical chain).

### Updated `replan.py` projections (`130` groups)

Command:
`python3 -I tools/plan/replan.py --repo . --roster-file ../proj/wave-r12-groups.json --durations tools/plan/durations.json --start 2026-12-21T00:00:00Z --coordinator-cap <3|2> --out dev/audit/rounds/round12/plan/PROJECTION-<draft|cap2>.json`

- **Cap 3 (`PROJECTION-draft.json`)**: critical path **306.98 h**, wall **308.97 h**, closure **`2027-01-02T20:58:00Z`**, CI **13,725.0 min** over **92 batches**, **30 stamps**, critical chain `R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV` (depth 9).
- **Cap 2 (`PROJECTION-cap2.json`)**: critical path **306.98 h**, wall **379.6 h**, closure **`2027-01-05T19:36:00Z`**, CI **13,725.0 min** over **92 batches**, **30 stamps**.
- **Objective check (`OBJECTIVE-CHECK.txt`)**: in-process `plan_audit.check_block` over `PLAN.json` (130 groups, 130 objective entries: rank 1 65, rank 2 65; 42 rank-1-after-rank-2 edges backed by `ADR-R12-032`, `ADR-R12-034`, `ADR-R12-035`) returned **0 refusals**.


## Revision 8 (2026-12-21): Process Flow BETA & overhaul

Owner ruling (2026-12-21): shipped Process Flow schematic view is marked **BETA** immediately; added `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`ADR-R12-037`, design-first, `L`, `after: [R12-SEAM-card-visual, R12-SEAM-card-data]`; 130 -> 131 groups) and sequenced `R12-NZONE-CARD-DOCS` after it.

## Revision 9 (2026-12-21): Process Flow RCA invariants

Owner approved the `v11.0.0` Process Flow shipped-defect RCA (`dev/audit/rca/r11-process-flow-shipped-defect.md`). Folded into `R12-OWNER-PROCESS-FLOW-OVERHAUL`: (a) hydraulic-graph invariants in `tests/plant_cells.py` / `tests/features_surface.py` (zero disconnected active pumps such as `pump_dhw`, zero unintended degree-1 stubs, verified two-tank port wiring); (b) real-Chromium `.pv-svg` geometry gate in `tests/card_browser.mjs` (removing the `<svg>` skip for Process Flow at lines 419/804/1142, bounds/overlap/crossing checks + dark/light desktop/mobile PNG artifacts); (c) fail-on-`v11.0.0` / pass-on-overhaul detector demonstration (`defect-root-cause.md`). Companion policy PR updates `design-review.md` and `fix-review.md` for rendered screenshot verification (awaiting owner approval before merge).

## Revision 10 (2026-12-21): Exhaustive visual verification of all supported setup combinations

Owner ruling (2026-12-21): for `R12-OWNER-PROCESS-FLOW-OVERHAUL`, every supported setup combination enumerated by `tests/plant_cells.py` / `enumerate.py d12-installs` must be (a) automatically verified in real Chromium (`tests/card_browser.mjs`) for closed-circuit hydraulics, `viewBox` bounds, zero text/rim/pipe overlaps, and minimal crossings, and (b) visually verified for correctness and neatness via rendered Chromium PNGs / contact-sheet galleries covering every distinct supported setup combination (light/dark, desktop/mobile), inspected in both `design-review` and `fix-review` (attached under `evidence/`) before `approve` / `merge`.

## Revision 11 (2026-12-22): post-baseline replan over the round-12 register

Inputs: the judge's round-12 register at baseline `3b7bae2f98` (161 survivors after 8 planted-defect hits are stripped: 1 critical, 28 high, 76 medium, 56 low; 144 bug, 17 hygiene; 46 classes), the live roster on `handoff/audit-r12-roster` at `cb35fa51d0` (131 groups), the owner's convergence mandate of 2026-12-22 (backbone M1, M2, M3, stretch M4; A6 hot-file serialization; no feature freeze; A3 excluded) and the approved designs nzone-physics-r2 `b41ce49608a7`, seam-actuation-release-r2 `b756ba1997a4`, seam-inputs-freshness-r3 `9cbd4e89a769`, seam-solver-objective `a89032dab0da`, seam-test-gates `fc1903ca90cc`, design-review-readiness-r3 `4f281710fdc6` and process-flow-overhaul-r3 `5c0b8f785f46`. Findings are cited by id, class and seam only; `REGISTER-r12.json` carries ids, severity, class and stop rule, no finding text.

Files added: `REGISTER-r12.json` (intake verdicts followed by the 161 survivors, the `--register` input), `r11/wave-r12-groups.json` (the revision-11 roster, applied to the live roster by the orchestrator at P4 after plan review and owner approval), `PROJECTION.json` (written by `objective-check --write`), `PROJECTION-r11.json` (`replan.py`, coordinator cap 3).

### Triage (step 3)

Every one of the 161 survivors is **keep**, routed to the group owning its seam; none is deferred or refused. 36 `R12-RESERVE-*` placeholders are closed unused (`refuse` rows in `PLAN.json` triage: every survivor has a seam group). Groups already done (`R12-SEAM-card-visual`, `R12-SEAM-learners-sysid`, `R12-SEAM-dead-state`) or holding an open pull request (`R12-SEAM-inputs-guards` #4811, `R12-SEAM-kernel-time` #4808, `R12-SEAM-money-tariff` #4809, `R12-SEAM-test-gates` #4817) take no carry: their findings go to a follow-on group with an `after` edge, so no open diff changes under review. `R12-OWNER-PROCESS-FLOW-OVERHAUL` keeps the three D4 Process-view findings PR 2 already carries; the Process Flow PR 3 owner adjustments (tank size scaled by configured volume; an offline house circulation pump drawn always on; the BETA badge kept) ride the same group.

**Superseded by revisions 13 and 14** (group count). Roster: 131 groups less 36 reserves plus 11 new = **106 groups** (101 open, 5 done); 21 existing groups take carries.

| group | new/carry | seam | size | findings (round-12 register) |
|---|---|---|---|---|
| R12-EVAL-REGRET-INSTALLS | carry | entity and service surface | L | D0-s3-04 (m, N-inverted-aggregate) |
| R12-EVAL-RULE-YIELD | carry | governance instruments | M | D14-s2-04 (l, N-vocabulary-drift) |
| R12-GOV-supply-chain | carry | governance instruments | S | D10-s1-05 (l, I5), D10-s3-01 (l, I3) |
| R12-INSTR-CLASS-BARRIERS | new | governance instruments | M | D14-s2-01 (h, N-silent-zero), D17-s1-06 (h, N-structure-blind), D14-s2-03 (m, N-move-stale-path), D16-s1-05 (m, I4), D1-s1-77 (l, N-instrument-locator), D14-s2-02 (l, I3) |
| R12-MOVE-M1-INPUT-BOUNDARY | new | input boundary | L | D1-s2-10 (l, P1), D1-s2-79 (l, P7), D1-s3-05 (l, P1), D1-s3-08 (l, P1), D1-s3-77 (l, P1), D1-s3-83 (l, P1), D1-s3-84 (l, P1), D7-s3-05 (l, P2) |
| R12-MOVE-M2-SOLVE-PIPELINE | new | cycle | XL | D16-s2-01 (h, N-stale-step-actuation), D3-s1-02 (h, I1), D9-s2-01 (l, N-unbounded-retention) |
| R12-MOVE-M3-DUPLICATION | new | shared kernel | M | D7-s3-02 (m, P2), D7-s3-03 (m, P2), D7-s1-07 (l, N-duplicated-rule) |
| R12-MOVE-M4-OPTIONS-SCHEMA | new | config surface | L | D4-s2-01 (h, N-missing-unit-scale), D17-s1-05 (m, P2), D4-s2-05 (l, N-copy-style) |
| R12-OWNER-PROCESS-FLOW-OVERHAUL | carry | card | L | D4-s1-01 (h, P9), D4-s1-02 (h, P9), D4-s3-03 (m, P9) |
| R12-SEAM-actuation-release | carry | actuation | L | D1-s3-73 (h, N-swallowed-failure), D16-s3-05 (h, N-unreleased-hold), D1-s2-08 (m, P1), D1-s3-78 (m, P1), D16-s3-03 (m, N-unreleased-hold), D16-s3-04 (l, N-unreleased-hold) |
| R12-SEAM-actuation-step | carry | actuation | M | D12-s3-03 (m, P2), D16-s1-02 (m, P2), D1-s2-75 (l, N-record-before-send), D1-s3-09 (l, P1), D1-s3-80 (l, N-record-before-send), D16-s1-03 (l, P2), D16-s1-04 (l, N-record-before-send) |
| R12-SEAM-card-visual-F | new | card | S | D4-s1-03 (m, P9), D4-s1-04 (l, P9), D4-s2-07 (l, P1), D4-s3-04 (l, P9) |
| R12-SEAM-climate-state | new | entity and service surface | M | D8-s1-02 (h, P2), D17-s3-04 (m, P2), D8-s1-03 (m, P2), D8-s1-04 (m, P2), D8-s2-01 (m, N-name-sort), D10-s1-07 (l, N-entity-metadata), D8-s1-05 (l, P2), D8-s1-06 (l, P2) |
| R12-SEAM-config-validation | carry | config surface | M | D17-s2-02 (h, P2), D10-s1-03 (m, P2), D17-s1-04 (m, P2), D4-s2-02 (m, P2), D4-s2-04 (m, N-copy-style), D12-s3-05 (l, P2) |
| R12-SEAM-cycle | carry | cycle | M | D1-s1-02 (m, N-shared-config), D1-s1-01 (l, N-shared-config), D7-s2-07 (l, N-order-coupling) |
| R12-SEAM-cycle-lifecycle | new | cycle | L | D1-s1-71 (c, N-untracked-task), D1-s1-03 (h, N-restore-race), D14-s1-01 (h, N-registry-leak), D1-s1-05 (m, N-untracked-task), D1-s1-06 (m, N-order-coupling), D1-s1-73 (m, N-shared-config), D1-s1-74 (m, P2), D1-s3-04 (m, P2), D1-s3-71 (m, N-reap-lock), D1-s3-76 (m, P2), D14-s3-03 (m, N-restore-race), D9-s2-02 (m, N-unbounded-retention), D1-s1-04 (l, N-order-coupling), D14-s1-02 (l, N-restore-race), D14-s1-03 (l, N-unbudgeted-background), D9-s2-03 (l, N-unbounded-retention) |
| R12-SEAM-entry-config | carry | input boundary | M | D17-s3-01 (h, P2), D12-s2-02 (m, P2), D10-s1-01 (l, N-entry-data-placement), D10-s1-02 (l, N-entry-data-placement), D10-s1-04 (l, N-entry-data-placement) |
| R12-SEAM-inputs-freshness | carry | input boundary | L | D1-s2-03 (m, P2), D1-s2-04 (m, N-no-expiry), D1-s2-77 (m, N-no-expiry), D1-s2-78 (m, P2), D1-s2-11 (l, P2) |
| R12-SEAM-learners-admission | carry | learners | M | D2-s2-02 (h, N-confounded-learner), D7-s2-03 (h, N-confounded-learner), D14-s3-11 (m, N-partial-window-extrapolation), D17-s1-02 (m, N-confounded-learner), D2-s3-03 (m, P2), D2-s3-04 (m, P2), D7-s2-02 (m, N-confounded-learner), D7-s2-04 (m, N-confounded-learner), D7-s2-05 (m, N-confounded-learner) |
| R12-SEAM-learners-sysid-F | new | learners | M | D2-s3-05 (m, N-confounded-learner), D3-s1-03 (m, P5), D7-s2-01 (l, P5) |
| R12-SEAM-money-scenario-hybrid | carry | money | M | D17-s2-01 (h, P8), D1-s3-75 (m, P1), D12-s1-03 (m, N-missing-unit-scale), D7-s3-06 (l, N-structure-blind) |
| R12-SEAM-money-tariff-F | new | money | M | D17-s1-01 (h, P2), D1-s3-06 (m, P1), D1-s3-74 (m, P1) |
| R12-SEAM-plant-shape | carry | plant model | M | D2-s1-02 (h, P2), D2-s2-03 (h, P2), D2-s2-04 (h, P2), D2-s1-03 (m, N-wrong-law), D17-s1-03 (l, P2), D2-s1-04 (l, P2) |
| R12-SEAM-services-repairs | carry | entity and service surface | M | D17-s3-02 (h, P2), D10-s2-02 (m, N-shared-config), D17-s3-03 (m, P2), D17-s3-05 (m, P2), D1-s3-79 (l, N-log-flood) |
| R12-SEAM-solver-dhw-legs | carry | solver | M | D9-s1-01 (h, N-solve-recompute), D12-s3-04 (m, P3), D2-s2-05 (m, N-wrong-law), D9-s1-02 (l, N-solve-recompute) |
| R12-SEAM-solver-objective | carry | solver | L | D0-s3-02 (m, P3), D7-s2-06 (m, N-order-coupling), D0-s1-02 (l, P4), D0-s1-03 (l, P4), D2-s3-06 (l, N-wrong-law) |
| R12-SEAM-store | carry | persisted store | M | D1-s2-71 (h, N-future-instant), D1-s2-73 (h, P1), D1-s2-72 (m, N-future-instant), D1-s2-74 (m, N-restore-race), D7-s3-04 (m, P1) |
| R12-SEAM-structure-counters | carry | test suite | L | D7-s1-02 (h, N-structure-blind), D7-s1-04 (m, N-structure-blind), D10-s3-02 (l, N-structure-blind), D7-s1-01 (l, N-structure-blind), D7-s1-03 (l, N-structure-blind), D7-s1-05 (l, N-structure-blind), D7-s1-06 (l, N-structure-blind) |
| R12-SEAM-test-barriers | carry | test suite | L | D3-s1-01 (h, P1), D3-s3-02 (m, I1), D3-s3-03 (m, I1), D3-s3-04 (m, I1), D3-s3-05 (m, I1), D9-s3-03 (m, I1) |
| R12-SEAM-test-gates-F | new | test suite | L | D3-s2-01 (h, I1), D3-s1-04 (m, I2), D3-s3-01 (m, I1), D9-s3-02 (m, I1), D9-s3-04 (m, I1), D9-s3-05 (m, I1), D9-s3-06 (m, I1), D9-s3-07 (m, I1), D9-s3-08 (m, I1) |
| R12-TEXT-comments-production | carry | outside the package | M | D14-s1-05 (l, N-comment-style) |
| R12-TEXT-product-strings | carry | entity and service surface | L | D4-s2-03 (m, I5), D4-s2-06 (m, P8), D10-s2-01 (l, N-untranslated-splice), D14-s1-04 (l, N-copy-style) |

### Critical and high routing

| finding | sev | class | group |
|---|---|---|---|
| D1-s1-71 | critical | N-untracked-task | R12-SEAM-cycle-lifecycle |
| D1-s1-03 | high | N-restore-race | R12-SEAM-cycle-lifecycle |
| D1-s2-71 | high | N-future-instant | R12-SEAM-store |
| D1-s2-73 | high | P1 | R12-SEAM-store |
| D1-s3-73 | high | N-swallowed-failure | R12-SEAM-actuation-release |
| D14-s1-01 | high | N-registry-leak | R12-SEAM-cycle-lifecycle |
| D14-s2-01 | high | N-silent-zero | R12-INSTR-CLASS-BARRIERS |
| D16-s2-01 | high | N-stale-step-actuation | R12-MOVE-M2-SOLVE-PIPELINE |
| D16-s3-05 | high | N-unreleased-hold | R12-SEAM-actuation-release |
| D17-s1-01 | high | P2 | R12-SEAM-money-tariff-F |
| D17-s1-06 | high | N-structure-blind | R12-INSTR-CLASS-BARRIERS |
| D17-s2-01 | high | P8 | R12-SEAM-money-scenario-hybrid |
| D17-s2-02 | high | P2 | R12-SEAM-config-validation |
| D17-s3-01 | high | P2 | R12-SEAM-entry-config |
| D17-s3-02 | high | P2 | R12-SEAM-services-repairs |
| D2-s1-02 | high | P2 | R12-SEAM-plant-shape |
| D2-s2-02 | high | N-confounded-learner | R12-SEAM-learners-admission |
| D2-s2-03 | high | P2 | R12-SEAM-plant-shape |
| D2-s2-04 | high | P2 | R12-SEAM-plant-shape |
| D3-s1-01 | high | P1 | R12-SEAM-test-barriers |
| D3-s1-02 | high | I1 | R12-MOVE-M2-SOLVE-PIPELINE |
| D3-s2-01 | high | I1 | R12-SEAM-test-gates-F |
| D4-s1-01 | high | P9 | R12-OWNER-PROCESS-FLOW-OVERHAUL |
| D4-s1-02 | high | P9 | R12-OWNER-PROCESS-FLOW-OVERHAUL |
| D4-s2-01 | high | N-missing-unit-scale | R12-MOVE-M4-OPTIONS-SCHEMA |
| D7-s1-02 | high | N-structure-blind | R12-SEAM-structure-counters |
| D7-s2-03 | high | N-confounded-learner | R12-SEAM-learners-admission |
| D8-s1-02 | high | P2 | R12-SEAM-climate-state |
| D9-s1-01 | high | N-solve-recompute | R12-SEAM-solver-dhw-legs |

### New groups

| group | seam | size | design | why a new group |
|---|---|---|---|---|
| R12-SEAM-cycle-lifecycle | cycle | L | owed (ADR-R12-038 fixes the ordering contract) | the critical finding and 15 lifecycle findings share one root no open group owns |
| R12-INSTR-CLASS-BARRIERS | governance instruments | M | ADR-R12-039 is its shape | barrier group for the four owed classes |
| R12-MOVE-M1-INPUT-BOUNDARY | input boundary | L | owed | backbone M1; predecessors hold open PRs |
| R12-MOVE-M2-SOLVE-PIPELINE | cycle | XL | owed | backbone M2 |
| R12-MOVE-M3-DUPLICATION | shared kernel | M | ADR-R12-042 is its shape | backbone M3 |
| R12-MOVE-M4-OPTIONS-SCHEMA | config surface | L | owed | stretch M4; falls back to R12-SEAM-config-validation if cut |
| R12-SEAM-climate-state | entity and service surface | M | none | 8 climate-entity findings, no group owns climate.py's published state |
| R12-SEAM-card-visual-F | card | S | none | follow-on to a done group |
| R12-SEAM-learners-sysid-F | learners | M | none | follow-on to a done group |
| R12-SEAM-money-tariff-F | money | M | none | follow-on to an open PR |
| R12-SEAM-test-gates-F | test suite | L | inside seam-test-gates `fc1903ca90cc` | follow-on to an open PR |

Design-first (L/XL with no approved design): R12-SEAM-cycle-lifecycle, R12-MOVE-M1-INPUT-BOUNDARY, R12-MOVE-M2-SOLVE-PIPELINE, R12-MOVE-M4-OPTIONS-SCHEMA. Carries into groups with an approved design (`R12-SEAM-solver-objective`, `R12-SEAM-actuation-release`, `R12-SEAM-inputs-freshness`) owe a design addendum reviewed by `design-review.md` before the fixer, where a carried finding falls outside the approved note.

### Barriers and why-missed notes

Owed barriers (no barrier, no RCA), all in `R12-INSTR-CLASS-BARRIERS`, landing before its member groups so each member merge ratchets the held count down: N-order-coupling (4: D1-s1-04, D1-s1-06, D7-s2-06, D7-s2-07), N-restore-race (4: D1-s1-03, D1-s2-74, D14-s1-02, D14-s3-03), N-record-before-send (3: D1-s2-75, D1-s3-80, D16-s1-04; the class enters `bugclasses.json` in this group, so the objective block keys only the three classes `bugclasses.json` holds at main), N-unbudgeted-background (1: D14-s1-03). The group first makes every enumerator fail closed (D14-s2-01, D14-s2-03, D1-s1-77, D14-s2-02), since a barrier on an enumerator that reads 0 on a failed import holds nothing.

Why-missed, barriered classes with new instances (each recorded on the member group's carry; the class sweep is the fitness function):

- **P2 (37)**: the barrier enumerates guard predicates repeated in a module; the round-12 instances are cross-module (config flow against services, thermal model against coordinator) and topology-conditional (no-DHW, single-zone), which the per-module sweep does not read. Countermeasure in plan: M3 owns the cross-module copies; R12-SEAM-climate-state and R12-SEAM-plant-shape carry the topology-conditional ones with `tests/plant_cells.py` cells.
- **P1 (16)**: the barrier is per-site finite guards; each new reader re-implemented it. Countermeasure: M1, one codec per raw shape.
- **I1 (14)**: the mutation gate credits pins its scripts never run (typing ruler, cycle lane) and the stress lane gates only the kernel. Carried to R12-SEAM-test-gates-F and R12-SEAM-test-barriers.
- **N-structure-blind (9)**: counters in `tests/structure.py` and `tools/audit/archscore/metrics/` miss spellings (alias, callback, reflective). Carried to R12-SEAM-structure-counters; no scorer weight or calibration is edited (step 6).

### Hot-file order (A6, step 8)

Serialized, one active fixer per file, queue order main-red, critical path and critical/high, production, machinery:

- **Superseded by revision 13** ("Hot-file order"). `coordinator.py` (20 open holders): R12-SEAM-cycle-lifecycle (critical) > R12-SEAM-actuation-release > R12-SEAM-actuation-step > R12-SEAM-learners-admission > R12-SEAM-entry-config > R12-SEAM-money-tariff (open PR) > R12-SEAM-plant-laws > R12-SEAM-money-settlement > R12-SEAM-cycle > R12-SEAM-modes > R12-SEAM-inputs-freshness > R12-MOVE-M2-SOLVE-PIPELINE > R12-NZONE-LEARNER > R12-SEAM-entity-metadata > R12-SEAM-services-repairs > R12-SEAM-actuation-lifecycle > R12-MOVE-M3-DUPLICATION > R12-NZONE-CYCLE-SURFACE > R12-SEAM-learners-dhw > R12-TEXT-comments-production. (`R12-TEXT-comments-tooling` lists `tests/entities.py` only in `hot_files`, so it is excluded; `R12-MOVE-M3-DUPLICATION` precedes `R12-NZONE-CYCLE-SURFACE` under the A6 lock without an explicit `after` edge.) The projection starts R12-SEAM-cycle-lifecycle after the barrier group and its design; the order above is the dispatch order, and the orchestrator records a deviation if the projection's start order is taken instead.
- `tests/entities.py` (9): R12-SEAM-test-barriers > R12-SEAM-test-gates (open PR) > R12-SEAM-learners-admission > R12-SEAM-config-flow-input > R12-ARCHSCORE-COUNTERS > R12-SEAM-modes > R12-SEAM-entity-metadata > R12-SEAM-learners-dhw > R12-TEXT-comments-tooling; the owner-ci-fastpath and shard-entities tracks take their mandate slots between merges.
- `tests/structure_budgets.json`: no open group lists it; a group that must re-record it takes the A6 lock.
- `bus.sh` (5): R12-DESIGN-REVIEW-READINESS > R12-GOV-metrics > R12-GOV-selftest-seat > R12-GOV-ci-hazards > R12-INSTR-OWED-LINES.

Edges added: R12-NZONE-CYCLE-SURFACE after R12-SEAM-actuation-release (approved nzone-physics-r2) and after R12-MOVE-M2-SOLVE-PIPELINE; R12-SEAM-actuation-step after R12-INSTR-CLASS-BARRIERS; each new group's edges are in the table above and in the roster.

### Critical path and time (step 8)

**Superseded by revision 13**: every figure in this section is revision 11's.

`replan.py --coordinator-cap 3 --start 2026-12-23T00:00:00Z` (`PROJECTION-r11.json`): critical path **297.91 h**, wall **313.47 h**, closure **2027-01-05T01:28Z**, 81 batches, 20 stamps; chain R12-SEAM-kernel-time > R12-SEAM-store > R12-NZONE-SCHEMA > R12-NZONE-PHYSICS > R12-NZONE-SOLVER > R12-NZONE-CYCLE-SURFACE > R12-NZONE-CARD-DOCS > R12-TEXT-product-strings > R12-CLASS-CLOSE-GOV (depth 9, unchanged from revision 7), binding link R12-SEAM-entity-metadata into R12-NZONE-CYCLE-SURFACE, slack 13.55 h. The objective check's projection A, at its own pinned caps, reads critical path 297.91 h, wall 408.5 h, closure 2027-01-09T00:30Z, floor cost 0.0 h. Against revision 7's 306.98 h the path is 9 h shorter; the round's wall grows with 55 more findings routed.

### The programme target (step 6) — does not fit; options

**Superseded by revision 13**: the counts for M1, M2, M3, M4 and M5 below had no prototype behind them, or not the one named.

Fork vector at `3b7bae2f98` (`vector.py`, all 17 `SCORE_METRICS`): `duplication_copies` 9, `shared_inplace_writes` 1, `coord_footprint` 2515, `coordinator_multiassigned_attrs` 99, `params_over_10` 8, `private_cross_module` 7, `literal_clone_copies` 107, `card_clone_copies` 100; `hub_solve_writes`, `untyped_payload_keys`, `coordinator_private_reach`, `family_splits` read 0; plus the 5 floor-weight metrics (weight 1.0 each) `card_dead_definitions`, `dead_members`, `import_cycle_modules`, `layer_violations`, `public_unused`. Summed weight 44.18 (44.1841 across all 17 metrics).

Predicted end-to-end (frozen weights, `score.delta`): M3 `duplication_copies` 9 to 2 (+15.51), R12-SEAM-cycle-lifecycle plus R12-SEAM-cycle `shared_inplace_writes` 1 to 0 (+5.44), M2 `coord_footprint` 2515 to 1900 (+0.40) and `coordinator_multiassigned_attrs` 99 to 70 (+0.49), M1/M2 `params_over_10` 8 to 5 (+0.59), M1 `private_cross_module` 7 to 4 (+0.68), M3/M4 `literal_clone_copies` 107 to 85 (+0.33): **dS +23.44, admissible**. It **fails the spread rule**: `duplication_copies` supplies 66% (cap 40%). Without M3 the plan reads +7.93. The heavy-weight metrics that would spread the gain (`hub_solve_writes`, `untyped_payload_keys`, `family_splits`) already read 0, so no honest move raises their share; the floor-weight metrics move by fractions of a point.

Options for the owner (the plan shrinks neither the findings nor the target): (a) accept +23.44 with the spread condition recorded as unmet at this fork; (b) pull M5 (`card.js` split, `card_clone_copies` 100, `card_rule_copies` 67) from the round-13 staging into round 12 (`score.term(1.0, 100, 60) = +0.73`, `100->50 = +0.99`, `100->20 = +2.27`, `100->0 = +6.66`), which cannot bring `duplication_copies` under 40% even at `100->0` (`15.51 / 30.10 = 51.5%`); (c) record that the spread rule cannot be met at a fork where four of five class-weighted metrics read 0, as a round-end proposal (proposal-triage.md), never a scorer edit. Holdouts (step 7) are the first five fitness functions per move: structure budgets, gate-only tripwires, the behaviour inventory, mutation kill rate, change coupling.

### Risks (step 9)

- R12-MOVE-M2-SOLVE-PIPELINE is XL on the most contended file; a redesign there delays R12-NZONE-CYCLE-SURFACE (critical chain). Check: design review before any coordinator holder after R12-SEAM-inputs-freshness.
- Score reading better than code: M3 is where dS concentrates; `fix-review.md` step 14 reviews each `duplication_copies` drop for a deleted rule or a rename. Check: the sweep of each moved fact's readers.
- Approved designs carrying new findings (solver-objective, actuation-release, inputs-freshness) may need addenda; a missing addendum is a design-review refusal, not a fixer judgement.

### Objective check (step 10)

`plan_audit.py objective-check --ref <plan on main> --plan dev/audit/rounds/round12/plan/PLAN.json --register dev/audit/rounds/round12/plan/REGISTER-r12.json`, run on a local commit of this directory over origin/main (round-11 `OBJECTIVE.json` and round-12 `EVALUATION.json` are now on main): **OBJECTIVE PASS**, 101 planned groups ranked, rank-1 groups waiting on rank-2 `R12-NZONE-CONFIG-FLOW` and `R12-NZONE-SCHEMA` backed by ADR-R12-043. Output in `OBJECTIVE-CHECK.txt`.

### Open questions for the owner

1. The target's spread rule cannot hold at this fork (option a, b or c above).
2. Stretch M4: keep as a group (current plan) or fold its three findings into R12-SEAM-config-validation now.
3. N-record-before-send enters `bugclasses.json` in R12-INSTR-CLASS-BARRIERS; confirm the barrier group is the place for that class definition rather than a governance PR.

### Owner rulings on the revision-11 questions (2026-12-22)

1. (The dS totals, hours and group counts in items 1 and 4 are superseded by revisions 13 and 14; the rulings stand.) Target spread rule: option (c). A round-end proposal (`proposal-triage.md`) to re-weight the scored metrics; the plan keeps dS +23.44 with the spread condition recorded as unmet, edits no weight; M5 is ruled in item 4.
2. R12-MOVE-M4-OPTIONS-SCHEMA stays its own group.
3. N-record-before-send's `bugclasses.json` entry lands in R12-INSTR-CLASS-BARRIERS, beside its enumerator and `class_ratchet.json` row: one pull request carries the definition and its enforcement, under the owner's code-owner review it needs either way.
4. M5 (`card.js` repeated blocks and rules, ADR-R12-044) moves into round 12 as R12-MOVE-M5-CARD-SPLIT (owner ruling: only if it brings convergence sooner). Projection with and without it (`replan.py`, cap 3, start 2026-12-23): round closure 2027-01-05T01:28Z in both, critical path 297.91 h in both (before Revision 12's barrier edge on `R12-SEAM-store`, which raises it to 308.1 h); M5 finishes about 2026-12-26 instead of in round 13. Group count 107 (102 open). Predicted dS +24.17, spread still unmet.

## Revision 12 (2026-12-22): plan-review revise fixes (B1–B4, N1–N6) and D5 delta-judge fold-in

Addresses the plan review of Revision 11 (`f42221d6886d0c22e47adfa42a37e936d600b0aa`) on top of the owner rulings and M5 commit (`9eac5ad3edc4777ff9e4fe418cc660524ebaad47`). All owner rulings recorded above are preserved unchanged (Q1 option (c), Q2 keep M4, Q3 `N-record-before-send` in `R12-INSTR-CLASS-BARRIERS`, M5 pulled into Round 12 as `R12-MOVE-M5-CARD-SPLIT` / `ADR-R12-044`).

### B1 — Barrier ordering and `objective.groups`

Added `after: "R12-INSTR-CLASS-BARRIERS"` (in both `r11/wave-r12-groups.json` and `PLAN.json["groups"]`) and the owed class in `PLAN.json["objective"]["groups"][g]["classes"]` for:

- `R12-SEAM-store`: `N-restore-race` (`D1-s2-74`, medium)
- `R12-SEAM-solver-objective`: `N-order-coupling` (`D7-s2-06`, medium)
- `R12-SEAM-cycle`: `N-order-coupling` (`D7-s2-07`, low)

`ADR-R12-039` is updated to list all five member groups waiting on `R12-INSTR-CLASS-BARRIERS`. `replan.py` and `objective-check` confirm 0 cycles.

### B2 — Briefs on all 12 new groups

All 12 new groups (the 11 Revision 11 groups plus `R12-MOVE-M5-CARD-SPLIT`, populated in `9eac5ad3ed`) carry non-empty `brief` strings in `r11/wave-r12-groups.json`. `brief_lint.mjs` reports 0 shape errors on the 12 new groups (only pre-existing baseline-skew errors remain; see check summary).

### B3 — Reconciliation of `PLAN.json["moves"]`, `ADRS.md`, and `PLAN.md`

**Superseded by revision 13** ("Predicted dS").

Every entry in `PLAN.json["moves"]` now carries a numeric `dS` (no stale `null` or `"pending-baseline"` prose), zero-at-fork metrics (`untyped_payload_keys`, `hub_solve_writes`, `coordinator_private_reach`, `family_splits`) are marked `"0-at-fork"` instead of claiming drops, and `PLAN.json["moves"]`, `ADR-R12-038`, `ADR-R12-040`, `ADR-R12-041`, `ADR-R12-044`, and `PLAN.md` agree verbatim (including `architect_note` text on M1 and M2):

| group | ADR | active scored terms at fork `3b7bae2f98` | predicted `dS` |
|---|---|---|---|
| `R12-MOVE-M1-INPUT-BOUNDARY` | `ADR-R12-040` | `private_cross_module` 7→4 (+0.68), `params_over_10` 8→6 (+0.36, joint with M2) | **+1.04** |
| `R12-MOVE-M2-SOLVE-PIPELINE` | `ADR-R12-041` | `coord_footprint` 2515→1900 (+0.40), `coordinator_multiassigned_attrs` 99→70 (+0.49), `params_over_10` 6→5 (+0.22, joint with M1) | **+1.12** |
| `R12-MOVE-M3-DUPLICATION` | `ADR-R12-042` | `duplication_copies` 9→2 (+15.51), `literal_clone_copies` 107→95 (+0.17, joint with M4) | **+15.68** |
| `R12-MOVE-M4-OPTIONS-SCHEMA` | `ADR-R12-043` | `literal_clone_copies` 95→85 (+0.16, joint with M3) | **+0.16** |
| `R12-MOVE-M5-CARD-SPLIT` | `ADR-R12-044` | `card_clone_copies` 100→60 (+0.73; `card_rule_copies` unweighted) | **+0.73** |
| `R12-SEAM-cycle` | `ADR-R12-007` / `ADR-R12-038` | `shared_inplace_writes` 1→0 (+5.44, `D7-s2-07`) | **+5.44** |
| `R12-SEAM-cycle-lifecycle` | `ADR-R12-038` | ordering/lifecycle fix (no separate `dS`; `shared_inplace_writes` attributed to `R12-SEAM-cycle`) | **0.00** |
| **Total (sum of 34 moves)** | — | admissible; fails 40% spread rule (`duplication_copies` 15.51 / 24.17 = 64.2%; option (c) ruled) | **+24.17** |

### B4 — D5 delta-judge fold-in (23 unique survivors: 21 live, 2 baseline-only)

Verified directly against `origin/main` at `c902924d13` (`v11.0.4`) and `962631f3ec` (`#4833`):

- **`D5-s3-04`** (critical, `N-missing-unit-scale`, `const.py:234` `FLOW_UNIT_TO_KG_S['m³/h']`): **baseline-only** plant (`origin/main` already has `WATER_KG_PER_L * 1000.0 / 3600.0`). Disposed as `baseline-only` (no critical code-fix group); any still-live adjacent comment edits ride `R12-TEXT-comments-production`.
- **`D5-s3-06`** (high, `N-wrong-law`, `dhw_charges.py:67` `SHORTFALL_K` check): **baseline-only** plant (`origin/main` already has `< held - SHORTFALL_K`). Disposed as `baseline-only` (no high code-fix group).
- **`D5-s3-09`** (low, `P1`, `flow_lift.py:195,283` `ChargeOffset.restore`, `CouplingShare.restore`): **live on `origin/main`** (slices `[-CHARGE_OFFSET_WINDOW:]` before validating finiteness/bounds and leaves stale `self.samples` on refusal). Routed to **`R12-SEAM-store`** alongside `D7-s3-04` (`CL-16`).
- **20 D5 `hygiene` survivors** routed to existing groups:
  - `R12-TEXT-docs-setup` (3): `D5-s1-03`, `D5-s1-04`, `D5-s1-07`
  - `R12-TEXT-docs-mechanics` (5): `D5-s1-01`, `D5-s1-02`, `D5-s1-05`, `D5-s1-06`, `D5-s1-08`
  - `R12-TEXT-comments-production` (11): `D5-s2-02`, `D5-s2-06`, `D5-s2-07`, `D5-s2-08`, `D5-s2-10`, `D5-s2-11`, `D5-s2-12`, `D5-s3-03`, `D5-s3-05`, `D5-s3-07`, `D5-s3-10` (+ still-live comment edits from `D5-s3-04`)
  - `R12-TEXT-product-strings` (1): `D5-s2-04`

`REGISTER-r12.json` now holds **886** id-only entries (702 pre + 161 R12 + 23 D5: 21 live, 2 `baseline-only`). `D5-s2-09` (refuted under whitespace-delimited C5 word count), `D5-s2-01/03/05` (intra-D5 duplicates), and `D5-s3-01/02/08` (cross-dimension duplicates) are excluded.

### Non-blocking cleanups (N1–N6) and `origin/main` status

- **N1**: `coordinator.py` open holders corrected to **20** (dropped `R12-TEXT-comments-tooling`, which lists `tests/entities.py` only in `hot_files`).
- **N2**: M5 option (b) `card_clone_copies` figures corrected to `score.term(1.0, 100, 0) = +6.66` (`100->20 = +2.27`, `100->50 = +0.99`, `100->60 = +0.73`); even `100->0` leaves `duplication_copies` at `51.5% > 40%`.
- **N3**: Fork vector now prints all 17 `SCORE_METRICS` including the 5 floor-weight metrics (total weight **44.18**).
- **N4**: Recent `origin/main` merges recorded: `#4828` merged at `8f5c0ca133` (`v11.0.4`, `c902924d13`; PR 2 of `R12-OWNER-PROCESS-FLOW-OVERHAUL` CSS/contrast fixes; PR 3 remains), `#4829` merged at `1370c1d8bc` (`R12-INSTR-OWED-LINES`), and `#4833` merged at `962631f3ec` (`fix/r12-owner-replay-flake`).
- **N5**: Negative floor-cost delay in `PROJECTION.json` (`-5.9 h` on `R12-SEAM-money-tariff-F` in Revision 12, shifted from `R12-SEAM-card-visual-F` in Revision 11) is a slot-contention shift between A and B; `floor_cost.critical_path_hours` is `0.0 h` and `floor_cost.wall_hours` is `0.0 h`.
- **N6**: `R12-MOVE-M3-DUPLICATION` precedes `R12-NZONE-CYCLE-SURFACE` in the A6 `coordinator.py` list without an explicit `after` edge; safe under the A6 lock.

### Refreshed projections and objective check (Revision 12)

**Superseded by revision 13** ("Time").

- **`replan.py` (`PROJECTION-r11.json`, cap 3, start `2026-12-23T00:00:00Z`)**: closure **`2027-01-05T01:28:00Z`** (unchanged), wall **`313.47 h`** (unchanged), CI **`12037.5 min`**, **86** batches, **21** stamps, critical path **`308.1 h`** (+10.19 h from Revision 11's `297.91 h` after adding `R12-INSTR-CLASS-BARRIERS` ahead of `R12-SEAM-store`), slack **`3.37 h`**, binding chain `R12-SEAM-entity-metadata -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`.
- **`plan_audit.py objective-check --write` (`PROJECTION.json`, `OBJECTIVE-CHECK.txt`, tested on a local commit over `origin/main @ 962631f3ec`)**: **`OBJECTIVE PASS`**, projection A critical path **308.1 h**, wall **408.5 h**, closure **`2027-01-09T00:30:00Z`**, lead time p50/p90 **102.7/340.35 h**, floor cost **0.0 h** (dropped 22).

## Revision 13 (2026-12-23): the seven blocking items of the review at 56aaa3b951

This answers `Plan review: revise 56aaa3b951` (`probe/plan-r12-56aaa3b9` at f8488390f9). Origin was read against
main c2f41ca8ac. The roster is `r11/wave-r12-groups.json`: 113 groups, 102 open, 11 done. Six are
new: R12-INSTR-UNTRACKED-TASK, R12-FINDERS-LATE and four follow-ons.

### Item 1. Delivery state

**Updated by revision 14.**

`resume` is set from origin for every group below. Group names drop `R12-`.

**Merged, now done:** 0018-TRIM-DEFINITIONS #4826; DESIGN-REVIEW-READINESS #4822, #4824; EVAL-CONVERGENCE-FIELDS #4836; INSTR-OWED-LINES #4829; INSTR-PREPR-SIMPLIFY #4825; SEAM-test-gates #4817. Process Flow pull requests 1 and 2 (#4821, #4828) are merged; pull request 3 remains.

**The rule for carries of a built group.** They join when the head needs a fixer before it can open
(it conflicts with main, or a refresh is running) or when the group waits on an unmerged group anyway. They go to a
follow-on when the head merges clean or its pull request is open, so a reviewable diff never grows.
Most of the built heads predate the round-12 register.

| group | state | where | round-12 carries |
|---|---|---|---|
| CI-STRESS-SCOPE | open | #4850 (draft), 65fedb677d | - |
| INSTR-CLASS-BARRIERS | open | #4839 (draft), 992ff1e995 | - |
| INSTR-REF-PRIVACY-ATTRIB | open | #4834 (draft), 42d95295b4 | - |
| RATCHET-LOCAL-ROWS | open | #4849 (draft), d064bb503b | - |
| SEAM-blueprints | open | #4847 (draft), b49ec7e46e | - |
| SEAM-entity-metadata | open | #4851, 2fbfddc8b9 | - |
| SEAM-inputs-guards | open | #4811, 0bcedc3920 | - |
| SEAM-kernel-time | open | #4808, 00390b6dae | - |
| SEAM-learners-admission | open | #4843 (draft), 8f4b36f271 | follow-on: R12-SEAM-learners-admission-F |
| SEAM-learners-dhw | open | #4845 (draft), 9a8f81897d | - |
| SEAM-money-scenario-hybrid | open | #4842 (draft), d78ba59519 | follow-on: R12-SEAM-money-scenario-hybrid-F |
| SEAM-money-tariff | open | #4809, 097cb2dfce | - |
| SEAM-plant-laws | design | `design/R12-SEAM-plant-laws` f5c324a327, `revise` | - |
| OWNER-PROCESS-FLOW-OVERHAUL | building | claim/q12/fix-r12-owner-process-flow-overhaul-p3-c1 | stay: pull request 3 |
| SEAM-solver-objective | building | claim/q12/fix-r12-seam-solver-objective-c1 | stay: approved design a89032dab0, first build running |
| ARCHSCORE-COUNTERS | built | `handoff/r12-archscore-counters-r2` f560a2d129, merges clean | - |
| CLASS-R11-RESIDUE | built | `handoff/r12-class-r11-residue` 248b722325, merges clean | - |
| D6-UNIT-ROWS | built | `handoff/r12-d6-unit-rows` 90b7607d2c, merges clean | - |
| EVAL-CLOUD-TRANSCRIPTS | built | `handoff/r12-eval-cloud-transcripts` 346cf7c945, merges clean | - |
| EVAL-D12 | built | `handoff/r12-eval-d12` 29fbd4b007, merges clean | - |
| EVAL-D16 | built | `handoff/r12-eval-d16` 14446d22df, merges clean | join: one record line, before it opens |
| EVAL-DX0-READ | built | `handoff/r12-eval-dx0-read` 3e0f1714d5, merges clean | - |
| EVAL-R-WORKFLOWS | built | `handoff/r12-eval-r-workflows` 9ada18ba15, merges clean | - |
| EVAL-REGRET-INSTALLS | built | `handoff/r12-eval-regret-installs` cd15c0da8c, merges clean | follow-on: R12-EVAL-REGRET-INSTALLS-F |
| EVAL-ROUND-METRICS | built | `handoff/r12-eval-round-metrics` 03efb54c71, merges clean | - |
| GOV-identity-exemption | built | `handoff/r12-gov-identity-exemption` 2523c9d491, merges clean | - |
| GOV-merge-integrity | built | `handoff/r12-gov-merge-integrity` 4c25f7eebf, merges clean | - |
| GOV-policy-dedup | built | `handoff/r12-gov-policy-dedup` 6d3bbb1beb, merges conflict | - |
| GOV-record-contracts | built | `handoff/r12-gov-record-contracts` 91948937b7, merges clean | - |
| GOV-supply-chain | built | `handoff/r12-gov-supply-chain` 7cdda14559, merges clean | moved to R12-GOV-ci-hazards, unbuilt at the same seam |
| HARN-D14-GH | built | `handoff/r12-harn-d14-gh` 8930832a1d, merges clean | - |
| HARN-D15-INPUTS | built | `handoff/r12-harn-d15-inputs` 62f5f4dddd, merges clean | - |
| HARN-D2-M5 | built | `handoff/r12-harn-d2-m5` a3eadba0e6, merges clean | - |
| HARN-D6-M2 | built | `handoff/r12-harn-d6-m2` 5d6a13a1c9, merges clean | - |
| OBJECTIVE-THRESHOLDS | built | `handoff/r12-objective-thresholds` 1b5f7b0415, merges clean | - |
| SEAM-actuation-release | built | `handoff/r12-seam-actuation-release` 5dc17b4524, merges conflict, refresh running | join: conflicts, refresh running |
| SEAM-cycle | built | `handoff/r12-seam-cycle` 72719b2e17, merges clean | join: the group waits on #4839 in any case; D7-s2-07 is already in the built diff |
| SEAM-entry-config | built | `handoff/r12-seam-entry-config-r2` d45e14d0c0, merges conflict, refresh running | join: conflicts, refresh running |
| SEAM-inputs-freshness | built | `handoff/r12-seam-inputs-freshness` 691d0a8b3f, merges conflict, refresh running | join: the head conflicts with main and its refresh is running |
| SEAM-modes | built | `handoff/r12-seam-modes` 3fee5a2791, merges conflict, refresh running | - |
| SEAM-plant-shape | built | `handoff/r12-seam-plant-shape` d02b4b2208, merges clean | follow-on: R12-SEAM-plant-shape-F |
| SEAM-services-repairs | built | `handoff/r12-seam-services-repairs` 690bb5d00b, merges clean, refresh running | join: refresh running |
| SEAM-structure-counters | built | `handoff/r12-seam-structure-counters-r2` babd894a71, merges conflict, refresh running | join: conflicts, refresh running |
| SEAM-test-barriers | built | `handoff/r12-seam-test-barriers` 390acbc438, merges conflict | join: the head conflicts with main, so it needs a fixer before it can open |
| TRIAGE-FRICTION | built | `handoff/r12-triage-friction` 6d9c9e7151, merges clean | - |

"Built" means a pushed diff not on main; none was reviewed here. That is 12 groups with an open pull request
and 30 built without one.
Follow-ons wait on their parent, and R12-NZONE-PHYSICS and R12-NZONE-LEARNER wait on the plant-shape and
learners-admission follow-ons as they did on the parents. A built group's `files` now include the
production files its diff touches, which adds `coordinator.py` holders that revision 12 missed (R12-SEAM-kernel-time among them).

**R12-SEAM-plant-laws** is back at design: round 1 of its review returned `revise` (`design-verdict/R12-SEAM-plant-laws`
d04809952c). Its files and hot list are widened to what the review found. The space-solve batch and the
inverse floors stay in it. Edges checked: R12-SEAM-solver-dhw-legs, R12-SEAM-actuation-feedback and R12-NZONE-PHYSICS already wait on
it. R12-MOVE-M3-DUPLICATION now does too, because prototype P5 extracts the two laws this design owns.
R12-TEXT-product-strings reaches it through the zone groups. It shares `optimizer.py` and `thermal_model.py`
with R12-SEAM-solver-objective, which is hot-file order and gets no edge.

### Item 2. R12-MOVE-M3-DUPLICATION

Restated from measured prototypes: **`duplication_copies` 9 to 3, not 9 to 2.** The seven pushed patches were re-run one by one on main 7aaeca63f4. All apply; P1 needed the context of one hunk moved, with no changed line different. P1, P2, P3 and P5 remove one copy each, P4 removes two, P6 and P7 remove 12 and 3 repeated literals. Together they read +12.02 (+11.80 and +0.22). **P2 is planned.** No evidence for calling it inadmissible was found: alone on main it moves `duplication_copies` 9 to 8 and raises nothing, as the pushed record says.

`inputs.py`, `optimizer.py`, `tariff.py`, `valve_store.py` and `wood_fuel.py` are in its files. D7-s3-02 and D7-s3-03 stay as
correctness fixes and claim no dS. ADR-R12-042 is rewritten to match.

### Item 3. R12-MOVE-M1-INPUT-BOUNDARY

Its dS is 0 in `PLAN.json`, here and in ADR-R12-040. `layering.measure` lists the seven private crossings at the fork and
`footprint.params_over_10_sites` the eight wide functions; none is in M1's files. M1 stays for its findings.

### Item 4. Predicted dS

| group | counted terms | dS | evidence |
|---|---|---|---|
| MOVE-M3-DUPLICATION | `duplication_copies` 9 to 3 (+11.80), `literal_clone_copies` 107 to 92 (+0.22) | **+12.02** | `prototypes/`, seven patches and `measure.py` |
| SEAM-cycle | `shared_inplace_writes` 1 to 0 (+5.44), `private_cross_module` 7 to 6 (+0.19) | **+5.64** | `handoff/r12-seam-cycle` 72719b2e17 |
| MOVE-M1, M2, M4, M5 | none | 0 | no prototype |
| **Total** | | **+17.66** | floor +22.7, short by 5.04 |

M2 (+0.89 in revision 12, less its share of `params_over_10`), M4 (+0.16) and M5 (+0.73) are design aims. Each design owes a
prototype, and the total is restated when one reads. The spread condition stays unmet: `duplication_copies` alone is
67% of the total against a cap of 40%, which the owner's option (c) already covers. The floor is the open question, in
"For tvofi". The fork's holdout reading is now committed as `holdouts/fork.json`.

### Item 5. Class-close and text edges

- The closures of P8 (#4753) and N-duplicated-rule (#4734, #3787) move to R12-CLASS-CLOSE-GOV. Their last members finish in the text
  groups, which it already waits on, so the move costs no time. Making R12-CLASS-CLOSE-PRODUCT wait on the same text groups would hold
  eleven unrelated classes open for the four that finish last.
- `after` is now derived from the triage: a closure group waits on every group holding a kept member of a class it closes. Added to
  R12-CLASS-CLOSE-PRODUCT: MOVE-M1-INPUT-BOUNDARY, MOVE-M3-DUPLICATION, MOVE-M4-OPTIONS-SCHEMA, SEAM-card-visual-F, SEAM-climate-state, SEAM-cycle-lifecycle, SEAM-learners-admission-F, SEAM-learners-sysid-F, SEAM-money-scenario-hybrid-F, SEAM-money-tariff-F, SEAM-plant-shape-F. Added to R12-CLASS-CLOSE-GOV: INSTR-CLASS-BARRIERS, MOVE-M2-SOLVE-PIPELINE, MOVE-M3-DUPLICATION, SEAM-card-data, SEAM-config-flow-input, SEAM-entry-config, SEAM-money-scenario-hybrid-F, SEAM-solver-objective, SEAM-test-gates-F.
  GOV-supply-chain, which the review named for I3 and I5, gets no edge: its two members of those classes moved to GOV-ci-hazards, which R12-CLASS-CLOSE-GOV waits on.
- R12-TEXT-product-strings and R12-TEXT-docs-setup wait on R12-MOVE-M4-OPTIONS-SCHEMA.
- Dropped as file order only: R12-OWNER-PROCESS-FLOW-OVERHAUL before R12-SEAM-card-visual-F, and R12-SEAM-entity-metadata and
  R12-SEAM-services-repairs before R12-NZONE-CYCLE-SURFACE. R12-MOVE-M5-CARD-SPLIT now waits on the overhaul directly, since its clone
  census is stable only after it. Kept with a reason in ADR-R12-033: R12-SEAM-modes and R12-SEAM-money-settlement before R12-NZONE-SOLVER.

### Item 6. N-untracked-task

R12-INSTR-UNTRACKED-TASK (S, ADR-R12-045) registers the class and lands its enumerator and ratchet row. It waits on R12-INSTR-CLASS-BARRIERS, and
R12-SEAM-cycle-lifecycle waits on it. #4839 does not grow. The lifecycle designer starts now.

Why the barriered classes came back (each member group's fixer extends the barrier to the shape named, or says why not):

- **N-confounded-learner (7):** the barrier is a census of learners that read a whole-meter value. An estimate confounded by another
  covariate, or at a producer outside that closure, is not on its list.
- **N-shared-config (4):** the barrier refuses writes into the solve's hubs. A read of live state, or a shared object that is not a hub, passes it.
- **N-future-instant (2):** the barrier bounds instants that go through the quarantining store loader. An instant that reaches a consumer
  another way is not bounded.
- **N-no-expiry (2):** the barrier covers "entry covering now" lookups. A last value kept in an attribute is not such a lookup.

These four are read from each class's `barrier` text in `bugclasses.json`, not from a root-cause record; the member fixer confirms or corrects its line.

No new barrier for **N-unreleased-hold** (3) or **N-unbounded-retention** (3), recorded as a decision. The three holds are all in
R12-SEAM-actuation-release, whose approved design gives every hold one release owner. The three retention findings sit in R12-MOVE-M2 and
R12-SEAM-cycle-lifecycle, whose decisions give the state one owner. Each group's test drives the exit that leaked. A further instance of either
class after those merges is the trigger for an enumerator.

### Item 7. Objective terms

| term | round 11 | predicted | basis |
|---|---|---|---|
| regret | 0.0384 | hold | round 11 reads 0.0384 with 2se 0.0432 over 40 cells: the value sits inside its own noise, so the solver groups (R12-SEAM-solver-objective, R12-SEAM-solver-dhw-legs) cannot move it readably on this grid |
| generality | 3 of 27719 | up | round 11 examined 3 of 27719 cells; R12-EVAL-D12 makes the D12 report carry the ledger product_reads.py generality reads, and three groups (R12-SEAM-plant-shape-F, R12-SEAM-climate-state, R12-SEAM-services-repairs) add topology cells |
| unexamined | 175 of 181 | hold | round 11 reads 175 of 181; round 12's baseline 3b7bae2f98 precedes nearly every production merge of the round, and no group adds a later finder baseline, so the share stays near 1 |
| first_pass | 0.5155 | up | round 11 reads 0.5155; R12-DESIGN-REVIEW-READINESS (#4822, #4824) is merged, so a head reaches its reviewer only after the head-ready, carry and CI-proxy checks whose misses made up part of round 11's revise rounds |
| lead_time | p50 69.4 h, p90 199.9 h | up | round 11 reads p50 69.4 h and p90 199.9 h from roster entry to merge; the pinned projection reads p50 58.88 h and p90 214.28 h from 2026-12-23, and the pre-finder groups were on the live roster by 2026-12-21, so entry to merge is over a day longer than that: predicted worse, not better |
| closure_slip | 1.20 | down | round 11 slipped 1.20 days per day after its register; revisions 11, 12 and 13 of this plan, all after the round-12 register, read the cap-3 closure at 2027-01-05, 2027-01-05 and 2027-01-04 |

The other seven have no round-11 value, so the check allows only `undecided`. Each now names the builder card round 11's `OBJECTIVE.json` names.

### Late findings: the 20 finder seats that were left out

The owner ordered on 2026-12-23 that D5 s4 to s10, D6 s4 to s11, D11 s2 and s3 and D13 s1 to s3 finish and that their findings be fixed in round 12
(ADR-R12-046).

1. R12-FINDERS-LATE holds the seats. Their findings are verified and judged like any other.
2. R12-P3-REPLAN places each accepted one in the live group that owns its seam. If that group is handed off, it goes to a new round-12 group.
3. Every R12-TEXT-* group and both closure groups wait on R12-P3-REPLAN and on each group it adds. The round closes only after those fixes merge.

**Schedule effect: 0 to about 19 hours on the closure.** No finding count is assumed. The low end is the projection with the seats priced at 15.8 h (round 11's
estimate for the longest seat) and every finding placed in a live group. It stays 0 with one L group per dimension added, even if all four run one
after another. The high end is five L groups strictly in sequence, which closes at 2027-01-05T00:45Z. The slack comes from the text groups, which wait
for the zone chain until 2027-01-01.

### Leftovers from round 11's closeout group

Carries 16 and 20 item 5 go to R12-TEXT-dev-docs, 20 item 6 to R12-EVAL-D16 and 24 to R12-GOV-metrics, each in its own words with its control. The
card-record half of 20 item 6 is already answered on main. Carry 41 (#3747, class I4) is confirmed in R12-CLASS-CLOSE-GOV's issues. Its own sweep script is on no ref, so
the class closes by ADR-R12-029's rule for a class with no enumerator. Carries 31 and 40 are still open in that group and were not part of this hand-over.

### Time

**Updated by revision 14.**

- **The round is held to the cap-3 projection: closure 2027-01-04T05:19Z.** `replan.py --coordinator-cap 3 --start 2026-12-23T00:00:00Z` (`PROJECTION-r11.json`): critical path
  291.34 h, wall 293.32 h, 70 batches, 22 stamps, slack -0.02 h. Revision 12 read 2027-01-05T01:28Z and 308.1 h.
- **Critical chain:** SEAM-kernel-time > SEAM-store > NZONE-SCHEMA > NZONE-PHYSICS > NZONE-SOLVER > NZONE-CYCLE-SURFACE > NZONE-CARD-DOCS > TEXT-comments-production > CLASS-CLOSE-GOV (depth 9).
- The objective check projects at its own pinned caps: closure 2027-01-04T15:15Z, critical path 291.34 h, production finish p50 58.88 h and p90 214.28 h after the start, floor cost
  0.0 h on the critical path. That date is the check's, not the round's.

### Hot-file order: `coordinator.py`

**Updated by revision 14.**

24 open holders. The first 13 are built or under review, so their order is the merge order; each later one re-carries main. The rest is dispatch order under the A6 lock.

SEAM-kernel-time > SEAM-money-tariff > SEAM-learners-admission > SEAM-learners-dhw > SEAM-entry-config > SEAM-actuation-release > SEAM-plant-shape > SEAM-cycle > SEAM-modes > SEAM-inputs-freshness > SEAM-services-repairs > SEAM-entity-metadata > EVAL-REGRET-INSTALLS > SEAM-plant-laws > SEAM-cycle-lifecycle > SEAM-money-settlement > SEAM-actuation-step > SEAM-learners-admission-F > MOVE-M3-DUPLICATION > SEAM-actuation-lifecycle > NZONE-LEARNER > MOVE-M2-SOLVE-PIPELINE > NZONE-CYCLE-SURFACE > TEXT-comments-production

- R12-SEAM-kernel-time is first: it heads the critical chain. R12-SEAM-entry-config follows the open pull requests because R12-NZONE-SCHEMA waits on it.
- R12-SEAM-cycle stands on its built head. It merges as soon as #4839 has (projected 12-23 15:15Z), before R12-SEAM-cycle-lifecycle instead of after it.
- R12-SEAM-cycle-lifecycle holds the round's critical finding, so it goes ahead of every unbuilt holder. The projection starts it on 12-25 12:04Z, behind groups it ranks by path length;
  taking it first is the deviation the orchestrator records.
- `card.js`: Process Flow pull request 3 > SEAM-card-visual-F > MOVE-M5 > NZONE-CARD-DOCS. `bugclasses.json` and `class_ratchet.json`: INSTR-CLASS-BARRIERS > INSTR-UNTRACKED-TASK > EVAL-RULE-YIELD and GOV-scan-coverage.

### Outside the roster

The owner-track pull requests #4830, #4831, #4835, #4840 and #4841 are open, and #4838 has merged. None has a roster group or claims a finding of this register. They merge in the slots between
groups on `tests/entities.py`, under review like any other. The 20 live D5 ids that no text group's note named are now in that group's carries and brief, with the comment half of D5-s3-04.

### Checks

`plan_audit.py objective-check --write` over a local commit of this directory on main c2f41ca8ac: **OBJECTIVE PASS**, 102 open groups ranked, output in `OBJECTIVE-CHECK.txt`. The completeness reading of the register is unchanged: every id in one group or disposed with a reason.

## Revision 14 (2026-12-23): the review at e7c7330a4d, and the findings the built pull requests left out

This answers `Plan review: revise e7c7330a4d` (`probe/plan-r12-e7c7330a` at 36bcf8c46d). Origin was read against main c2f41ca8ac.
The roster holds 119 groups, 108 open and 11 done. Six are new: five follow-ons and INSTR-STALE-STEP-PRECISION. Predicted dS is unchanged at
+17.66, and so are the options in "For tvofi".

### Finding text (blocking item 1): not cleared

The claim, evidence and harness of 173 routed round-12 findings, in 33 groups, are not on origin. This revision does not supply them: whether and how they are
published is an open decision outside this plan. Until then:

- The brief of each of the 33 groups lists its ids and says the text is not on origin.
- 87 of the ids also name a round-11 file on main. Those files describe other findings, and the brief says so.
- An id without readable text stays an open carry of round 12. No seat guesses it, closes it or calls it dismissed.
- Nine ids can be read: D14-s1-01 to 04, D14-s2-01 to 04 and D14-s3-03. Their briefs name the ref and SHA.

### Follow-ons for 28 unbuilt findings

Five built diffs state in their bodies that they left these out because the text could not be read. Each diff opens without them. The follow-on waits on its parent.

| follow-on | parent | findings | projected start |
|---|---|---|---|
| SEAM-actuation-release-F | #4854 | D1-s2-08, D1-s3-73, D1-s3-78, D16-s3-03, D16-s3-04, D16-s3-05 | 12-26 06:40 |
| SEAM-entry-config-F | #4853 | D10-s1-01, D10-s1-02, D10-s1-04, D12-s2-02, D17-s3-01 | 12-27 16:37 |
| SEAM-inputs-freshness-F | #4855 | D1-s2-03, D1-s2-04, D1-s2-11, D1-s2-77, D1-s2-78 | 12-28 02:31 |
| SEAM-structure-counters-F | #4858 | D7-s1-01, D7-s1-02, D7-s1-03, D7-s1-04, D7-s1-05, D7-s1-06, D10-s3-02 | 12-23 21:32 |
| SEAM-services-repairs-F | #4860 | D1-s3-79, D10-s2-02, D17-s3-02, D17-s3-03, D17-s3-05 | 12-28 08:43 |

- **The projected starts assume the texts are readable by then.** Where they are not, the follow-on waits. The class-closure groups wait on it, so the round cannot close before it.
- R12-SEAM-actuation-release-F closes #4765 and #3749 (N-unreleased-hold) in place of its parent, because three members of that class are in it.
- The text groups that describe the same surfaces wait on the follow-ons too.
- R12-NZONE-SCHEMA and R12-NZONE-CYCLE-SURFACE keep waiting on the parents only. An edge from a follow-on would put the critical chain behind the open text decision. If a text shows that one
  of them changes what a zone group builds on, the orchestrator adds that edge.
- The file lists are the seams', an estimate made without the texts.

### The two `resume` entries (blocking item 2)

- **FINDERS-LATE** is in progress. Done (7): D11 s2 and D6 s4, s5, s7, s9, s10 and s11. Running (6): D11 s3, D6 s6 and s8, D5 s4, s5 and s10. To start (7): D5 s6 to s9 and D13 s1 to s3.
  Next: the remaining seats, then verify and judge, then R12-P3-REPLAN. It waits on no group.
- **NZONE-PHYSICS** names its approved design, `design/r12-nzone-physics-r2` b41ce49608. Next: the fixer, when its `after` groups have merged.

### INSTR-STALE-STEP-PRECISION

New (S, ADR-R12-047), built at 799bb3888e. It goes after INSTR-CLASS-BARRIERS, which edits the same two config files, and before SEAM-learners-admission merges, because the old
join counts that group's `record_setpoint_override` as a new seam. #4843 now waits for it: the projection starts that group at 12-24 05:28Z.

### Delivery state since revision 13

| group | revision 13 | now |
|---|---|---|
| CI-STRESS-SCOPE | open | open: #4850 (draft), 4be447b997 |
| D6-UNIT-ROWS | built | open: #4861 (draft), 5de35bf7b1 |
| HARN-D6-M2 | built | open: #4856 (draft), e5c4b69838 |
| INSTR-STALE-STEP-PRECISION | new | built: `handoff/r12-instr-stale-step-precision` 799bb3888e, merges clean |
| SEAM-actuation-release | built | open: #4854 (draft), 28028f372e |
| SEAM-blueprints | open | open: #4847 (draft), a91a9fd0e2 |
| SEAM-entity-metadata | open | open: #4851 (draft), e4821385bd |
| SEAM-entry-config | built | open: #4853 (draft), f8c046b00e |
| SEAM-inputs-freshness | built | open: #4855 (draft), 81019ef910 |
| SEAM-modes | built | open: #4857 (draft), 07d9785dec |
| SEAM-money-scenario-hybrid | open | open: #4842 (draft), 24f868b248 |
| SEAM-plant-laws | design | open: #4859 (draft), f81b7b73a2 |
| SEAM-plant-shape | built | open: #4852 (draft), 1334ef29ff |
| SEAM-services-repairs | built | open: #4860 (draft), 8e4118e363 |
| SEAM-structure-counters | built | open: #4858 (draft), f69199b5b8 |

No further group has merged. SEAM-plant-laws' design is approved at 781b4e5dc1, and SEAM-solver-objective's `resume` names its approved design, a89032dab0.

### Notes of the review

- **Edge added:** INSTR-CLASS-BARRIERS before SEAM-actuation-lifecycle, which holds an N-restore-race member.
- **SEAM-cycle-lifecycle:** its note no longer says "first". It is number 16 in the order below and ahead of every unbuilt holder; SEAM-plant-laws is now built. Its brief names the N-untracked-task
  enumerator and requires its merge to lower that count. Putting INSTR-UNTRACKED-TASK first moves its start from 12-24 00:34Z to 12-25 03:51Z, with the closure unchanged. ADR-R12-045 states that cost, and that the
  edge goes if the enumerator slips.
- **MOVE-M3:** its brief states the two EG-B3 failures that patch P1 causes in `tests/entities.py`, that P5 needs `patch`, and that one hunk of P1 must be re-cut over the built SEAM-cycle.
- **Spread, second miss:** the counted dS comes from two weighted classes, and the rule asks for three. The 67% share was already recorded.
- **P3-REPLAN** no longer says it runs before the fix phase.
- **Shared-file edges, kept with a reason.** SEAM-config-validation before MOVE-M3: the shared option-range table takes the ranges that group corrects. SEAM-services-repairs before MOVE-M3: patch P6 rewrites the
  validators in the `services.py` that group changes. MOVE-M3 before MOVE-M4: the option declarations take over M3's table. SEAM-inputs-freshness and SEAM-cycle before
  NZONE-CYCLE-SURFACE: the zone payload is read and published through the reader and the step they correct. None is on the critical chain.
- **Clean-ups:** the empty `hot_files` entry of INSTR-UNTRACKED-TASK is gone, and GOV-supply-chain no longer lists I3 and I5. `PROJECTION-cap2.json` and `PROJECTION-draft.json` describe the 130-group draft roster and are history.
- **Outside the roster:** #4844 and #4848 are open owner-track pull requests too, beside the five revision 13 lists.

Decisions for the classes with new instances and no barrier. They rest on class and routing, since most of the texts could not be read. A further instance after the named groups merge reopens the
question.

| class | round-12 members in | decision |
|---|---|---|
| N-duplicated-rule | MOVE-M3-DUPLICATION, TEXT-comments-production, TEXT-docs-mechanics, TEXT-docs-setup | no new enumerator: archscore already counts copied code; copied sentences get the closure group's sweep |
| N-comment-style | TEXT-comments-production | no enumerator: a wording judgement; the text group fixes them and the closure group sweeps |
| N-wrong-law | SEAM-plant-shape-F, SEAM-solver-dhw-legs, SEAM-solver-objective | no enumerator: which law is right cannot be listed from code; each fix pins its law with a value test |
| N-copy-style | MOVE-M4-OPTIONS-SCHEMA, SEAM-config-validation, TEXT-product-strings | no enumerator: a wording judgement; the D4 and D5 seats read it every round |
| N-missing-unit-scale | MOVE-M4-OPTIONS-SCHEMA, SEAM-money-scenario-hybrid-F | no enumerator now: MOVE-M4 has each option declare its unit, which is the place a check would sit |
| N-entry-data-placement | SEAM-entry-config-F | no enumerator: one owner of entry data lands in the parent; the follow-on tests each key |
| P8 | SEAM-money-scenario-hybrid-F, TEXT-product-strings | no new barrier: the roll-up closes on member fixes and a sweep |
| N-registry-leak | SEAM-cycle-lifecycle | no enumerator: the group's design releases the entry's own keys at unload, and its test drives it |
| N-inverted-aggregate | EVAL-REGRET-INSTALLS-F | one site: a value test |
| N-reap-lock | SEAM-cycle-lifecycle | one site: a test in the group |
| N-partial-window-extrapolation | SEAM-learners-admission-F | one site: the admission predicate covers it |
| N-name-sort | SEAM-climate-state | one site: a test in the group |
| N-instrument-locator | INSTR-CLASS-BARRIERS | none beyond the group itself, which makes every enumerator fail closed |
| N-entity-metadata | SEAM-climate-state | one site: a test in the group |
| N-untranslated-splice | TEXT-product-strings | one site: a test in the group |

### Time

- **The round is held to the cap-3 projection: closure 2027-01-04T05:19Z**, the same as revision 13. `replan.py --coordinator-cap 3 --start 2026-12-23T00:00:00Z` (`PROJECTION-r11.json`): critical path 291.34 h, wall
  293.32 h, 72 batches, 24 stamps. The six new groups fit beside the critical chain.
- **Condition:** the finding texts are readable before each group that needs them starts. The projection does not model a wait for them.
- **Critical chain:** SEAM-kernel-time > SEAM-store > NZONE-SCHEMA > NZONE-PHYSICS > NZONE-SOLVER > NZONE-CYCLE-SURFACE > NZONE-CARD-DOCS > TEXT-comments-production > CLASS-CLOSE-GOV.
- The objective check at its own pinned caps: closure 2027-01-05T13:46Z, critical path 291.34 h, floor cost 0.0 h.

### Hot-file order: `coordinator.py`

29 open holders. The first 15 are built or under review; the rest is dispatch order under the A6 lock.

SEAM-kernel-time > SEAM-money-tariff > SEAM-learners-dhw > SEAM-entry-config > SEAM-actuation-release > SEAM-plant-shape > SEAM-plant-laws > SEAM-modes > SEAM-inputs-freshness > SEAM-entity-metadata > SEAM-structure-counters > SEAM-services-repairs > EVAL-REGRET-INSTALLS > SEAM-cycle > SEAM-learners-admission > SEAM-cycle-lifecycle > SEAM-money-settlement > SEAM-actuation-step > SEAM-learners-admission-F > SEAM-actuation-release-F > MOVE-M3-DUPLICATION > NZONE-LEARNER > MOVE-M2-SOLVE-PIPELINE > SEAM-entry-config-F > SEAM-inputs-freshness-F > SEAM-services-repairs-F > SEAM-actuation-lifecycle > NZONE-CYCLE-SURFACE > TEXT-comments-production

### Checks

`plan_audit.py objective-check --write` over a local commit of this directory on main c2f41ca8ac: **OBJECTIVE PASS**, 108 open groups ranked, output in `OBJECTIVE-CHECK.txt`. Every register id is still in one group or
disposed with a reason. No suite, `prepr` or mutation run was made for this revision.

### Follow-up: three carries for SEAM-money-settlement

From the fix review of #4835 (comment 7977755848). That pull request adds test oracles only, and two of them record production readings as strict xfails with no owner. The group now carries both readings and the
xfails' replacement, each in the review's own figures. No edge, size, severity or date changes. The part that edits the oracles waits for #4835 to merge, which is outside the roster.

### Follow-up to the review at 225764e36d

This answers `Plan review: revise 225764e36d` (`probe/plan-r12-225764e3` at 929af89ff1): one blocking item and its notes. Where it differs from the text above, this part is right.

- **INSTR-UNTRACKED-TASK (blocking):** its stop condition no longer rests on two unreadable findings. The enumerator lists every spawn that unload neither cancels nor awaits. Whether D1-s1-71 and
  D1-s1-05 are on the list is confirmed by SEAM-cycle-lifecycle once their texts are readable.
- **SEAM-cycle-lifecycle:** its fixer is dispatched when #4839 has merged and its design is approved. Only its merge waits for the enumerator, as #4843's does. The roster can only write that as an `after` edge, so the
  projected start, 12-25 03:51Z, is later than the dispatch rule. Its design cannot start before its finding texts are readable (ADR-R12-045).
- **INSTR-STALE-STEP-PRECISION** is refreshed over #4839's head at e782516aba. #4839 also changes the enumerator itself, and its set `STEP_CALLS` must stay in the new join.
- **Roll-ups that would have closed before a round-12 member does** now close in CLASS-CLOSE-PRODUCT: #4761 (late members D10-s2-02 and D1-s1-73), #4767 (D1-s2-79), #4740 (D10-s1-07), and #4763 with round 11's #3764 (D16-s2-01).
  That group now waits on SEAM-entity-metadata and MOVE-M2 directly. The groups that held them write `Refs`.
- **#4762** stays in GOV-metrics, which now waits on INSTR-CLASS-BARRIERS, the holder of D14-s2-01. Its design does not wait.
- **FINDERS-LATE:** done (12) D11 s2, D5 s4, s5 and s10, D6 s4 to s11. Running (1) D11 s3. To start (7) D5 s6 to s9 and D13 s1 to s3.
- **Time:** closure 2027-01-04T05:19Z, critical path 291.34 h, 72 batches, 24 stamps, the same chain. **The date is a best case until the finding texts are readable**, and is quoted with that condition.

### Deviation, 2026-12-23: two late findings of D6 s6

Reason: both are late findings verified high (`handoff/audit-r12-verify-d6-late` fe0be59819), still true on main d61fb33c08. The owner's order is that late findings are fixed in round 12, and product goes first, so they are
placed now and not by R12-P3-REPLAN.

- **D6-s6-01:** the fuse guard can let the plan fall below the comfort floor, and nothing published says so. New group R12-SEAM-plan-breach-surface (S, high, ADR-R12-011). No unstarted group owns that surface.
  It has no `after` edge and merges after #4851 and #4860, which share its files. R12-TEXT-product-strings and both class-closure groups wait on it.
- **D6-s6-02:** a stale plan leaves the heat curve displaced. It is the defect of #4399, whose fix is already in #4854, so it joins R12-SEAM-actuation-release in its present review round.
- Both ids are added to the register, which had no row for them.

The roster holds 120 groups, 109 open. The cap-3 projection closes at 2027-01-04T05:19Z with a critical path of 291.34 h, under the condition stated above.

### Deviations, 2026-12-23: a stacked start, one split between two groups, and the drain route

Three deviations recorded with their reasons (`orchestrator.md` section 2b). This entry is an append: the roster file, the register, the projections and the objective check are not changed or run again, so the date
stated above does not include it. Where it differs from the text above, this entry is right.

- **R12-SEAM-store starts before R12-SEAM-kernel-time has merged.** The plan has it start after that merge. It is built stacked on #4808's reviewed head cfd6c77f instead, and still merges after it. Reason: the group is on
  the critical chain, and tvofi ruled on 2026-12-23: "Critical path, outside and owner groups are never on hold, they go above the cap".
- **R12-SEAM-cycle-lifecycle owns #4478 and #4462.** Both move from R12-SEAM-actuation-lifecycle, which keeps #4464 and #4485 and merges after R12-SEAM-cycle-lifecycle. Reason: both issues are fixed in the ordered unload
  that R12-SEAM-cycle-lifecycle builds, and two groups would otherwise change it. ADR-R12-008 stands as written: unload restores only after each armed write has landed or failed, with no time bound, except the
  disinfection write, which stops being awaited after 10 s, so a slower switch can still land after the unload. The new edge and the two
  moved issues are owed in the roster file at the next plan move. The diagnose change of D14-s1-03 is not built by this group's design and is an open carry.
- **The open pull requests are drained by combined tests and administrator merges.** The plan lands pull requests by the merge train. On tvofi's order of 2026-12-23 09:21Z, up to ten pull requests are stacked and tested in
  the cloud as one tree, and a pull request may be merged by an administrator with the ruleset disabled for that merge. Reason: 42 pull requests were open against a soft cap of 20. An independent review verdict still
  covers every merged diff. A red check is passed over only when its cause is established as an instrument or the machine and is written on the pull request; a production test failure never is.

### Deviation, 2026-12-23: the friction issues of a merged group move to R12-GOV-metrics

Recorded with its reason (`orchestrator.md` section 2b). This entry is an append: the projections and the objective check are not run again.

- **R12-TRIAGE-FRICTION is done and its eight open friction issues (#3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961) belong to R12-GOV-metrics.** The group's pull request #4884 merged as 9f0a815d and left it owning eight open
  issues, each still owing a measurement or a close. By the owner's rule a done group is not left carries-open. R12-GOV-metrics, not yet handed off, owns the figures those issues are measured by. What each still owes is one carry on that group.

### Deviation, 2026-12-24: config-flow-input is built after config-validation

Recorded with its reason (`orchestrator.md` section 2b). This entry is an append: the projections and the objective check are not run again.

- **R12-SEAM-config-validation lands first; R12-SEAM-config-flow-input gains an after edge on it.** Both touch `async_step_user`. config-flow-input moves config-validation's price-source tests onto the two price pages.
- When R12-MOVE-M4-OPTIONS-SCHEMA goes on the roster, its brief drops #4416 and #4422: config-flow-input fixes them.

### Plan move, 2026-12-23: the late D11 and D13 findings, and four review notes

Start: `plan/r12` 608deecda6 and the judge's ref `handoff/audit-r12-judge-d11-d13-late` 058b103409. Where this entry differs from the text above, this entry is right.

**The 24 late findings.** Eight stand (5 verified, 3 weakened), 15 are duplicates and one is refuted. The eight have rows in `REGISTER-r12.json`, which now holds 896. None is production code.

| owning seam | group | findings |
|---|---|---|
| governance instruments, self-test controls | R12-GOV-selftest-seat (not started) | D11-s3-01 (m), D11-s3-03 (m) |
| governance instruments, process metrics | R12-GOV-metrics (design) | D13-s1-01 (m), D13-s2-04 (l), D13-s3-01 (l), D13-s3-05 (m) |
| governance instruments, red-check classifier | R12-GOV-inherited-red (new, S) | D13-s2-01 (l) |
| governance text | R12-GOV-merge-classes (new, S, owner's approving review) | D13-s1-04 (l) |

The 15 duplicates are triaged as `merge` into the group that owns the open issue, and D13-s3-06 as `refuse`. What the judge adds to those issues is in its SUMMARY.md and is not posted on them.

**The review notes** of `probe/plan-r12-e2440c62` f1d7a6d83b that this move owed:

| note | change |
|---|---|
| 2 | D1-k1-1 (#4478) and D10-k1-4 (#4462) are in R12-SEAM-cycle-lifecycle with their prework, class keys and triage rows. That group merges after R12-SEAM-actuation-release (#4854) and R12-SEAM-cycle (#4872) |
| 3 | ADR-R12-008 and the deviation above name the exception: the disinfection write stops being awaited after 10 s, and a slower switch can still land after the unload |
| 5 | ADR-R12-011's heading names R12-SEAM-plan-breach-surface |
| 6 | the PLAN.json reason for #4762 names D14-s2-01 in R12-INSTR-CLASS-BARRIERS |

**Deviations from the earlier plan, each with its reason**

1. **Two groups are added (ADR-R12-048).** The judge sends D13-s2-01 to R12-DESIGN-REVIEW-READINESS and D13-s1-04 to R12-GOV-policy-dedup. Reason: the first is done (#4822, #4824) and the second is under review as #4889, and
   ADR-R12-046 gives a finding whose group is handed off a new group. R12-GOV-inherited-red merges after #4887 and R12-GOV-merge-classes after #4889, which share their files: a file order, not an edge.
2. **Every R12-TEXT-* group and both closure groups wait on the two new groups.** Reason: ADR-R12-046.
3. **R12-GOV-selftest-seat and R12-GOV-metrics grow** by two and four findings and by the files these name. Both stay size L, so the model does not price the growth. Reason: neither is handed off, and each owns the seam. The design of
   R12-GOV-metrics has to cover its four.
4. **#4478, #4462 and their findings change group** (recorded on 2026-12-23, now in the roster). Reason: the approved design 3dfeec0688 fixes both in its ordered unload.
5. **R12-SEAM-cycle-lifecycle gains two `after` edges, and R12-SEAM-actuation-lifecycle gains one** on R12-SEAM-cycle-lifecycle. Reason: the same design's merge order.
6. **One edge entry in the objective block:** R12-SEAM-actuation-lifecycle to R12-INSTR-UNTRACKED-TASK, backed by ADR-R12-045. Reason: the edge in 5 makes that wait indirect, and the check wants the ADR named.

The orchestrator's inbox first sent these findings to round-end proposals under an instrument freeze (note 1). Note 2, which relays an owner ruling of 2026-12-23 21:30Z, replaced it: all eight are planned, tooling and governance too. That
is what ADR-R12-046 already says, so nothing is deferred.

**Time.** `replan.py --coordinator-cap 3 --start 2026-12-23T00:00:00Z`: closure 2027-01-04T05:19Z and critical path 291.34 h, both unchanged, with the same critical chain; 74 batches (was 73), 24 stamps. The roster holds 122 groups, 111 open.
R12-GOV-inherited-red is projected 12-24 16:13Z to 12-25 12:32Z and R12-GOV-merge-classes 12-25 00:53Z to 21:12Z. Seven instrument groups start later, R12-GOV-metrics (10.2 h), R12-EVAL-COVERAGE,
R12-GOV-ci-hazards, R12-GOV-scan-coverage, R12-GOV-selftest-seat, R12-GOV-selftest-policy and R12-EVAL-RULE-YIELD. No production group moves.

**Checks.** `plan_audit.py objective-check` over a local commit of this directory on main 1f27f2b044: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. Each of the 24 ids has one triage row, and no finding or issue is in two groups.
No suite, `prepr` or mutation run was made, and the finders' harnesses were not run again. This move has no plan review yet.

**Still owed, not changed here.** The roster still lists the eight friction issues under R12-TRIAGE-FRICTION, although the entry above gives them to R12-GOV-metrics. The `resume` of R12-SEAM-cycle-lifecycle still says `design`, although its
design is approved. Delivery states are not refreshed. The orchestrator owes the ruling of 21:30Z a line in `RULINGS.md`; it was not looked for on origin after note 2 arrived.

### Plan move, 2026-12-23: the late D5 and D6 findings, the order of every text, and the review notes of b0e6e198

Start: `handoff/audit-r12-plan-late` b0e6e19871 (approved, `probe/plan-r12-b0e6e198` fe3d873824), main 114a0cb4, and the judge's refs `handoff/audit-r12-judge-d5d6-late-a` e673145639, `-b` e141f93324 and `-c` 118d903a56.
Where this entry differs from the text above, this entry is right. The placement of each text is in `TEXT-PLACEMENT.md`, the table the owner asked for: finding, what it describes, what changes that, where it is placed, after what.

**The late findings.** The three refs judge 163 findings. 139 stand and are each in one group; 17 are duplicates, 6 are already corrected at main and one is void. `REGISTER-r12.json` gains 143 rows, four of them `baseline-only`, and holds 1039.

| owning seam | group | late findings |
|---|---|---|
| actions, notices and repairs | R12-SEAM-services-repairs-F (M to L) | D6-s6-03 (m), D6-s6-07 (m), D6-s11-06 (m), D6-s11-04, D6-s11-09 |
| silent mode and inputs | R12-SEAM-inputs-freshness-F | D5-s4-07 (m), D6-s11-07 (m) |
| plan reasons and money | R12-SEAM-money-settlement | D6-s6-05 (m) |
| system identification | R12-SEAM-learners-sysid-F | D6-s11-10 |
| mutant runner | R12-GOV-selftest-seat | D5-s5-01 (m), D6-s5-28 |
| ledger tools | R12-GOV-ledger-tools (new, M) | D5-s6-01 (m), D5-s8-10 (m), D5-s6-09 |
| text | eleven R12-TEXT-* groups, five of them new | 125 |

**The order of the texts (ADR-R12-049)**, against the seven points of the owner's order of 2026-12-23:

1. Every text finding, and every issue the text groups already held, has a row in the table. `Changed by` is read from the roster's file lists, the open pull requests' diffs and three approved design notes.
2. Changes ahead: a group that has not handed off carries the ids and writes the text with its own diff. Text described by a group under review waits for that group's merge.
3. Stable: R12-TEXT-tools-stable, 19 findings, no `after`. It is dispatched when the drain leaves room.
4. Wrong today and able to mislead: R12-TEXT-act-wrong-first, eleven facts, no `after`, ahead of every other text group. The model starts it on 12-24 at 15:13Z because it has no rule for this. Dispatch it now.
5. R12-TEXT-verify-final runs after every user-facing group and before the last stamp.
6. The product-strings brief names the rows that a behaviour fix cures, with the group or issue. Those are checked, not re-worded.
7. The table is `TEXT-PLACEMENT.md`.

Existing issues change group so that each file is edited once: #4533 to R12-TEXT-act-wrong-first, #4527 to R12-TEXT-card, #4384, #4393, #4394 and #4395 to R12-TEXT-comments-tests, #4540 to R12-TEXT-tests-readme.

**Behaviours found behind the texts.** Judge b lists 31. 26 are carries on the group that owns the module, and five are already issues (#4430, #4439, #4440, #4442, #4444). Three name R12-SEAM-modes, which merged as #4857, so they go to the new R12-SEAM-modes-F. Judge c records 33 unjudged leads:
one is fixed at main, and 32 are carries that the fixer reproduces first. The 17 on checks that cannot go red go to R12-SEAM-test-gates-F.

**The review notes of b0e6e198**

| note | change |
|---|---|
| 1 | R12-GOV-inherited-red is narrowed to the `instrument-self-tests` steps. Its brief answers the CI-4 comment: the reading still needs no merge-base job, and it reads the last job on main that concluded |
| 2 | The eight friction issues are in R12-GOV-metrics, one carry each. R12-TRIAGE-FRICTION is done (#4884) |
| 3 | The finding and issue counts in the two briefs are right, and in the text briefs too. R12-SEAM-cycle-lifecycle's `resume` says that its design is approved at 85f39dbc53 |
| 4, 5, 6 | The judge's additions to #4606, #4607 and #4630 are in the briefs of R12-GOV-record-contracts, R12-TEXT-dev-docs and R12-GOV-selftest-seat. Nothing is posted on the issues |
| 8 | The three paths end in `.md`. Wherever a listed `.js` path exists on main only as `.json`, that is corrected too |

**Deviations, each with its reason**

1. **Eight groups are added.** Five text groups and the final verification follow from the order. R12-GOV-ledger-tools and R12-SEAM-modes-F follow from ADR-R12-046: the groups the judge named are under review (#4887, #4888) or merged (#4857).
2. **The judge's group is changed for 49 findings.** Three go to R12-GOV-ledger-tools and D6-s5-28 to R12-GOV-selftest-seat; the other 45 move between text groups. The table shows each.
3. **R12-SEAM-card-visual-F and R12-SEAM-services-repairs-F grow to L**, and R12-TEXT-comments-production from M to L. Reason: respectively 10 behaviours and seven leads, five findings, and 15 findings of many statements each.
4. **The class-closure groups do not wait for the final verification**, an exception to ADR-R12-046, recorded in ADR-R12-049.

**Time.** `replan.py --coordinator-cap 3 --start 2026-12-23T00:00:00Z`: closure **2027-01-04T09:39Z**, was 05:19Z; critical path 295.67 h, was 291.34 h; 78 batches and 26 stamps, were 74 and 24. The roster holds 130 groups, 118 open. What moved it, in hours:

- 3.2: the chain now ends in R12-TEXT-verify-final (34.0 h) and not in R12-CLASS-CLOSE-GOV (30.8 h). The owner's order asks for this group.
- 0.9: R12-TEXT-comments-production is L.
- 0.3: one more carry on that group.

No group before R12-TEXT-comments-production on the chain moves. Off the chain, R12-SEAM-cycle-lifecycle and R12-MOVE-M2-SOLVE-PIPELINE start 27 h later in the model, and M2 now ends five hours before R12-NZONE-CYCLE-SURFACE starts: that is the edge to watch. R12-TEXT-dev-docs ends on 01-01, five days later, because some of its
sentences describe the solver. At the objective check's own caps the closure is 2027-01-06T17:19Z, was 15:41Z.

**Checks.** `plan_audit.py objective-check` over a local commit of this directory on main 114a0cb4: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. Every standing finding is in one group, no finding or issue is in two, and PLAN.json and the roster agree. The final group has every open user-facing group before it.
No suite, `prepr`, mutation or finder harness was run. This move has no plan review yet.

**For the orchestrator, not changed here**

- To add to the live roster: R12-TEXT-act-wrong-first, R12-TEXT-tools-stable, R12-TEXT-comments-tests, R12-TEXT-card, R12-TEXT-tests-readme, R12-TEXT-verify-final, R12-GOV-ledger-tools, R12-SEAM-modes-F.
- The delivery states are the earlier ones, so that the two closure dates compare. 24 groups marked open have merged since, among them kernel-time, entry-config, modes, plant-shape and money-scenario-hybrid. The next projection should read them.
- #4888 is under review and now has one more item in its brief: its fixer takes it or leaves #4606 open.
- 25 earlier findings of the text groups still have no readable text on origin. Nobody can say what they describe, so they are not placed by the order.

### Plan move, 2026-12-24: the end of the chain is cut, and the delivery states are read again

Start: `handoff/audit-r12-plan-d5d6` e4be613066, main 0bd38e01a5, pull requests as of 2026-12-23T23:20Z. Where this entry differs from the text above, this entry is right. The decision is ADR-R12-050.

**Result.** `replan.py --coordinator-cap 3`, target closure 2027-01-04T05:19Z or earlier:

| roster | delivery states | `--start` | closure | critical path |
|---|---|---|---|---|
| before | earlier | 12-23T00:00Z | 01-04T09:39Z | 295.67 h |
| after | earlier | 12-23T00:00Z | **01-04T03:56Z** | 289.96 h |
| before | real | 12-23T23:30Z | 01-03T23:52Z | 260.59 h |
| after | real | 12-23T23:30Z | **01-03T23:18Z** | 254.89 h |

The first two rows compare like with like. The published roster is the last row, and `PROJECTION-r11.json` is its output. The second row is the parent commit of this one. In the real states the last chain is R12-SEAM-inputs-freshness-F, R12-TEXT-comments-production, R12-TEXT-verify-comments: it waits for a coordinator slot, so the cut gains 0.6 h there and not 5.7 h.

**What was looked at**

| lever | alone | in the cut |
|---|---|---|
| (a) R12-TEXT-comments-production in three groups by file | 01-04T07:07Z | not taken: no gain on the earlier states. On the real ones it gives 01-03T20:46Z, 2.5 h earlier, for two more pull requests and reviews |
| (b) final verification by surface | 01-04T09:39Z, no gain | taken, with (c): five groups |
| (c) text beside R12-NZONE-CARD-DOCS where files differ | 01-04T07:07Z | taken: R12-TEXT-product-strings and R12-TEXT-comments-production. The docs groups edit the same pages and still wait |
| (d) real states | see the table | taken |

**Nothing is dropped.** The roster holds the same 1032 finding ids and 444 issues, each in one group. Three findings and two issues change group:

- #4432 (D17-k1-A2) and #4455 (D17-k3-5) go from R12-TEXT-product-strings to R12-TEXT-docs-setup, which owns docs/configuration.md.
- D14-s2-04 goes from R12-EVAL-RULE-YIELD to R12-CLASS-R11-RESIDUE. #4893 merged without it and names #4870 as the pull request that edits the two functions.

The five verification groups cover all eleven groups that R12-TEXT-verify-final covered. Each waits for every open user-facing group, has its own review, and the last stamp waits for all five. The one that merges last checks that the five lists hold every row of `TEXT-PLACEMENT.md`.

**Delivery states.** 28 groups marked open have merged and are `done`, each with its pull request in `resume`. 14 more groups have an open draft and are now `in-review`. The roster holds 134 groups, 94 open. Three of the merges left work unbuilt: #4853 and #4860 ten findings, which were already in R12-SEAM-entry-config-F and R12-SEAM-services-repairs-F, and #4842 the 73 sites of #4700, which the next entry places.

**What the dates rest on**

- Sizes: R12-TEXT-verify-card is S (four findings and one issue, one file). At M the second row reads 01-04T05:25Z, six minutes late. The other four keep the size M of the group they replace.
- Price: the model prices R12-TEXT-verify-docs as documentation work, because it holds no production file. At the production price the second row reads 01-04T07:07Z, and the last row does not change.
- Drafts: if the five newly opened production drafts still need fixer work and not only review, the last row reads 01-04T01:40Z.
- Coordinator cap: at the tool's default of 2, which the objective check uses, the closure is 2027-01-06T21:40Z and the target is missed. There the cut alone gains nothing (01-06T17:19Z before and after, from 12-23T00:00Z), because coordinator turns decide the end. The target was set at cap 3.

**Checks.** `plan_audit.py objective-check` over a local commit of this directory on main 0bd38e01a5: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. No suite, `prepr`, mutation or finder harness was run. This move has no plan review yet.

**For the orchestrator.** On the live roster, R12-TEXT-verify-final is replaced by R12-TEXT-verify-docs, -strings, -card, -comments and -dev. R12-CLASS-R11-RESIDUE is under review and has one more item: its fixer confirms it or leaves it open by name.

### Plan move, 2026-12-24, second: the review bcac7a17 and the judged catch-up findings

Start: `handoff/audit-r12-plan-d5d6-cut` cfa436c3, main 9e8d9ab5, the live roster `handoff/audit-r12-roster` at 0f81f370, and the judge's refs `handoff/audit-r12-judge-catchup-d2-m5` c2fb3ba7 and `-d6-m2` e0e04b40. Where this entry differs from the text above, this entry is right. The decision is ADR-R12-051.

**The ten points of the review**

| point | change |
|---|---|
| 1 | #4700 and D7-k3-1 go from the done R12-SEAM-money-scenario-hybrid to R12-LEDGERED-SURVIVORS. Counted again at main 9e8d9ab5 with the finder's `M5_pin.py --list-unpinned`: 73 sites (scenario_savings 31, scenario_offer 13, room_source 29, process_plant 0). The sentence on unbuilt work is corrected above |
| 2 | absorb-verify, carry-audit, fixer-step-2 and features-freeze are in the brief of R12-GOV-metrics and out of R12-GOV-record-contracts. #4606 can close with #4888 |
| 3 | D14-s2-04 is closed with its number. Its harness reads 1 phantom seam of 11 at the baseline 3b7bae2f and 0 of 10 at main 9e8d9ab5, where its own repair arm changes nothing. a9bcae40 (#4839) cured it. Its register row is `baseline-only` |
| 4, 5, 6 | New group R12-HARN-D15-REPLAY (M). All three D15 catch-up passes wait for its merge |
| 7 | D2-s3-81, D2-s3-82 and D2-s3-83 are judged and placed, see below. R12-CATCHUP-D2-M5 is done |
| 8 | The six edges are added |
| 9 | `TEXT-PLACEMENT.md` says for the six rows why the text may go first, and which verification group reads each again |
| 10 | R12-GOV-ledger-tools waits for #4887, #4888 and #4870. R12-GOV-selftest-seat and R12-GOV-scan-coverage wait for it |

**The catch-up findings.** 36 were judged: 17 stand, 19 are duplicates.

| group | findings |
|---|---|
| R12-SEAM-learners-sysid-F (M to L) | D2-s3-81 (m), D2-s3-82 (m), D2-s3-83 (m), D6-s1-88 (m) |
| R12-SEAM-actuation-step | D6-s1-82 (m) |
| R12-SEAM-learners-admission-F | D6-s1-83 (m) |
| R12-SEAM-actuation-release-F | D6-s1-84 (m) |
| R12-SEAM-card-visual-F | D6-s1-94, D6-s1-95 |
| R12-TEXT-act-wrong-first | D6-s1-86 (m) |
| R12-TEXT-docs-mechanics | D6-s1-85, D6-s1-87, D6-s1-96 |
| R12-TEXT-docs-setup, -dev-docs, -tests-readme, -product-strings | D6-s1-91, D6-s5-82, D6-s5-81, D6-s6-83 |

Each duplicate is triaged as `merge` into the group that owns the original. What the judge adds to one is a carry there. Five of the six unjudged leads are carries, and one is #4447. The D14 M3/M4 pass is not judged yet: it is one small later addition, and R12-P3-REPLAN waits for it.

**Six findings that a merge left without an open group.** The review could not see them, because R12-SEAM-store merged after it. #4897 names none of D1-s2-71 (h), D1-s2-72 (m), D1-s2-73 (h), D1-s2-74 (m), D7-s3-04 (m) and D5-s3-09 (l). The first five go to R12-SEAM-entry-config-F (M to L), which now also owns store.py, and D5-s3-09 to R12-SEAM-learners-sysid-F, which changes the same restore in flow_lift.py for D2-s3-83. The merge may have cured some: the fixer measures first. No other done group with a round-12 finding has one that its pull request does not name.

**Deviations, each with its reason**

1. **One group is added.** Points 4 to 6 ask for an open group ahead of the D15 passes. R12-HARN-D15-INPUTS is done, and every open group is either behind those passes or on another seam.
2. **The judge's group is changed for two findings.** D6-s1-86 goes first: it says that the main fuse is protected when the guard is off, which is point 4 of the owner's order. D6-s5-81 goes to R12-TEXT-tests-readme, which owns the file.
3. **Three edges beyond the review.** R12-TEXT-docs-mechanics waits for R12-TEXT-act-wrong-first, which now edits two of its pages, and for R12-MOVE-M1-INPUT-BOUNDARY, which changes a rule that D6-s1-87 describes. R12-TEXT-verify-docs waits for R12-TEXT-dev-docs, which lists README.md.

**Delivery states.** R12-SEAM-store is done (#4897). R12-CATCHUP-D2-M5, R12-CATCHUP-D6-M2 and R12-FINDERS-LATE are done: their findings are judged and placed. R12-INSTR-D5-SEAT-CONTINGENT is refused, as on the live roster. R12-NZONE-SCHEMA and R12-CATCHUP-D14-M3M4 are in progress. The commits of the groups under review are the pull requests' heads of 2026-12-24T01:30Z. The roster holds 135 groups, 90 open.

**Time.** `replan.py --roster-file <roster> --coordinator-cap 3 --start <start>`, before (cfa436c3) and after (this commit), same options:

| `--start` | roster | closure | critical path | batches | stamps |
|---|---|---|---|---|---|
| 12-23T23:30Z | before | 01-03T23:18Z | 254.89 h | 73 | 23 |
| 12-23T23:30Z | after | 01-04T01:00Z | 242.82 h | 69 | 22 |
| 12-24T01:30Z | before | 01-04T01:18Z | 254.89 h | 73 | 23 |
| 12-24T01:30Z | before, with today's states | 01-04T01:18Z | 239.63 h | 67 | 21 |
| 12-24T01:30Z | after | **01-04T03:00Z** | 242.82 h | 69 | 22 |

The published projection is the last row. The changes cost 1.7 h, and the closure is still before the target of 2027-01-04T05:19Z. 0.85 h of it is the size L of the two follow-on groups. R12-HARN-D15-REPLAY and the file order of point 10 cost nothing at the closure, but the D15 passes end on 12-26 at 04:13Z and not on 12-25 at 06:39Z, and R12-P3-REPLAN and R12-LEDGERED-SURVIVORS move 11 h with them.
The last chain is still R12-SEAM-inputs-freshness, R12-SEAM-inputs-freshness-F, R12-TEXT-comments-production, R12-TEXT-verify-comments. At coordinator cap 2, which the objective check uses, the closure is 2027-01-07T08:08Z (before: 01-06T23:40Z).

**Checks.** `plan_audit.py objective-check` over a local commit of this directory on main 9e8d9ab5: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. 1032 finding ids became 1048: D14-s2-04 left with its number and 17 came. The 444 issues are the same. No id is in two groups, and there is no cycle. `REGISTER-r12.json` holds 1056 rows.
Points 5 and 6 were read in the code and not run. Two harnesses were run, those of D14-s2-04 and #4700. No suite, `prepr` or mutation run was made. This move has no plan review yet.

**For tvofi**

- D6-s1-84: when Home Assistant stops, should the integration write the moved values back, or should the three passages that promise it be corrected? R12-SEAM-actuation-release-F builds neither half before the answer.
- D6-s5-82 and D15.md are policy text and need the owner's approving review.

**For the orchestrator, not changed here**

- To add to the live roster: R12-HARN-D15-REPLAY, before any D15 catch-up seat is dispatched. The model starts it at 12-24T16:45Z because it waits for a coordinator slot. Dispatch it now.
- R12-SEAM-store is done on the live roster with six findings that no pull request answers.

### Plan move, 2026-12-24, third: the judged D14 M3/M4 catch-up findings

Start: `handoff/audit-r12-plan-d5d6-rev2` 7f2d990d, main d46b45d3, the live roster `handoff/audit-r12-roster` at ea06b2ed, and the judge's ref `handoff/audit-r12-judge-catchup-d14-m3m4` c906a7af. Six findings were judged: 5 stand, 1 is a duplicate. This entry answers the sentence above that the D14 M3/M4 pass is not judged yet. It places these findings and changes no other decision.

| finding | severity, class | group | why this group |
|---|---|---|---|
| D14-s2-82 (production) | low, N-restart | R12-SEAM-learners-admission-F | The judge names R12-SEAM-learners-admission, which has handed off (#4843). The follow-on owns the same seam and coordinator.py |
| D14-s1-82 | low, R10-TOPIC-FAMILY | R12-GOV-metrics | The judge names R12-INSTR-OWED-LINES, which is done (#4829). This group owns bus.sh, and with the next two rows it owns `r12_d14_gh_inputs.py`, which the fix also edits |
| D14-s1-83 | low, I4 | R12-GOV-metrics | As the judge names it. No live group owned `r12_d14_gh_inputs.py` |
| D14-s1-84 | low, I4 (weakened) | R12-GOV-metrics | As the judge names it |
| D14-s2-81 | low, I5 | R12-GOV-scan-coverage | As the judge names it; the group owns bugclasses.json |

D14-s1-81 is a duplicate of #4462 and is triaged as `merge` into R12-SEAM-cycle-lifecycle, which owns that issue. What the judge adds to the issue is a carry there. No group is added, no size changes, and no `after` list changes.

- R12-GOV-metrics lists two more files, `r12_d14_gh_inputs.py` and `r10_rca_flush_dispatch.py`. The second is also in R12-GOV-scan-coverage. The two edits are apart, so there is no edge: the one that merges second re-measures, and both briefs say so.
- D14-s2-82 is a late member of N-restart, whose roll-up #4760 is in R12-SEAM-learners-admission. The roll-up entry now says that #4760 closes only after R12-SEAM-learners-admission-F has merged too.
- R12-CATCHUP-D14-M3M4 is done, as on the live roster. It leaves the objective block, with the 14 edges that led to it.

**Counts.** 1048 finding ids became 1053. The 444 issues are the same. The roster holds 135 groups, 89 open. `REGISTER-r12.json` holds 1061 rows. No id is in two groups.

**Time.** `replan.py --roster-file <roster> --coordinator-cap 3 --start 2026-12-24T01:30:00Z`, run in this branch's checkout on both rosters. The start is the one of the entry above, so that only this addition moves a figure:

| roster | closure | batches | stamps |
|---|---|---|---|
| before (7f2d990d) | 01-04T03:00Z | 69 | 22 |
| after (this commit) | **01-04T03:00Z** | 68 | 21 |

The start and finish of every open group are the same in both. The batch that goes is the finder pass itself. The first row reproduces the published projection. At coordinator cap 2 the critical path is still 242.82 h and the closure still 2027-01-07T08:08Z.

**Checks.** `plan_audit.py objective-check` over a local commit of this directory on main d46b45d3: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. `brief_lint.mjs` on the roster reads the same 20 errors before and after. No finder harness, suite, `prepr` or mutation run was made: the figures of the findings are the judge's. This move has no plan review yet.

**For the orchestrator, not changed here**

- R12-SEAM-learners-admission-F is not on the live roster yet. Its new finding needs the group there.
- The body of #4843 says `Closes #4760`. That line has to go before its merge: D14-s2-82 is still open then.

## Revision 15 (2026-12-24): the owner's plan revision 4

Asked for by tvofi on 2026-12-24 (R12-OWNER-PLAN-REV4). It starts from plan revision 3 (`db1021c4`) joined with the two later commits of `plan/r12` (`7970d0d1`). Where it differs from the text above, this section is right. The plan review `plan-verdict/r12-rev4` 9389e6ec asked for three text edits, which are made here: the half-speed dates, the stop dates of M6 and the share of the copies. Execution goes on by the earlier revision until this one is approved.

### For tvofi

- **Recommended: version A.** One structure move is added, off the coordinator and off the critical chain. The projected closure does not move: 2027-01-02T11:30Z, with the target at 2027-01-04T05:19Z.
- **The score target of +22.7 is reached only with that move:** +27.0 predicted with it, +21.8 without. The judge's rough 17.6 did not count copies that work in the batches has already removed.
- **The 40 % limit for one arm will not be met.** Copies supply 77 % of the gain: they go from 9 to 1, which is 20.73 of 27.04 (71 % without the added move). To meet the limit, all other arms together would need to give 31; they give 6.3. No sound move is that large, because the other high-priced arms already read 0. Your ruling of 22 December (option c) accepted the miss when the share was 66 %. Approving this plan confirms it at 77 %.
- **The date is not safe at half speed.** Then the round closes on 11 January, a week after the target, with or without this proposal, and the added move goes to round 13 by its own stop dates.
- **Two high findings had no live group.** #4867 merged the Process Flow work with D4-s1-01, D4-s1-02 and D4-s3-03 still open. They are now in R12-OWNER-PROCESS-FLOW-CARD.

Open for you, neither blocks the plan:

1. **D10-s1-01** asks to remove the setting for the optimization interval. That removes a working setting, so no group builds it without your ruling. The plan's advice is to keep the setting and close the finding.
2. **#4611** asks for two stricter settings on main's branch protection (strict checks and last-push approval). Each costs time at every merge. It sits in R12-CLASS-CLOSE-GOV until you choose.

### Inputs

| input | read at |
|---|---|
| judge's ruling | `study/archscore/judge` 624787ea, the final one; c79a2ad7 is its earlier commit |
| issues and pull requests | 2026-12-24T14:34Z: 268 open issues, 17 open pull requests |
| live roster | `handoff/audit-r12-roster` 24f6fe7892; its tip 039a4811 changes 8 lines of the same file and was not folded in |
| main | 4230235afb |
| batches | A aae53e53, B c0b4ac45 (next), C f1745e2e (next, which also starts batch D: no ref of that name exists) |
| solve pipeline design | `design/r12-move-m2-solve-pipeline` 4c03bf2c |

Every open issue, open pull request and register id has a group or a reason: `REV4-PLACEMENT.md`. The one issue without a group is #3394, the programme record.

### The score

Read with `score.py --diff` from the fork 3b7bae2f98. The scorer on main is the fork's own, unchanged, and is the one the round is read by (ADR-R12-021). The second column is #4862 with the judge's counters applied, recorded beside it.

| tree | official | with the corrected counters | basis |
|---|---|---|---|
| main 4230235a | +10.61 | +7.43 | measured |
| batch B, next | +12.69 | not finished | measured |
| batch C, next | **+15.10** | **+11.91** | measured |
| + #4871 and M3's P4 (copies 4 to 2) | +21.68 | +18.49 | measured together on batch C, with P2 re-cut in the place of #4871: +6.58 under both scorers |
| + M2 P3 | +21.82 | +18.63 | the design's prototype |
| + the new move M6 | **+27.04** | **+23.85** | counted bound |

The last three rows are the formula applied to the counters; it gives the two batch C figures exactly.

- **Not admissible today.** Main reads WORSENS: `coord_footprint` is 2516 against 2515 at the fork. Batch B already brings it under.
- **If M6 falls out, the round misses the target by 0.9.** M4 and M5 aim at 0.89 together, without a prototype, so they are not counted on to close it. The miss is then recorded; no other move is pulled in for the number.
- **A gain that must not be claimed.** The corrected counters show two shared writes, both at the last line of `draw_range.update_floor`, worth +8.63 if they went. That function is only called by `DrawRange.observe` on its own object, so the owner already does the writing. Making it a method would earn +8.63 and change nothing. It is recorded for R12-ARCHSCORE-COUNTERS (#4862) as a false count, and a reviewer reads such a change as `metric-gamed`.
- **Private names across modules** (6 left, up to +2.81) are three helpers of one to three lines. Renaming them public is one of the judge's known games. No move is planned.
- **#4915** reads 7 more footprint statements under the corrected counters, 4 in the study's first reading. Its seat explains the number.

The gate still holds per pull request, and nobody is credited for the score alone.

### What round 12 has taught

| fact | consequence here |
|---|---|
| Of 16 merged round-12 pull requests with production code, 9 edit `coordinator.py`; the card and the texts follow with 5 | the new move edits neither |
| A pull request on `coordinator.py` stayed open 20 h at the median, 44 h at most (9 of them, opened to merged) | no added coordinator slot in version A |
| #4807 needed 4 review rounds; #4843 had 3 reviewed heads. #4853 met 10 conflicting merges. #4854 was rebuilt three times | work in flight is not re-cut |
| Review counts exist for 14 of 68 merged pull requests | "which groups were re-cut most" is read from the refs, not measured |
| Two fixes caused reds that others inherited (#4812, #4824). One caused a wrong help text: #4914 makes an idle step write the hot-water mode, carried by R12-TEXT-product-strings | texts keep following behaviour |
| Merged groups left findings with no open holder: 3 in #4867, 1 in #4855 | at each merge, compare the group's ids with the body before the group is set to done |

### Faults and the module that should own the rule

A class gets the move that removes its cause. Where a group in flight already does that, nothing is added.

| class of open faults | owner of the rule | what cures it |
|---|---|---|
| readers that each check range, finiteness and age (P1, N-no-expiry) | `inputs.py` and its codecs | M1, in batch C; R12-SEAM-inputs-freshness-F |
| a write that belongs to an older step (N-stale-step-actuation, N-record-before-send) | the step's writer | R12-SEAM-actuation-step in batch A, then M2 P4 |
| tasks and holds that outlive the entry (N-untracked-task, N-unreleased-hold, N-restore-race) | the ordered unload | R12-SEAM-cycle-lifecycle, then -actuation-release-F and -actuation-lifecycle |
| the saving and the settle-up computed on two paths | one solve frame in `optimizer.py` | #4871, R12-SEAM-solver-tank-credit, then **M6** |
| option ranges that differ between the flow and the services (D7-s3-03, D4-s2-01) | one option table | M3, then M4 |
| learners that read a confounded value (N-confounded-learner) | the one admission rule | R12-SEAM-learners-admission-F and -sysid-F, both in a batch |

### What is added

| move | removes or prevents | score | size | after | coordinator slots | delays | what stops it |
|---|---|---|---|---|---|---|---|
| **R12-MOVE-M6-SOLVE-FRAME** (ADR-R12-053) | the next fault made on one of the two solve paths only; no open id | +5.22, counted bound | L, design first | SEAM-solver-tank-credit, NZONE-SOLVER, MOVE-M3 | 0 | nothing on the chain; it takes a design seat and one long review | R12-NZONE-SOLVER not merged by 2026-12-29T00:00Z; any of its own dates missed (design approved by 2026-12-29T12:00Z, handoff by 2026-12-30T18:00Z, merged by 2026-12-31T18:00Z); a flag per path, one differing plan bit, or a slower solve. It then goes to round 13 and the five groups that wait for it are released, without a new plan |

M6 is planned on its own merit, as the owner's words of 24 December allow: this round's solver groups change both paths for one rule. That fewer copies mean fewer faults was tested and not shown, so no fault count is promised.

### What is dropped, merged or moved

- **M3 shrinks from seven prototypes to one.** On batch C, P1, P3, P5, P6 and P7 are already in the tree through other groups, and #4871 removes the pair P2 was cut for. P4 is left, re-cut as `prototypes/rev4_p4_tariff_rule.patch`: the guard and the excess rule of the scalar and the batch charge get one owner. Of 7,088 recorded outputs, none differs. The two correctness findings D7-s3-02 and D7-s3-03 also remain.
- **#3768, #3789 and #3790 are already fixed on main** and only owe their close. Measured today: 0 of 20 loads open, 0 leaf seams, 0 rigs that charge a cold tank, and each harness still reports a planted fault. They go to R12-CLASS-CLOSE-PRODUCT with those numbers.
- **#4792 and #4793** go to R12-GOV-metrics (the bot reads both below their threshold), **#4611** to R12-CLASS-CLOSE-GOV.
- **D4-s1-01, D4-s1-02, D4-s3-03** go to R12-OWNER-PROCESS-FLOW-CARD, and the left meter read of #4490 to R12-SEAM-inputs-freshness-F.
- **Ids the live roster does not list.** The plan places findings that 17 open groups' lists on the live roster lack. For R12-SEAM-solver-objective (5) and R12-SEAM-test-barriers (6, one of them high) no text of the roster names them at all. The live roster also holds 78 ids or issues in two groups. The roster of this revision has each once.
- **Unbuilt, by name:** D10-s1-02 and D12-s2-02 have no published section and stay open carries of R12-SEAM-entry-config-F. D10-s1-01 has one and waits for tvofi.
- **Looked at and refused: the two layer faults** (`snapshots.py` and `setpoint_check.py`, which round 11 kept by decision). The prototype moves about 850 lines of the store's schema for +0.59. The second half also changes the coordinator and raises its footprint by 4, which the gate refuses. The first half is a proposal for round 13.
- **Looked at and refused: the last counted pair**, `simulate_trajectory` and `simulate_trajectory_with_dhw` in `thermal_model.py`. The two share four set-up statements and the return; their loops differ. Moving the set-up would read +8.93 and remove no rule, so no seat takes it for the number.
- **Looked at and refused:** splitting the text groups into a part before and a part after the zone work. It closes the round 11 h later (2027-01-02T22:22Z), because each split adds a review.

### Order and time

`replan.py --coordinator-cap 3 --start 2026-12-24T15:00:00Z`. "Half speed" doubles every duration in hours of `durations.json`, the tables by size and class included. The first row is the live roster at 039a4811; at 24f6fe7892 the same command reads 2027-01-04T10:42Z.

| roster | closure | critical path | at half speed |
|---|---|---|---|
| live roster as written | 2027-01-03T22:59Z | 246.0 h | 2027-01-14T05:02Z |
| today: the same, with the delivery states read on origin | 2027-01-02T11:30Z | 210.5 h | 2027-01-11T06:05Z |
| **version A**: today + M6 | **2027-01-02T11:30Z** | 210.5 h | 2027-01-11T06:05Z |
| version B: A + the learners' step + the store schema | 2027-01-02T15:22Z | 214.4 h | 2027-01-11T13:45Z |

- **Critical chain:** SEAM-store > NZONE-SCHEMA > NZONE-PHYSICS > NZONE-SOLVER > NZONE-CYCLE-SURFACE > NZONE-CARD-DOCS > TEXT-docs-mechanics > TEXT-verify-strings.
- **The states matter more than any move here.** 20 groups have their head in a batch and 9 more are handed off or in an open pull request; the live roster calls most of them in progress. The model still prices their review rounds.
- **M6's design is not priced.** The model has no hours for a designer. The seat can start now, since M6 itself starts on 12-27, and M6 has about 31 h before it would move the closure. Its own dates keep it inside the target: design approved by 2026-12-29T12:00Z, handoff by 2026-12-30T18:00Z, merged by 2026-12-31T18:00Z. A merge at the last of them closes the round at 2027-01-03T20:12Z, 9 h before the target. When one is missed, M6 goes to round 13 and TEXT-comments-production, TEXT-docs-mechanics, TEXT-comments-tests, TEXT-dev-docs and CLASS-CLOSE-GOV no longer wait for it.
- **Coordinator cap:** at cap 2 version A closes at the same time, because the cap counts new starts only and most holders have been built.
- **At half speed nothing in this plan holds 4 January.** The chain is the zone work and its texts, and no planned move shortens it. The first two links are due at 2026-12-25T21:30Z. If they end after 2026-12-26T03:30Z and the rest runs as slowly (1.2 times the assumed hours), the target is missed; if only they slip and the rest runs at the assumed speed, they have until 2026-12-27T15:00Z. Past the first of these times the choice is tvofi's: move the date, or close the zone work's card and documentation part in round 13.

**The two versions.** At the assumed speed neither passes the date.

- **Version A** holds the date and reaches the score target.
- **Version B** adds the store schema above and the one further move the solve pipeline's design names: the learners' state and order to an owner outside the coordinator (35 methods, 1,388 lines, 418 statements, counted and not prototyped). The two cost 4 h at the assumed speed and 8 h at half speed, one coordinator slot, and an XL design. They buy at most +1.65 and about a sixth of the coordinator's counted statements. **Not recommended for round 12:** it edits the methods R12-NZONE-LEARNER and R12-SEAM-learners-admission-F are changing now. It is a proposal for round 13.

### Waves

1. **Now:** batches A to D as they stand, and #4862. Dispatch at once: the design seat of M6, R12-GOV-ledger-tools and R12-OWNER-PROCESS-FLOW-CARD, which now carries two high findings.
2. **After batch B:** solver-dhw-legs, then #4871 and R12-SEAM-solver-tank-credit with no stamp between them; M3.
3. **After batch C:** cycle-lifecycle, then M2 P4 and P3; NZONE-SOLVER, then NZONE-CYCLE-SURFACE; M6 when its design is approved.
4. **Texts and closures**, as before. TEXT-comments-production, TEXT-docs-mechanics, TEXT-comments-tests, TEXT-dev-docs and CLASS-CLOSE-GOV also wait for M6, until it merges or one of its dates is missed.

`coordinator.py` keeps the order of the entries above; this revision adds no holder.

### Seats that must be told

| seat | text |
|---|---|
| R12-MOVE-M3-DUPLICATION | Build only P4, D7-s3-02 and D7-s3-03. P1, P3, P5, P6 and P7 are already on batch C, and #4871 removes the pair of P2. P4 is re-cut on `plan/r12` as prototypes/rev4_p4_tariff_rule.patch: run the row-parity pins, the structure budgets and the stress lane, which the plan did not. |
| #4871 (R12-SEAM-solver-objective) | Your diff removes the objective pair. Keep it: M3 no longer builds P2. The live roster does not list your findings D0-s1-02, D0-s1-03, D0-s3-02, D2-s3-06 and D7-s2-06: say in your body what became of each. |
| R12-SEAM-test-barriers | The live roster does not list D3-s1-01 (high), D3-s3-02 to -05 and D9-s3-03. They are yours. Build each or name it as left. |
| #4915 (R12-SEAM-learners-admission-F) | After the corrected counters merge, your diff reads 7 more footprint statements, not 4. Explain that number in your body. |
| R12-SEAM-entry-config-F | Do not build D10-s1-01: it removes a working setting and waits for tvofi. D10-s1-02 and D12-s2-02 have no published text and stay open by name. |
| R12-OWNER-PROCESS-FLOW-CARD (queued) | You also hold D4-s1-01 (high), D4-s1-02 (high) and D4-s3-03. Reproduce each first. |
| R12-SEAM-inputs-freshness-F | You also hold the ungated meter read that #4855 left of #4490. |
| R12-CLASS-CLOSE-PRODUCT (queued) | #3768, #3789 and #3790 are fixed on main. Run the three harnesses named in your carry at your base and close each with its number. |
| R12-ARCHSCORE-COUNTERS (#4862) | `draw_range.update_floor` counts as two shared writes, but only its own object calls it. Record it as known-open, or close it: turning it into a method would read +8.63 for nothing. |
| orchestrator | Set the 29 delivery states of this roster on the live one. Add the missing ids and drop the duplicates. Add M6 only after the plan is approved. Compare each group's ids with its merged body before it is set to done. Write the line for option (c) in RULINGS.md. When M6 misses one of its dates, move it to round 13 and drop its five `after` edges the same day. |

### Checks

`plan_audit.py objective-check` over a local commit of this directory on main 4230235a: OBJECTIVE PASS, 80 open groups ranked, output in `OBJECTIVE-CHECK.txt`. No register id lacks a group or a reason, and no finding or issue is in two groups. `PROJECTION-r11.json` is version A. After the edits the plan review asked for, the check was repeated the same way: OBJECTIVE PASS, and every date of the projection is unchanged.

### Not run

No suite, `prepr`, mutation run or finder harness was run on this branch: it holds plan files only. The figures of merged groups' findings rest on their pull requests' bodies, and "not named in the body" was found by searching for the id. For the P4 patch, `tests/structure.py` and `tests/features_plan.py` were started and ran out of time (the second after 76 passes and no failure); `tests/features.py` was not run. The corrected scorer did not finish on batch B.

### Deviation, 2026-12-24: cycle-surface part 1 no longer waits for M2 part 3

R12-NZONE-CYCLE-SURFACE part 1 no longer waits for M2 P3: whichever lands second moves the one call (deviation from design 75477dff, by=orch 2026-12-24).

### Deviation, 2026-12-24: grouped houses take the implicit step, not bit for bit the ungrouped one

`ADR-R12-033`'s parity bullet is replaced in `ADRS.md` (by=orch, on an independent recommendation; measured by the fixer and the reviewer separately). A house that stores no zone groups keeps the explicit step to the last bit; a house that stores groups takes the implicit step.

### Deviation, 2026-12-24: no release lets a user store zone groups before the zone solver

No release lets a user store zone groups before R12-NZONE-SOLVER is in the same release: without it the shown savings fall by 35 % (10.30 against 15.96 SEK, measured at 1309758f; with the solver head 16.25). R12-NZONE-CONFIG-FLOW is after R12-NZONE-SOLVER (by=orch); the after-edge is carried by the roster on `handoff/audit-r12-roster`, not by `PLAN.json` here.

### Deviation, 2026-12-24: only a field the form showed can be emptied (R12-MOVE-M4-OPTIONS-SCHEMA)

Design 843b3cb9b29b is approved (12c389e1). Its open decision is ruled yes and built in part 2: only a field the form showed can be emptied, so turning a switch on never empties a stored sensor. A named behaviour change in the release note; the COP map exception is said in the field's own help too (by=orch).

## Revision 17 (2026-12-25): the removal groups of the special-cases judge, after their plan review

**Revision 20 goes before this section:** the stop dates, the yardstick, the round-13 placements of P13, P14 and R13-ONE-ENGINE, and the closure dates below are void.

Asked for by tvofi's order of 2026-12-25. This section replaces Revision 16 (f4a1d9937b), which its plan review sent back (`revise`, 6d0a99b1d6). It starts from `plan/r12` f35866216b and the verdict at `audit/r12-special-cases-judge` b752a0e03207. It adds the removal groups and changes no other group but the three named under "Other rows". The shape is ADR-R12-054. No plan review has read this revision yet.

### For tvofi

- **The removals move the closure by 5.5 h, to 2027-01-01T14:20Z.** Without them the replay closes at 2027-01-01T08:47Z. The target is 2027-01-04T05:19Z. The process view (P17) sets the new date. Without P17 the move is 3.2 h.
- **15 of the judge's 17 groups stay in round 12.** P13 and P14 go to round 13 now. The judge finds no loss in waiting for either.
- **P17 needs your word on pictures** of the process view before and after. It is planned to start on 2026-12-27T20:27Z. Each hour of waiting after that moves the closure by an hour. Without an answer by 2026-12-29T11:00Z it goes to round 13.
- **The yardstick for P09, P11 and P17** is the coordinator's: if the replay with one of them passes 2027-01-03T05:00Z, that group goes to round 13 the same day.

### The groups

Merges are the replay's, at cap 2 and with the built stages. A seat that starts on a batch's head merges after that batch. D1, D2 and F are the batches, "head" is the published branch and "merge" is its merge to main.

| group | what | files | size | fixer | starts from | state | merges |
|---|---|---|---|---|---|---|---|
| P01 | Phantom hot-water draw | `dhw_learning.py` | S | sonnet | main | started | 12-26T12:09Z |
| P02 | Zone records and learner | `zone_groups.py`, `zone_learning.py` | S | sonnet | head of D1 | started | 12-26T18:55Z |
| P03 | Hot-water run | `duty_switch.py`, `dhw_start.py`, `cycle_draw.py`, `pump_arbiter.py` | S | opus | merge of F | waiting | 12-27T12:25Z |
| P04 | Arbiter | `pump_arbiter.py`, `coordinator.py` | S | opus | merge of F, P03 | waiting | 12-28T14:20Z |
| P05 | Stored data and worker pipe | `store.py`, `worker_pipe.py`, `price_tiles.py` | S | sonnet | head of D1 | started | 12-26T18:55Z |
| P06 | Experiment gate and cycle length | `sysid.py`, `accuracy.py`, `fabric_learning.py`, `coordinator.py` | M | opus | merge of D1, P07 | waiting | 12-28T04:31Z |
| P07 | Grid fee and ledger | `grid_fee.py`, `ledger.py`, `scenario_savings.py`, `price_model.py`, `coordinator.py` | M | opus | main | started | 12-26T17:46Z |
| P08 | Batch D solver | `optimizer.py`, `dhw_charges.py`, `zone_solver.py`, `fd_gradient.py`, `dhw_planner.py` | M | sonnet | head of D2 | waiting | 12-28T09:30Z |
| P09-SHORTFALL | One reading of the hot-water shortfall | `optimizer.py`, `dhw_planner.py` | S | opus | handoff of P08 | waiting | 12-28T21:07Z |
| P09 | Solver leftovers | `optimizer.py`, `dhw_planner.py`, `duty_legs.py`, `dhw_charges.py` | M | sonnet | handoff of P08 | waiting | 12-29T05:09Z |
| P10 | Peak tariff | `tariff.py` | S | opus | merge of D2 | waiting | 12-28T20:10Z |
| P11 | Plant model | `thermal_model.py`, `valve_store.py`, `heat_energy.py`, `zone_physics.py`, `away.py`, `optimizer.py`, `cop_law.py`, `wood_fuel.py`, `topology.py`, `process_plant.py`, `heat_curve.py` | M | sonnet | head of D2 | waiting | 12-28T09:30Z |
| P12 | Power switch | `off_restore.py` | S | opus | merge of F | waiting | 12-27T14:04Z |
| P13 | Arms only tests reach | `coordinator.py`, `inputs.py`, `freq_control.py`, `entry_tasks.py`, `solve_gate.py` | M | sonnet | merge of F, P04, P06 | to round 13 | round 13 |
| P14 | Setup and services | `config_flow.py`, `entry_config.py`, `settings_index.py` and 12 more | M | opus | merge of the setup flow and M4 | to round 13 | round 13 |
| P15 | Plan record | `plan_breach.py`, `issued_forecasts.py`, `debugger.py`, `manual_plan.py` | M | sonnet | main | started | 12-26T17:46Z |
| P16 | Card lists | `heatpump-optimizer-card.js`, `fuse_advisor.py` | M | sonnet | merge of F | waiting | 12-27T20:27Z |
| P17 | Process view | `heatpump-optimizer-card.js`, `process_plant.py` | L | opus | P16, and tvofi's word on the pictures | waiting | 12-29T07:33Z |

- **Sizes** are this plan's reading: S up to about 60 lines held, M above that or where coordinator methods are rewritten, L for P17. Every reviewer is opus.
- **P09-SHORTFALL** is cut out of P09. It keeps its edges into the closing groups when P09 leaves for round 13.
- What goes, the patch, what a user loses and the proof stand in each group's brief in `r11/wave-r12-groups.json`. The file lists of P08, P11 and P14 now agree with the rows of `decisions.tsv`.
- Batch F takes in batch D1. On the live roster the groups that wait for F also wait for R12-OWNER-POWER-SWITCH-ON-STOP, which this plan's roster does not hold.

### Other rows

- **R12-OWNER-SPECIAL-CASE-AUDIT is done**, delivered by the judge.
- **R12-TEXT-comments-production and R12-CLASS-CLOSE-PRODUCT** wait for the 16 rows that stay in round 12.
- **R12-NZONE-CONFIG-FLOW waits for P02.** The judge's order asks for it. It costs nothing at the closure.
- **R13-ONE-ENGINE is a round-13 row**: one engine for every house. It needs D1, D2 and the setup flow merged, and the CPU time has to come down first: 1.19 to 1.97 times today's in the judge's runs.
- The combi list of the verdict is owned by R12-OWNER-COMBI-LAYERED (Revision 20). The zone-flow condition goes to the review of the setup flow, as the judge carries it.

### Stop dates and the yardstick

| group | seat started by | handoff by | merged by | yardstick |
|---|---|---|---|---|
| P09, P11 | 2026-12-28T06:00Z | 2026-12-29T02:00Z | 2026-12-29T18:00Z | yes |
| P17 | 2026-12-29T11:00Z, with the pictures answered | - | 2026-12-30T22:00Z | yes; these dates are derived from it |

- **The yardstick:** if the closure of `simplify_replay.py` with the group passes 2027-01-03T05:00Z, the group goes to round 13 the same day. Read the arm "plan", which prices built stages as built. The arm "stages as written" passes it today for that reason alone.
- **How the dates of P17 follow:** in the arms the closure comes 78 h 47 min after the text group starts. The yardstick is therefore met while the text group can start by 2026-12-30T22:13Z, which is the latest merge of P17. P17 takes 35.1 h from its start.
- **A missed date** sends the group to round 13 the same day. Its edges into the two closing groups are dropped, without a new plan.
- **A merge of P09 or P11 on their last date** closes the round at about 2027-01-02T00:47Z, inside the yardstick. That is 10.5 h later than planned.
- **P08 has a latest start.** A start by 2026-12-26T19:00Z costs nothing beyond P17. After 2026-12-28T10:00Z the shortfall reading behind it passes the yardstick, and the orchestrator puts that to tvofi. Both are arithmetic from the replay's durations: 34.0 h for P08, 25.9 h for the reading.
- **P13 and P14 read `deferred`.** P14's old dates could not be kept: M4 is not reordered, and P14 would have merged after it.

### Order in shared files

Not edges: the one that merges second joins the other's lines.

| file | order |
|---|---|
| `coordinator.py` | D1, F, P07, P06, P04 |
| `optimizer.py` | D2, R12-MOVE-M6-SOLVE-FRAME, P08, P11, P09-SHORTFALL, P09 |
| `dhw_planner.py` | D2, P08, P09-SHORTFALL, P09 |
| `config_flow.py` | the setup flow, R12-MOVE-M4-OPTIONS-SCHEMA |
| `ledger.py` | F, P07, D2 |
| `debugger.py` | F, P15 |
| `manual_plan.py` | P15, D2 |
| `process_plant.py` | P11, P17 |
| the card | F, R12-NZONE-CARD-DOCS, R12-OWNER-CARD-MODULES, P16, P17 |

M6 goes before P08 because it is built and reviewed. The replay has them 1.3 h apart, so a change of places costs nothing.

### Closure before and after

`simplify_replay.py` puts these rows on the live roster at 9a5ad78702 and starts at 2026-12-25T18:00Z. "Half speed" doubles every duration in hours. It differs from Revision 16's replay in two ways:

- **D2 is priced as built.** R12-SEAM-solver-objective and R12-SEAM-solver-tank-credit are inside its head (1d8f7cf7 and 39aa1f39 are ancestors of 4a44a6f3), whatever their rows say. The other built groups are priced as before.
- **A stacked group cannot merge before its batch.** Its merge is the later of its own work and a review round after the batch.

| roster | cap 2 | cap 3 | half speed, both caps |
|---|---|---|---|
| **before** | **01-01T08:47Z** | **01-01T08:47Z** | 01-07T21:37Z |
| **this plan** | **01-01T14:20Z** | **01-01T14:20Z** | 01-08T08:42Z |
| without P17 | 01-01T11:56Z | 01-01T11:56Z | 01-08T03:56Z |
| without P09 | 01-01T14:20Z | 01-01T14:20Z | 01-08T08:42Z |
| without P11 | 01-01T14:20Z | 01-01T14:20Z | 01-08T08:42Z |
| without P09, P11 and P17 | 01-01T08:47Z | 01-01T08:47Z | 01-07T21:37Z |
| P08 and those behind it start when D2 has merged | 01-02T20:56Z | 01-02T20:56Z | 01-10T21:56Z |
| P11 starts when D2 has merged | 01-01T14:20Z | 01-01T14:20Z | 01-08T08:42Z |
| every stacked seat starts when its batch has merged | 01-02T20:56Z | 01-02T20:56Z | 01-10T21:56Z |
| this plan with P13 | 01-02T07:04Z | 01-02T07:04Z | 01-09T18:10Z |
| before, D2's two groups as in progress | 01-02T01:57Z | 01-02T01:57Z | 01-09T07:57Z |
| this plan, D2's two groups as in progress | 01-02T01:57Z | 01-02T01:57Z | 01-09T07:57Z |
| live roster, stages as written, before | 01-04T11:15Z | 01-04T11:15Z | 01-14T02:33Z |
| this plan, stages as written | 01-06T16:02Z | 01-05T04:41Z | 01-18T12:08Z at cap 2, 01-15T13:25Z at cap 3 |

- **The end of the critical chain with this plan** is batch F > P16 > P17 > TEXT-comments-production > CLASS-CLOSE-GOV. P16 is on it, so a late P16 moves the closure too.
- **Margins to the start of the text group** (2026-12-29T07:33Z): P09 2.4 h, M4 5.6 h, P09-SHORTFALL 10.4 h, P10 11.4 h, P04 17.2 h, P08 and P11 22.1 h. Margins to their last merge dates: P09 12.9 h, P11 32.5 h.
- **At half speed the closure is past the yardstick without any removal.** The yardstick reads the plan's own durations.
- **On the newest live roster** (0761e87e78, start 2026-12-25T19:00Z) the replay closes at 01-01T09:47Z before and 01-01T15:20Z with this plan: the same 5.5 h.
- **Not priced:** the rebase when a batch head moves, the wait for the pictures of P17, and the time a removal takes when a proof fails.
- **This plan's own record** (`PROJECTION.json`, cap 2, start 2026-12-24T15:00Z, the older stages of Revision 15) closes at 2027-01-03T03:44Z, as in Revision 16. In those stages P16 and P17 wait for groups of batch F that are not begun. `PROJECTION-r11.json` is the same roster at cap 3 and reads the same closure.

### What the review's points became

| point | answer |
|---|---|
| 1, the closure and D2 | D2 priced as built; the 5.5 h stated; P17 stays, with the yardstick as its stop |
| 2, P14 | to round 13 now; M4 keeps its place |
| 3, impossible merge dates | the replay has the limit; table and margins corrected, P02 and P05 too |
| 4, P11's row | `optimizer.py` and five more files added, `optimizer.py` as a hot file |
| rulings: P09 | own row for the shortfall reading, on opus; the rest has P11's dates and the yardstick |
| rulings: P08 and P11 on D2's named head | P08's row carries its latest start |
| notes | file lists of P08 and P14 completed; the joins of P07 and P15 are in the shared-file table; P16 named on the chain |

### For the orchestrator, not changed here

- After approval: append the 18 rows, R13-ONE-ENGINE and the edges above to the live roster, with R12-OWNER-POWER-SWITCH-ON-STOP added to P03, P04, P12, P13, P16 and P17. Set R12-OWNER-SPECIAL-CASE-AUDIT to done and take its edges off R12-TEXT-comments-production and R12-TEXT-docs-mechanics.
- Set the built groups on the live roster to review, R12-SEAM-solver-objective and R12-SEAM-solver-tank-credit with them. Until then its own projection reads days later.
- Name D2's final head, then queue P08 and P11 on it. Queue P09-SHORTFALL and P09 when P08 hands off.
- At each merge read P09's and P11's dates and run the replay with `--live` and `--start` for the yardstick. `deferred` keeps a row in the closeout's list, so P13 and P14 have to be cut into the round-13 roster before then.

### Checks

`plan_audit.py objective-check --write` over a scratch commit of this directory on main 381da76e: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. `brief_lint.mjs` on the roster reads 0 errors before and after. No suite, `prepr`, mutation run or removal was run: this branch holds plan files only, and the figures of the removals are the judge's.

## Revision 20 (2026-12-25): nothing of round 12 is deferred, and the plan is optimized

tvofi's order of 25 December, relayed by the coordinator: "Do not defer work to round 13, even if it means delaying round closure. That is always the rule. But try to optimize the plan first". This section goes before Revision 17 wherever the two differ: its stop dates, its yardstick, its two deferred rows and R13-ONE-ENGINE are void. The shape is ADR-R12-055.

This is revision 19 (4391a3f63f) with every group of the live roster named, each with its reason, and all of them counted in the closing date: see "Groups of the live roster this plan had not named". Order, sizes and edges of the other rows are unchanged. No plan review has read revision 19 or 20.

Revision 19 was revision 18 (b6cb9ee3c9) with the corrections of its plan review (`revise`, 2e57dd341a) and the two late groups of the orchestrator's note of 25 December, R12-OWNER-ROUND-PLAYBOOK and R12-CLOSEOUT-CLEANUP. The review holds the order, the optimization and the closing date of revision 18; the two late groups came after it. Changed there:

- **R12-OWNER-COMBI-LAYERED is placed** and takes the place of R12-NZONE-COMBI-PLAN. It owns the judge's combi list and has a small part 0 that is released ahead of it.
- **P08 and P11** have the three groups of D2 as `after` edges.
- **P04** has the four files of P13 that were missing.
- **R12-CLASS-CLOSE-PRODUCT** carries the judge's unproven rows.
- **P17's date** is no stop date, and two open points are answered.
- **Two groups end the round:** the round playbook, and the cleanup as the last group of all. They moved the closing date by 49 h.

### For tvofi

**Out of date:** the closing date, part 0 of the layered store and the order of the setup flow are in Revision 21.

- **Round 12 closes on 2027-01-04T01:53Z in the projection, with everything back in it.** The target of 2027-01-04T05:19Z is not passed, but only 3 h are left.
- **The three groups at the end take 54 h of it**: the round playbook, the clearing of stale documents and the cleanup. Without them the round closes on 2027-01-01T19:39Z. The stale documents are new in the date and cost 5 h.
- **With only two coordinator slots the target is passed** by 47 h: 2027-01-06T04:40Z.
- **Without the optimization it closes on 2027-01-09T16:02Z**, 5 days and 11 hours past the target.
- **The date depends on seats starting at handoffs.** If each waits for a merge instead, the plan's own record, on the older stages of 24 December, closes on 2027-01-08.
- **The date is not safe at half speed.** Then it closes on 2027-01-13T05:48Z, 9 days past. If each stacked branch needs three review rounds after its base has merged, and not one, it closes on 2027-01-05T03:50Z, 23 h past.
- **D2 a day late** costs nothing with three coordinator slots and 20 h with two (2027-01-07T00:29Z). Two days late it closes on 2027-01-04T20:10Z with three slots, 15 h past the target.
- **Cold rooms with the combi option (v11.2.0)** get a repair of their own, R12-OWNER-COMBI-LAYERED-P0, released ahead of the new store model.
- **Two placements in round 13 are yours and stay there:** the building of per-room zones, and new tooling proposals under the instrument freeze.
- **Four things need your word.** The pictures hold the start of P17, the engine's CPU can hold a merge, and the texts of the playbook and of the stale documents hold the last group. See "Open for tvofi".

### What came back

Every row, carry, ruling or note on `plan/r12`, on the live roster at 62154548ad and in the judge's verdict that sent round-12 work to round 13, or out of the round.

| what was sent away | by | now |
|---|---|---|
| the judge's 127 merges, one engine for every house | judge, Revision 17 | **R12-ONE-ENGINE**, with its CPU condition as **R12-ONE-ENGINE-CPU**. R13-ONE-ENGINE is gone |
| P13, arms only tests reach | Revision 16 | built in **R12-SIMPLIFY-P04** |
| P14, setup and services | coordinator, Revision 17 | **R12-SIMPLIFY-P14**, on the head of M4 |
| P09, P11, P17 on a missed date or the yardstick | Revision 17 | no date, no yardstick |
| M6 on a missed date | Revision 15 | no date; its five edges stay |
| pump control part 2, #4402, #4403, #4747, and the carries of part 1b that need it | coordinator, 25 December | **R12-SEAM-actuation-feedback-P2** |
| emitter parts 2 to 4. No text sends them to round 13, but no row held them and no text or closing group waited for them | gap | **R12-OWNER-EMITTER-P2** and **-P3** (parts 3 and 4). Part 1 stays R12-OWNER-EMITTER-CONDUCTANCE |
| the state of a fan convector, "a later part of its own" | emitter design, section 4 | in R12-OWNER-EMITTER-P2 |
| Version B, the store's schema | Revision 15 | **R12-MOVE-M7-STORE-SCHEMA** |
| Version B, the learners' step | Revision 15 | **R12-MOVE-M8-LEARNER-STATE** |
| #4611, two stricter merge rules, "after the round" | orchestrator, 24 December | nothing to build: tvofi answered no on 25 December, and it is closed as not planned |
| a combi store with one small direct group (inbox, 25 December) | carry | **R12-OWNER-COMBI-LAYERED**, which absorbs R12-NZONE-COMBI-PLAN |
| the judge's combi list, 15 rows and the section "Combi store" | Revision 17, "the review of the combi store rebuild" | **R12-OWNER-COMBI-LAYERED** |

**Not deferred work, so not moved:**

- The second half of the layer faults (`setpoint_check.py`) is refused by the gate: it raises the coordinator's footprint by 4.
- D10-s1-01 is refused by tvofi. D10-s1-02 and D12-s2-02 are carries of R12-CLASS-CLOSE-PRODUCT, in this round.
- The judge ordered nothing for the rows marked UNPROVEN and for 520 rows that only keep a figure or a text true. `decisions.tsv` holds 139 UNPROVEN rows. Both counts in circulation are right: six of the 139 are in group COMBI and belong to R12-OWNER-COMBI-LAYERED, and the other 133 have no group. **R12-CLASS-CLOSE-PRODUCT** carries those 133 and states each one's disposition before the round closes.

**Placed in round 13 by tvofi, listed and not moved:**

| what | ruling | note |
|---|---|---|
| building one zone per room: R13-PER-ROOM-SOLVER-ALLOC, R13-PER-ROOM-ACTUATION-CLIMATE, R13-PER-ROOM-FLOW-CARD | orders of 21 and 25 December, as the live roster records them (R12-NZONE-* and R13-PREP-PER-ROOM-DESIGNS) | the designs are made in round 12. `adjoint_q_gradients`, `allocate_group_heat_qp` and `StepOperators.step_matrices` go with their first caller, which is this work (ruling of 24 December) |
| new tooling proposals | instrument freeze, 23 December (`RULINGS.md` on main): what the plan holds stays, anything new gets a local overlay and a round-end proposal | the eight findings that a later ruling of that day planned stay in round 12 |

### The rows

| group | size | fixer | the seat starts on | merges behind | merge in the projection |
|---|---|---|---|---|---|
| R12-OWNER-EMITTER-P2 | L | opus | handoff of part 1 | part 1, D2 | 12-28T22:54Z |
| R12-OWNER-EMITTER-P3 (parts 3 and 4) | XL | opus | handoffs of part 2 and M8 | part 2, M8 | 12-29T17:58Z |
| R12-ONE-ENGINE-CPU | M | opus | head of D2, now | D2 | 12-28T11:08Z |
| R12-ONE-ENGINE | XL | opus, design first | handoffs of emitter part 2, the CPU row, P11 and the layered store; its design at the approval of the layered note | those, emitter part 3, the setup flow, circulation planning | 12-30T13:45Z |
| R12-SEAM-actuation-feedback-P2 | L | fable, fresh design first | handoff of P04 | F, P04 | 12-30T20:37Z |
| R12-MOVE-M7-STORE-SCHEMA | M | sonnet | handoff of P05 | P05 | 12-28T15:55Z |
| R12-MOVE-M8-LEARNER-STATE | L | opus, design first | handoff of P06 | D1, P06 | 12-28T20:32Z |
| R12-OWNER-COMBI-LAYERED-P0 | M | opus | main, now | nothing; D2 only if it touches the same functions | 12-28T10:31Z |
| R12-OWNER-COMBI-LAYERED | XL | opus, design first, now | its design's approval, the merge of D2 and the handoff of P08 | D2, P08, part 0 | 12-28T23:12Z |
| P04 with P13 | M | opus | handoff of P03 | D1, F, P03 | 12-29T03:52Z |
| P14 | M | opus | head of M4, now | the setup flow, M4 | 12-28T15:24Z |

- **Files, briefs and proofs** are in each row of `r11/wave-r12-groups.json`. The six text groups and R12-CLASS-CLOSE-PRODUCT wait for all of these rows.
- **The other removal groups** keep Revision 17's content. Their starts change: P03, P12 and P16 on the head of F, P10 on the head of D2, P17 at the handoff of P16.
- **Sizes are this plan's reading.** Only M8 and the store's schema have a count behind them.

- **P08 and P11 merge behind D2** by their `after` lists now, as P10, the CPU row and emitter part 2 do. P02 and P05 need no edge on D1: it has merged (e404079adf).
- **P04** also lists `quiet_windows.py`, `running_signal.py`, `sensor.py` and `whatif.py`, where five of P13's 38 rows stand (D1-254, 265, 268, 317, 319).
- **P17** has no stop date. 2026-12-29T11:00Z is the time after which the closing date moves: each later hour of waiting for the pictures closes the round an hour later. In this replay the date moves a little earlier, from about 04:45Z; an answer after 07:15Z passes the target at cap 3, and one at 11:00Z closes on 01-04T09:01Z, 4 h past it. At cap 2 any answer between 12-28T20:00Z and 12-29T20:00Z closes on 01-06T07:58Z.

### The end of the round

| group | size | fixer | the seat starts on | merges behind | merge in the projection |
|---|---|---|---|---|---|
| R12-OWNER-ROUND-PLAYBOOK | M | opus | handoff of R12-CLASS-CLOSE-GOV, merge of R12-OWNER-MERGE-METHODS | both | 01-02T12:21Z |
| R12-OWNER-STATELESS-DOCS, the rest after part 1 | L | opus | handoff of R12-CLASS-CLOSE-GOV, merge of R12-TEXT-dev-docs | both, part 1 | 01-02T17:07Z |
| R12-CLOSEOUT-CLEANUP | M | sonnet | merge of every other group and the final text verification | all of them | 01-03T23:53Z |

- **The playbook** changes the round playbook and the section Round start of `dev/audit/README.md`, and nothing else. It is policy, so tvofi reads it before it merges. That wait is not priced, and each hour of it moves the closing date.
- **The stale documents** are the longer of the two and stand on the critical path; the playbook has 5 h of room. Both change `dev/audit/README.md` and the same check in `brief_lint.mjs`, so whoever merges second joins the other's lines. The group also edits `tests/README.md` after R12-TEXT-verify-dev has read it, so its own review reads that file again.
- **The cleanup is the last group.** It never starts at a handoff, because it archives and deletes the branches the others stand on. Its 31 h count in the closing date.
- **Alone:** without the stale documents the round closes on 01-03T21:07Z, without the playbook on the same date as now, without the cleanup on 01-02T19:07Z. If the stale documents start at the merge of R12-CLASS-CLOSE-GOV and not at its handoff, it closes on 01-04T20:18Z, 15 h past the target; if only the playbook does, on 01-04T15:32Z, 10 h past.

### The combi store

**Part 0, R12-OWNER-COMBI-LAYERED-P0.** In v11.2.0 a layered store with the combi option on and a pump mode entity leaves the rooms cold: the plan books the heat as hot water, the arbiter writes hot-water mode, and a pump whose own probe finds the top hot stands still.

- **Order:** released ahead of the rest. It has no edge on D2: the choice of mode is in `pump_arbiter.py`, where D2 at 4a44a6f3 changes no function. If the design plans the option as two ordinary tanks instead, the change is in the solver and part 0 goes behind D2. The closing date is the same either way.
- **Date:** the model hands out slots first come, first served, and merges it on 12-28T10:31Z. A seat that starts at once merges it at about 12-27T08:00Z (2 h for the design question, 18.7 h of work, 15.3 h of review).
- **Batch F** changes other functions of the same file. Whoever merges second joins the other's lines.

**The rest, R12-OWNER-COMBI-LAYERED**, owns the judge's combi list. What it may delete in the files of P08 and P09; the approved design decides:

| file | code | who |
|---|---|---|
| `dhw_charges.py` | `CAP_REPAIR_WORK` and the spent count in `repair_caps` (C4b) | P08 removes them; the layered group decides on what is left of `repair_caps` |
| `optimizer.py` | `_with_buffer_exo`, two rows of M11 | P09 leaves them; the layered group deletes or merges them |
| `optimizer.py` | `_tighten_buffer_caps`, three rows of M11 | P09: a separate buffer uses it too |
| `optimizer.py` | `_combi_flux_exchange`, `_COMBI_EXCHANGE_ROUNDS` (C6, six rows), `_combi_dhw_exo`, `_cycle_flux` | the layered group |
| `optimizer.py`, `dhw_planner.py` | the combi arm of the shortfall reading | the layered group; P09-SHORTFALL names it |

- **Outside those files:** C7b, the repeated outlet test and the combi floor's three call sites, in `thermal_model.py`, `valve_store.py` and `zone_physics.py`.
- **It must still show** the four behaviours the judge names: C2, C5, C7 and C9.
- **The engine stands behind it**, from the design on, because both change the store path in those three files.

### Groups of the live roster this plan had not named

Read at df365ea651: 190 groups, 46 of them not named here before, 35 of those unused reserves. The merges are the replay's at cap 3. "Counted" means that the closing date waits for the group.

| group | size | state on 25 December | why it is in the round | merge | counted |
|---|---|---|---|---|---|
| R12-OWNER-SLOW-DEVICE-FALLBACK | M | design approved at 93784b8e92, being built | tvofi's order of 24 December: on slow hardware a solve can be killed every time, and no new plan comes | 12-27T12:16Z | yes |
| R12-OWNER-CIRCULATION-PLANNING | L | fix review blocked at 0d93479e41: one supported house gets dearer (matrix row 7) | tvofi's order of 24 December: the plan switches the circulation pump, so a hot tank keeps its heat | 12-27T05:59Z | yes, with one more fix and review round (5.65 h) |
| R12-OWNER-DISINFECTION-CYCLE | M | fix review blocked at 2a6d5846fd, one repair first | tvofi's order of 25 December: a started disinfection must finish | 12-26T11:15Z, released with D2 | yes |
| R12-OUTSIDE-REPORT-LEARN-WHY | M | both parts handed off, both in review | an outside user's report: learning stays paused too long, and a reason is missing | 12-26T19:46Z | yes |
| R12-OWNER-BATCH-BUILDER | M | merge verdict at fd9bd9adc4; the head has moved to 3bd8e73bb3, which needs a verdict | tvofi's order of 25 December: a tool builds a batch where that takes no judgement | 12-26T08:46Z | yes |
| R12-OWNER-MERGE-METHODS | L | not started, waits for the batch builder and R12-LEDGERED-SURVIVORS | tvofi's order: compare the merging methods and decide on one. The last days' figures are added at the end of the round | 12-28T13:56Z | yes, before the playbook |
| R12-OWNER-STATELESS-DOCS, part 1 | S | ready; no seat had claimed it | tvofi, 25 December: "Yes, remove the Cursor copy of the rules". It starts on the tools batch and merges behind it, together with part 2 of R12-LEDGERED-SURVIVORS | 12-28T03:49Z | yes |
| R12-OWNER-STATELESS-DOCS, the rest | L | survey ready at 23fe5d9eac | tvofi's order of 25 December: clear stale, orphaned and dead documents, and make standing rules hold for any round | 01-02T17:07Z | yes, on the critical path |
| R12-OWNER-STATELESS-DOCS-P2-MOVES | M | job queued 26 December, after the part 1 moves | the records part of the approved cut: closed carries, built designs and spent ruling sections move to dev/archive | before the cleanup | yes |
| R12-TEXT-verify-dev | M | not started | plan move of 24 December: the last check of the comments in tests and tools and of the developers' texts | 01-01T07:18Z | yes |
| R12-TEXT-verify-strings | M | not started | the same move: the last check of the product's own words and their translations | 01-01T11:45Z | yes |
| R12-SEAM-structure-counters-F | M | merge verdict at cdd6d94230, waits for a batch | findings of the finder phase on the counters in `tests/structure.py` | 12-26T11:15Z | yes |
| R12-INSTR-STALE-STEP-PRECISION | S | merged, #4873 | the class check for stale steps counted calls that only shared a name | done | nothing left |
| R12-OWNER-HOME-PATH | S | merged, #4916 | tvofi's order: a push or post that names a private machine's home path is refused | done | nothing left |

- **R12-OWNER-MERGE-METHODS** was already named, as an edge of the playbook; its reason is new here.
- **R12-OWNER-COMBI-LAYERED** was already placed, under "The combi store". It merges on 12-28T23:12Z and is counted.
- **Sizes.** The live roster gives R12-OWNER-STATELESS-DOCS size L as a whole. The replay prices part 1 as S on top of that, so the end is not priced too low.
- **The extra round of circulation planning** costs nothing at three coordinator slots. With two the replay closes 17 h later with it, which is mostly the order of the queue.
- **The 35 reserves** were room for findings of the finder phase. That phase needed none, so they are closed unused, at stage `refused`, and cost no time: R12-RESERVE-02, R12-RESERVE-03, R12-RESERVE-04, R12-RESERVE-05, R12-RESERVE-06, R12-RESERVE-07, R12-RESERVE-08, R12-RESERVE-09, R12-RESERVE-10, R12-RESERVE-11, R12-RESERVE-12, R12-RESERVE-13, R12-RESERVE-14, R12-RESERVE-15, R12-RESERVE-16, R12-RESERVE-17, R12-RESERVE-18, R12-RESERVE-19, R12-RESERVE-20, R12-RESERVE-21, R12-RESERVE-22, R12-RESERVE-23, R12-RESERVE-24, R12-RESERVE-25, R12-RESERVE-26, R12-RESERVE-27, R12-RESERVE-28, R12-RESERVE-29, R12-RESERVE-30, R12-RESERVE-31, R12-RESERVE-32, R12-RESERVE-33, R12-RESERVE-34, R12-RESERVE-35, R12-RESERVE-36.

**R12-OWNER-ARCHSCORE-STUDY** is named in an owner order and is not on the live roster. Its row was written on 24 December (8a6727ba96) in a commit that never reached the roster branch. Where its work stands:

- **The study is done.** Three seats, a verifier and a judge; the ruling is `study/archscore/judge` 624787eac2. The second half of the order, a new plan revision, was revision 4 of the owner's plan ("Revision 15" here).
- **The build is #4921**, open at 08c3871890. It has a merge verdict and tvofi's approval at da51cdb5ff; one automatic commit has come after, which records the test closures again. At that head `nightly-status` was red and six checks were still running.
- **One repair is blocked.** On D2 the score tool from before the repair ran out of memory at 4 GB (09e68accbc). A repair that reads D2 in 24 s stands at 7b93bf2fde, not in #4921. It changes one recorded result of the tool's own tests, from "worse, refused" to "no change", and needs a ruling on that (`handoff-wip/r12-archscore-c15-memo`, `BLOCKED.md`). The file is code-owned, so tvofi reviews it.
- **Not in the closing date**, because it has no row. Its merge must come before the cleanup, which deletes branches.

### The optimization

`python3 -I dev/audit/rounds/round12/plan/nodefer_replay.py`, live roster df365ea651, start 2026-12-25T20:00Z, 20 slots. "Before" sets the returned rows one behind the other, each on the merge of the one before.

| roster | cap 3 | cap 2 | half speed, cap 3 |
|---|---|---|---|
| **before** | **01-09T16:02Z** | 01-09T16:02Z | 01-24T10:02Z |
| **this plan** | **01-04T01:53Z** | **01-06T04:40Z** | 01-13T05:48Z |
| this plan without the stale documents | 01-03T21:07Z | 01-05T05:44Z | 01-12T20:17Z |
| this plan without the three groups at the end | 01-01T19:39Z | 01-03T05:34Z | 01-08T17:21Z |
| this plan, circulation planning without its extra round | 01-04T01:53Z | 01-05T11:36Z | 01-13T05:48Z |
| this plan, each stacked branch takes three rounds after its base merges | 01-05T03:50Z | 01-07T09:14Z | 01-15T09:40Z |
| this plan (layered group in), D2 lands a day later | 01-04T01:53Z | 01-07T00:29Z | 01-13T05:48Z |
| this plan (layered group in), D2 lands two days later | 01-04T20:10Z | 01-05T23:20Z | 01-14T18:21Z |
| this plan, part 0 behind D2 | 01-04T01:53Z | 01-06T04:40Z | 01-13T05:48Z |

- **The review's corrections of revision 18 do not move the date.** Without the groups at the end it is 33 minutes later than in revision 18, because the live row of R12-CLASS-CLOSE-GOV has gained two carries.
- **At cap 2 D2 two days late closes earlier than on time or a day late**, because the coordinator slots reorder. The model is not finer than that.

**What each change saves**, read by taking it out of the finished plan. Alone it saves something else, because the changes lean on each other.

| change | without it | saves |
|---|---|---|
| **1. The closing chain starts on handoffs.** Texts, final checks, the two closing groups, the playbook and the stale documents start when the last row they wait for hands off. They merge after all of them, with one round that reads again what moved | 01-05T22:16Z | **44.4 h** |
| **2. Rows that need the coordinator are joined:** P13 into P04, emitter part 4 into part 3. Two slots and two reviews fewer | 01-04T21:31Z | **19.6 h** |
| **3. A row starts at the handoff of the row before it**, not at its merge | 01-04T20:09Z | **18.3 h** |
| 4. The removal groups start on the published heads of D2, F and M4 | 01-04T14:30Z | 12.6 h |
| 5. Order: M8 before emitter part 3 and the engine, the engine beside emitter part 3 | 01-04T02:34Z | 0.7 h; at cap 2 the round closes 9.6 h earlier without it |
| 6. What has a merge verdict lands with its batch after one round, as the verdict carries while the diff is unchanged | 01-03T22:16Z | nothing at cap 3, 3.6 h earlier without it; 10 h at cap 2 |

- **Rows 5 and 6 are inside the noise of the queue.** On the live roster of an hour before, row 6 read 45.8 h, and the only cause was another order of the same queue.

- **Differences under about 10 h are not reliable.** The model fills 20 slots and three coordinator slots first come, first served, so a small change can reorder the queue.
- **Critical path:** batch F's head > P03 > P04 > pump control part 2 > TEXT-comments-production > CLASS-CLOSE-GOV > the stale documents > the cleanup. The next is emitter part 1 > part 2 > part 3 > the engine; the engine merges 7 h before pump control does.
- **Refused: splitting the texts** into a part now and a late check. It closes 32.3 h later.
- **Edge dropped as a file neighbour only:** P13 behind P06. Whoever merges second joins the other's lines.
- **Solver chain:** D2, M6, P08, then P09-SHORTFALL and P09 at its handoff. P10, P11 and the CPU row start on D2's head beside it. The layered store starts at D2's merge and the handoff of P08, and merges behind both. None of them is on the critical path, so the order inside is free.
- **Coordinator, cap 3:** D1, F and circulation planning are built or running. New starts in order: P06, P04, M8, emitter part 3, the engine, pump control part 2, the texts.
- **Seats:** 12 fix, design and review seats ran at once at the median of the last 48 h, 18 at the 90th percentile and 24 at most, counted from the comms refs. The 20 slots of the model are therefore near the measured ceiling.

### What the projection does not hold

- **Designs are priced from this round:** 2 h, the median of 17 approved designs, and 10 h for the engine, pump control, M8 and the layered store, as the hard owner designs took 7.6 to 10.2 h. Pump control has failed four notes already, and a fifth failure is not priced. Nor is a layered design that fails its review.
- **Emitter part 1 waits 15 h for a slot in the model.** Its design was approved on 25 December (b6de15e71d), so the seat can start at once and take that time off the emitter chain. Circulation planning is priced as running.
- **Rebases are priced as one review round each.** The engine moves every golden plan, and that work is not priced.
- **The engine may miss its CPU condition.** Then it waits for tvofi's word, and the closing groups wait with it.

### Open for tvofi

1. **Pictures of the process view (P17)**, before and after. The order says no stop date, so it waits for the answer.
2. **The engine, only if its CPU cannot come down to today's:** accept the measured cost, or not.
3. **The playbook's text** (R12-OWNER-ROUND-PLAYBOOK): it is policy, so you read it before it merges, planned for 01-02T12:21Z.
4. **The list of stale and dead documents** (R12-OWNER-STATELESS-DOCS): the survey is ready at `audit/r12-stateless-docs` 23fe5d9eac. You see it before any cut, and it asks two questions: is Antigravity still in use, and is finished history that reads as current moved or only marked. You also read the policy text before it merges, planned for 01-02T17:07Z.

**Answered:** #4611, the two stricter merge rules: no; closed as not planned.

**Ruled by the orchestrator, `pending owner confirmation`, and it holds no start:** what counts as a worse row for pump control. Both arms run at the same six solve minutes, and a row is worse where the mean is above zero by more than its own error; the pairing rule is the same as everywhere else. It reads tvofi's words "beyond the null control's noise".

### For the orchestrator, not changed here

- **After approval:** add the eight new rows and P14 to the live roster, part 0 among them; put the edges and files of R12-OWNER-COMBI-LAYERED on its live row, whose carries stay; set P13 to absorbed, and take the void stop dates out of R12-MOVE-M6-SOLVE-FRAME. Reset the note of R12-SEAM-actuation-feedback that calls part 2 a round-13 carry.
- **The live roster is right now for the end of the round:** at df365ea651 R12-CLOSEOUT-CLEANUP has no edge on a round-13 group any more, and R12-OWNER-ROUND-PLAYBOOK has its row. After approval the cleanup's `after` list still needs the rows of this plan.
- **Two rows to add:** part 1 of R12-OWNER-STATELESS-DOCS as a row of its own, as its brief lets it start now while the row waits for R12-CLASS-CLOSE-GOV; and #4921, which has no row, so nothing makes the cleanup wait for it.
- **Edges this branch cannot hold**, because their groups are only on the live roster: R12-OWNER-EMITTER-CONDUCTANCE before its part 2 and the engine's circulation edge; R12-OWNER-POWER-SWITCH-ON-STOP before P03, P04, P12 and P16; and the owner groups emitter part 1, circulation planning, slow devices, the outside report and the disinfection cycle before the six text groups and R12-CLASS-CLOSE-PRODUCT. Today no text group waits for emitters, circulation or slow devices.
- **Start now:** part 0 of the layered store first; the design seats of the layered store, pump control part 2 and M8; R12-ONE-ENGINE-CPU, P08, P10, P11 on D2's head; P03, P12, P16 on F's; P14 on M4's. Emitter part 1 goes first; its design is approved.
- **The engine's design seat** starts when the layered note is approved.
- **No stamp** with the setup flow in it before R12-OWNER-COMBI-LAYERED has merged. In the replay that bars such a stamp from 12-27T03:58Z to 12-28T23:12Z. Part 0 is not barred: it goes out in the first stamp without the setup flow.

### Checks

- **The plan's own record is revision 19's, unchanged, because its roster is.** The groups that are only on the live roster are not in it; the replay above has them. It closes on 2027-01-08T03:18Z, 94 h past the target (`PROJECTION.json`, coordinator cap 2; `PROJECTION-r11.json`, cap 3, reads 2027-01-08T00:55Z). It prices the stages of 24 December and a start at each merge, because the roster has one `after` list and cannot say "start at the handoff". The replay above prices the live roster and the handoffs. The round holds its date only if the seats do start on handoffs.
- `plan_audit.py objective-check` over a scratch commit of this directory on main 659aa761a9: OBJECTIVE PASS, the same output as revision 19's, in `OBJECTIVE-CHECK.txt`. `brief_lint.mjs` on the roster there: 0 errors.
- `simplify_replay.py` gives Revision 17's figures at 4d904c63b5, not here: P04 is larger now.
- No suite, `prepr` or mutation run: this branch holds plan files only.

## Revision 21 (2026-12-25): the last corrections, and the closing date with them

This section goes before Revision 20 wherever the two differ. It applies the four points of the plan review of revision 20 (`revise`, 3d34479e18), the deviations of 25 December and two new owner groups. No review round follows it. tvofi has ruled that no work is deferred, also when the closing date moves. The shape is ADR-R12-056.

### For tvofi

- **The target is passed.** Round 12 closes on **2027-01-04T20:54Z** in the projection with three coordinator slots. The target was 2027-01-04T05:19Z, so that is 16 h late.
- **With two slots it closes on 2027-01-07T03:29Z**, 70 h late. At half speed it closes on 2027-01-14T19:49Z, 10 days late.
- **Read the date as 4 to 5 January.** The order of the queue alone moves it by up to 11 h: when two design seats start earlier in the model, as they did in fact, it closes on 01-05T07:27Z.
- **The layered combi store is what costs the time.** Its part 0 and its rest both change `coordinator.py`, and each costs about 14 h when it is added alone.
- **The two new owner groups do not move the date** as they stand. If the assistant guide turns out to need `coordinator.py`, the round closes on 2027-01-06T08:57Z, 36 h later. Its design decides that.
- **Three things need your word**, beside the four of Revision 20. See "Open for tvofi".

### What changed

| # | change | where |
|---|---|---|
| 1 | **R12-OWNER-LEARNED-EDITS** is a row of its own for #4926, #4927 and #4928 | size M, opus |
| 2 | **Part 0 of the layered store** is written as its design has it, with its files and a coordinator slot | R12-OWNER-COMBI-LAYERED-P0 |
| 2 | **The picture of the store** goes to the process view | R12-SIMPLIFY-P17 |
| 3 | **The setup flow merges behind part 0** | R12-NZONE-CONFIG-FLOW |
| 4 | **The closing date** is printed again | above |
| 5 | **Two deviations** are recorded | below |
| 6 | **Pull request #4921 has a row**, before the cleanup | R12-OWNER-ARCHSCORE-RECALIBRATION |
| 7 | **Two new owner groups** | R12-OWNER-NIGHT-MINIMUM, R12-OWNER-ASSISTANT-GUIDE |
| 8 | **#4929 and #4930**, the floor return notice, belong to part 4 of R12-CLASS-CLOSE-PRODUCT | a carry; it does not move the date |

### The rows

| group | size | fixer | the seat starts on | merges behind | merge in the projection |
|---|---|---|---|---|---|
| R12-OWNER-LEARNED-EDITS | M | opus | handoffs of emitter part 1 and M8 | both | 12-29T15:12Z |
| R12-OWNER-COMBI-LAYERED-P0 | M | opus | approval of the layered design | the advice text | 12-28T15:56Z |
| R12-NZONE-CONFIG-FLOW | built | opus | - | D2, P02, part 0 | 12-28T21:35Z |
| R12-OWNER-COMBI-LAYERED, the rest | XL | opus | as in Revision 20 | D2, P08, part 0 | 12-29T17:54Z |
| R12-SIMPLIFY-P17 | L | as before | handoffs of P16 and part 0, and your answer on the pictures | both | 12-29T19:36Z |
| R12-ONE-ENGINE-CPU | M | opus | handoff of P08 | D2, P08 | 12-28T21:34Z |
| R12-OWNER-ARCHSCORE-RECALIBRATION | M | built | - | nothing | 12-26T08:46Z |
| R12-OWNER-NIGHT-MINIMUM | S | sonnet | head of D2, running | D2 | 12-26T23:48Z |
| R12-OWNER-ASSISTANT-GUIDE, part 1 | L | opus, design first | its design's approval, on the head of M4 | the setup flow, M4 | 12-29T08:53Z |
| R12-OWNER-ASSISTANT-GUIDE, parts 2 and 3 | in the same row | opus | handoff of part 1 | part 1 | 12-29T16:59Z |

All of them merge before the six text groups and R12-CLASS-CLOSE-PRODUCT, except the row for #4921, which only the cleanup waits for.

### The learned settings

- **What it repairs.** In v11.2.0 an edit on the options page is ignored (#4926), taken back (#4927) or multiplied by an old share (#4928) when a learner owns the value.
- **No coordinator slot.** The question to M8's designer is answered by the design at d412c220: `_reanchor_heat_loss` is in the part that moves to `thermal_learning.py`. That design is still in review. If it leaves the function where it is, the row takes a slot and the round closes on 2027-01-05T11:11Z, 14 h later.
- **Opus, not sonnet, because the rule is not spelled out.** The carry and #4927 ask for two things that exclude each other: an edit restarts the learning, and the regression test of #86 stays green. That test changes the configured heat loss after 300 samples and expects the learned level to stay in force (`tests/features.py`, "a converged scale is re-anchored onto the new nameplate, not restored", and the same for two zones). This is from reading the test, not from a run.
- **Proposed rule:** the edit counts at once and the learner starts again from it, the same through the page and through the action. The two checks then change with the rule. What #86 repaired stays closed, because no old correction is ever applied to a new value. The re-anchoring of a restored snapshot stays. `pending owner confirmation`: it changes what #86 decided.
- **Stays with R12-CLASS-CLOSE-PRODUCT:** the reader of long-term statistics, which checks no value for plausibility.

### The combi store

- **The design is not approved.** Revision 2 (64246a40) was sent back at 21:13Z on 25 December (8c37e18148), and revision 3 is being written. Part 0 waits for its approval, so the row describes revision 2 with the orchestrator's rulings on revision 3; the approved text binds.
- **Part 0 is the two ordinary tanks**, not the arbiter fallback that Revision 20 named. It changes `__init__.py`, `const.py`, `thermal_model.py`, `coordinator.py`, `config_flow.py` and the texts in six languages.
- **Until then a text helps.** The setup help will say that a store whose top is clearly warmer than its bottom is set up as two tanks. It is being written for the next release, and it is a step of part 0 here.
- **If the approved design changes a function in `optimizer.py` that D2 changes**, part 0 goes behind D2. The closing date is the same.
- **The rest takes a coordinator slot too.** The design's own spike removes `combi_tank_seed` and its callers from `coordinator.py`. The plan review priced that as a possibility.
- **The picture is in P17.** The mock-ups exist at the design's `proto/r2/pictures/`, so you can judge them together with P17's own pictures. P17 stays at size L; no one has measured what the picture adds.

### What a release may carry

- **Part 0 can go out alone.** It merges 5.7 h before the setup flow in the projection, so a stamp in that time carries it without the flow.
- **After the setup flow has merged there is no stamp** before R12-OWNER-COMBI-LAYERED and P08 are both in. In the projection that bars it from 12-28T21:35Z to 12-29T17:54Z. P08 merges on 12-28T02:51Z, before the flow.

### The two new owner groups

- **R12-OWNER-NIGHT-MINIMUM** makes the night offset under the minimum a setting, with today's 0.5 K as default. There is no migration. It shares `config_flow.py` and the texts with the setup flow and M4; that is an order of files, not an edge. Cost on the closing date: none, at size S and at size M.
- **R12-OWNER-ASSISTANT-GUIDE** has three parts. Part 1 is the weekly check of the sensors' history and the page of outcomes, without a model, and it is built alone and first. In part 2 the model turns the user's words into set-up answers. Part 3 tries values for price against comfort, only if the ten-house test and the time on a small computer hold.
- **Its cost on the closing date:** none without a coordinator slot, as one pull request or as two; 36 h with a slot. The model prices the design at 10 h, as for the other hard owner designs. The ten-house test is not priced.
- **One owner per question:** the fault that a refused choice is shown under its raw key stays with R12-CLASS-CLOSE-PRODUCT, which merges behind the guide.

### Deviations recorded

- R12-OWNER-SLOW-DEVICE-FALLBACK loses section 6 of its approved design (tiles and adviser) to R12-CLASS-CLOSE-PRODUCT part 2, one owner per question, tvofi's order of 25 December against overlapping work.
- R12-ONE-ENGINE-CPU starts at P08's handoff.

### The replay

`python3 -I dev/audit/rounds/round12/plan/rev21_replay.py`, live roster 56d447324a, main 659aa761a9, start 2026-12-25T20:00Z, 20 slots. The model and its prices are those of `nodefer_replay.py`.

| roster | cap 3 | cap 2 | half speed, cap 3 |
|---|---|---|---|
| Revision 20, on today's live roster | 01-04T02:10Z | 01-06T04:57Z | 01-13T06:21Z |
| **this plan** | **01-04T20:54Z** | **01-07T03:29Z** | **01-14T19:49Z** |
| Revision 20 with the learned settings as a row | 01-04T02:10Z | 01-06T04:57Z | 01-13T06:21Z |
| Revision 20 with the design's part 0 | 01-04T16:16Z | 01-06T02:09Z | 01-14T10:31Z |
| Revision 20 with a slot for the rest of the layered store | 01-04T16:06Z | 01-06T07:42Z | 01-14T10:13Z |
| Revision 20 with the setup flow behind part 0 | 01-04T02:10Z | 01-05T11:12Z | 01-13T06:21Z |
| Revision 20 with the night minimum | 01-04T02:10Z | 01-05T11:12Z | 01-13T06:21Z |
| Revision 20 with the assistant guide | 01-04T02:10Z | 01-06T04:57Z | 01-13T06:21Z |
| this plan, the learned settings take a slot | 01-05T11:11Z | 01-08T00:34Z | 01-16T00:21Z |
| this plan, the assistant guide takes a slot | 01-06T08:57Z | 01-08T20:42Z | 01-17T19:55Z |
| this plan without the night minimum | 01-05T07:27Z | 01-07T20:33Z | 01-15T16:56Z |
| this plan, the design seats of the layered store and M8 already running | 01-05T07:27Z | 01-07T20:33Z | 01-15T16:56Z |

- **Added alone, the picture in P17, the later start of the CPU row and the row for #4921 change no date** at cap 3, cap 2 or half speed.
- **The last two rows are the model's noise, not a gain or a loss.** Less work, or an earlier start, cannot make the round longer; the queue hands out its slots in another order.
- **Critical path now:** P08 > the layered store > the engine > TEXT-comments-production > CLASS-CLOSE-GOV > the stale documents > the cleanup. In Revision 20 it ran through pump control part 2, which now merges 42 minutes after the engine.
- **What Revision 20 says the projection does not hold is still true.** New here: a fourth version of the layered design, a design of the assistant guide that is sent back, and tvofi's answers are not priced.

### Open for tvofi

The four points of Revision 20 stand. New, or changed:

1. **Learned settings: may an edit restart the learning?** That changes what #86 decided for the heat loss of a house, and two checks of its regression test change with it. The plan proposes yes. It is needed before the seat starts, on 12-27T23:36Z in the projection.
2. **The layered store asks five things** (section 10 of its design): whether a little more missed hot water in five cells is accepted for warmer rooms, whether "tank in tank" ships on an assumption that is not measured, whether a mixed store may cost about 6 % more, whether part 0 ships before the solver batch, and whether 5 to 10 % over the hand-made two tanks is accepted. Revision 3 may answer or change them, because the review asks for no worse row at all. Wait for its approval before you decide.
3. **The pictures for P17** now also show the combi store as one tank.

### For the orchestrator

- **To apply:** `ROSTER-APPLY-r21.json` holds the 27 rows to add with their `after` lists, the `after` edges to add on rows that exist, the files to set and the carries to move. It includes what Revision 20 left to apply. Merged onto the live roster at 56d447324a it has no cycle and no unknown name.
- **Stages** in the plan's rows are the plan's. Several removal groups have handed off or run since; set the stage from the refs.
- **The live row of R12-OWNER-COMBI-LAYERED** keeps its brief and carries.
- **#4921 and its follow-up:** the carry of R12-CLASS-CLOSE-GOV on #4921 edits files of that pull request, so it is built after the merge. The repair that lets the score read D2 is no longer blocked by the case it had moved: at 8e1e490c its commit says the case reads NULL again. No verdict on it was read here.
- **Part 1 of R12-OWNER-STATELESS-DOCS** still needs a row of its own, as Revision 20 says.

### Checks

- **Control:** `rev21_replay.py --live df365ea651`, with every change of this revision switched off, gives Revision 20's three dates to the minute. `nodefer_replay.py` reads the rows this revision changes, so run on its own it no longer does; for Revision 20 run it at ec69b6c6ca. On today's live roster the same plan closes 17 minutes later, because the carries of the closing groups have grown.
- `plan_audit.py objective-check --write` over a scratch commit of this directory on main 659aa761a9: OBJECTIVE PASS, output in `OBJECTIVE-CHECK.txt`. The plan's own record, which prices the stages of 24 December and a start at each merge, closes on 2027-01-08T16:13Z at coordinator cap 2 (`PROJECTION.json`) and on 2027-01-08T00:55Z at cap 3 (`PROJECTION-r11.json`).
- `brief_lint.mjs` on the roster there: 0 errors.
- No suite, `prepr` or mutation run: this branch holds plan files only.

### Deviation, 2026-12-26: the stateless-documents cut

26 Dec: R12-OWNER-STATELESS-DOCS cut three ways: moves and records now (p1, p2), rulings and policy lines into R12-CLASS-CLOSE-GOV, handover rewrite stays (S). Closing date replay 2027-01-04T03:40Z at cap 3.

### Deviation, 2026-12-26: one engine in four handoffs, and what followed #4924

Recorded with its reason (`orchestrator.md` section 2b). This entry is an append: the projections and the objective check are not run again, so no date above includes it.

- **R12-ONE-ENGINE is split in four on its approved design 819eae91eb**: R12-ONE-ENGINE-P1 (M, after R12-SIMPLIFY-P08), P2 (S, after P1), P3 (S, after P2), and R12-ONE-ENGINE as part 4 (L, was XL), after P3 and the edges it had. Reason: four handoffs, each reviewable alone, and the CPU group can start after part 2 instead of after the whole. No scope added.
- **R12-ONE-ENGINE-CPU starts on part 2's head** (after R12-ONE-ENGINE-P2, no longer R12-SIMPLIFY-P08). Its "no plan bit changes" and "within one percent" are replaced by the design's limits, measured on the exact step: every house a user can set up solves in 30 s on the box, and the median solve is at most 1.1 times main's. Reason: part 2 removes the step the group would have made faster.
- **Six groups merged in #4924 are done, and their unbuilt ids move** (none is left carries-open): the test ids D3-s3-04, D3-s3-05, #3800, D9-s3-05 and D9-s3-07 to R12-LEDGERED-SURVIVORS part 3 (D9-s3-02 stays dismissed); #4645 and the open ids of R12-GOV-metrics, R12-GOV-selftest-seat and R12-GOV-scan-coverage to R12-CLASS-CLOSE-GOV. A read-only check on main 5b44b10d9568 strikes the ids already built.
- **#4934 is added to R12-CLASS-CLOSE-PRODUCT**: the matrix is measured first, then one general rule.
- **R12-CLASS-CLOSE-PRODUCT gains part 2b (replay), 2026-12-26**: part 2 lands under "no dearer than main on both replay houses, same box" with the limits of tests/replay.py unchanged and replay recorded as red as on main; part 2b clears it (coordinator against solver measured first; solver cost goes to R12-ONE-ENGINE-CPU). Reason: the owner's loop-call condition is met, the replay limits were an added condition, and the rise came before part 2.
- **The assistant tuning path's zone proposals are dropped, 2026-12-26** (the R12-NZONE-CONFIG-FLOW half): coordinator ruling on the second design review of R12-OWNER-ASSISTANT-GUIDE (87cb601305); the tuning button goes with that group, so proposals on it would be built to be removed.
- **The two development-text groups start stacked, 2026-12-26**: R12-TEXT-comments-tooling (two jobs by disjoint files) and R12-TEXT-dev-docs start on the tools batch head merged with batch F's head, their open predecessors standing at handoff. Text follows behaviour; the zone solver and solve frame sentences go to R12-CLASS-CLOSE-GOV as carries instead of holding the group. Both had been noted as merged with #4924 and were not.
- **R12-ONE-ENGINE-P3** (S, after R12-ONE-ENGINE-P2, before R12-ONE-ENGINE part 4), 2026-12-26: the third handoff of the split of R12-ONE-ENGINE on its approved design 819eae91eb. Reason: it is reviewable alone, and part 4 starts after it. No scope added.
- **R12-OWNER-INSTALL-REPLAY** and **R12-OWNER-RELEASE-SPEED** (M each, before R12-CLOSEOUT-CLEANUP), 2026-12-26: every known install replayed against the previous release, and solve speed against the previous release. Reason: the owner's order; built during the instrument freeze.
- **R12-OWNER-PROPOSAL-TRIAGE** and **R12-OWNER-PROPOSAL-BUILD** (M each, before R12-OWNER-ROUND-PLAYBOOK and the closeout), 2026-12-26: proposals are triaged, and the accepted tools built, before the round ends. Reason: the owner's order.
- **R12-OWNER-BUG-CAUSE** (M), **R12-OWNER-FINDER-PAIRS** (M, after it) and **R12-OWNER-SETUP-TESTS** (L, design first, after R12-SIMPLIFY-P08, so after batch D2), all before the playbook and the closeout, 2026-12-26: the cause of every bug recorded, two independent finders per product area, outcome tests over all setups within a time budget. Reason: the owner's order; built during the instrument freeze.
- **R12-GOV-selftest-refusals** (M, before R12-CLASS-CLOSE-GOV), 2026-12-26: one shared mutant driver for the self-tests that stay green with a refusal neutered (#4616, #4621 to #4629, #4631). Reason: one shape, one group; no scope added.
- **R12-CLASS-CLOSE-PRODUCT**, 2026-12-26: #4931 is widened to every caller of the worker, asked where all of them pass, with one test reading the callers from the syntax tree (faulty since v11.1.0); #4934's cause is not established and the run over the matrix comes first. Reason: the root-cause record of the released plan faults.

### Deviation, 2026-12-30: the closeout plan (v47 to v51)

Owner decisions of 2026-12-30, in `dev/programme/RULINGS.md` on the records branch; by=orch.

- Three groups join the roster: R12-OWNER-PLATINUM-STRICT-TYPING (built and closed), R12-LATE-REPAIRS (faults that reviews after the merge found in released changes) and R12-STAMP-ROUND-MAJOR (v12.0.0 itself).
- What is left of round 12 outside the four closing merges moves to round 13, each carry named on the roster. R12-CLASS-CLOSE-PRODUCT rows 14 and 53 move there too.
- The four closing merges: #5030 (main green again), the late repairs with the safety repair and the text rows, Batch R + Combi alone with two reviewers, the records.
- The records are finished before the tag, the branches are cleaned up after it. All round 13 branches stay.
- Critical chain: #5030, late repairs, Batch R + Combi, records, one full green run, the tag.

### Deviation, 2026-12-30: work found on leftover branches

An audit of the leftover branches (`probe/pre-t-audit-lost-work` at `6c1a43fc8a`) and a late review of three text merges (`probe/pre-t-late-4965-4968-4974` at `80f6224834`); by=orch.

- Into Batch R + Combi: the lower-probe guard of a combi store (audit item L1).
- Into R12-LATE-REPAIRS: the pins of the last 13 unpinned mutation sites (L2) and the untrue user sentences of the late review.
- To round 13: #3800 and #4379, both open again with carry files; items L4, L5 and D1.
