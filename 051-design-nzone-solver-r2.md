Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a designer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-NZONE-SOLVER (size L).
Design only: the architect note on the branch design/nzone-solver, never production code; design review reads it at your head before any fixer starts. Name in it which open work the fixer will stack on.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.

Jobs in flight that touch the same areas: coord-stack-r12 (coordinator.py; handoffs r12-fix-4855-m1, r12-fix-4854-rebuild3, r12-merge3-4809, merge order in that sequence); fix-config-validation (config_flow.py, strings, translations; handoff r12-fix-config-validation); R12-NZONE-SCHEMA (option keys and schema; handoff r12-fix-nzone-schema).

Open pull requests touching your files:
- #4879 (fix/r12-seam-plan-breach-surface): optimizer.py
- #4871 (fix/r12-seam-solver-objective): optimizer.py
- #4859 (fix/r12-seam-plant-laws): optimizer.py
- #4855 (fix/r12-seam-inputs-freshness): ledger.py
- #4854 (fix/r12-seam-actuation-release): optimizer.py
- #4809 (fix/r12-seam-money-tariff): optimizer.py

## Roster brief
Owner ruling (2026-12-21), Stage A (Zone groups, ADR-R12-033; designer.md owed before fixer, pipelined behind R12-NZONE-PHYSICS umbrella design; Stage-B-ready for Round 13 One zone per room). Add a new pure zone-solver helper module under custom_components/heatpump_optimizer/ extracting vectorized [B, K, n] _comfort_terms_batch, _terminal_cost, _stored_thermal_energy, _thermostat_demand, _settlement_schedule, and generalized K-group zone_trajectories on OptimizationResult in optimizer.py, unblocking rooms.py comfort-floor lift (CONF_ROOM_LIFT_ENABLED) on multi-zone houses with per-group comfort targets and room-derived margins. Design the [B, K, n] state and derivative boundary cleanly for Round 13 Stage B analytic adjoint gradients or a convex QP/LP per-room heat-allocation subproblem, never black-box K*n finite-difference L-BFGS-B. Preserve ledger.py REFERENCE_BASIS stability and bitwise parity for legacy K=1 and K=2 (null control: golden fixtures unchanged; zero tests/structure_budgets.json raises). Do not touch coordinator.py.

## Carries
- Measured finding routed here under finding-propagation: the owner of the terminal credit, R12-SEAM-solver-objective, has handed off (#4871 open), and this is the live solver-seam group. The strict xfail "flat-price 1z valved (carnot=True)" that #4835 added in tests/physics_metamorphic.py is host-dependent: on Linux CI it reads XFAIL (sav=1.6533, buffer 26.60 -> 48.24 C), on macOS arm64 it XPASSes (sav=0.0000, buffer 26.60 -> 26.60), so tests/features_model.py is red on every macOS gate run. Control: main d61fb33c08 alone and #4835 head ed892048 both show it (measured by the round-12 merge seat while checking #4860). Precondition, two halves. (a) The test must not depend on which basin the solver lands in: assert the property on a host-independent quantity, or claim both readings by name; never only drop strict. (b) Product: the same inputs pre-heat the buffer to 48 C at a flat price on one platform and do nothing on the other; reproduce on Linux and say why the solutions differ (the finding is _deferred_energy_cost pricing the tank delta at the buffer cap COP, #4835 body). #4871 at 9b6c9be995 leaves the oracle unchanged; check its Linux reading first, and re-measure at your own merge base.
- tests/physics_metamorphic.py's strict xfail flat-price 1z valved (carnot=True), from #4835, reads XPASS on Apple Silicon (sav=0.0000 def=0.0000 buf 26.60->26.60) and XFAIL on Linux, so tests/features_model.py is 347 of 348 on macOS. Control: the solve run at cfd6c77f and at ba97b02c on macOS is bit-identical; cloud part h of da7d20be logs the XFAIL. Asked for: a check that does not depend on the host, with the defect still pinned on Linux.
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-04, D5-s4-15, D5-s4-20, D5-s7-01, D6-s4-01, D6-s5-14, D6-s6-14, D6-s7-14, D6-s7-16, #4531, #4532, #4376, #4371, #4372, #4526, #4387, #4393. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.


## Revision 2 (first revise; a third one means a re-cut). CRITICAL PATH.
Your predecessor's note is at 44b18e9e on the branch design/nzone-solver (NOT design/r12-nzone-solver, which does not exist). Answer EVERY point of the verdict below, the carries included. For point 1 show, per group, the order of the economy clamp, the away setback and the offset, with one worked example that failed (the row and its figures). Give it back as a new commit on design/nzone-solver. The design review follows the turn it lands. Restack on the repaired NZONE-SCHEMA head (handoff/r12-fix-nzone-schema-r2) if it exists, never on 561637d958.

## The verdict, in full
Design review: revise 44b18e9e536c7d83ff3c929dcb01031d34a1442d architecture-unsound: a group's comfort offset is added after the economy clamp and the away setback, so a cooler group's floor falls below 15 °C in economy and below the away target

- **Reviewed:** `design.md` and `spike.py` at `44b18e9e53`. The ref on origin is `design/nzone-solver`; the brief names `design/r12-nzone-solver`, which does not exist. The SHA matches.
- **Checked against:** `origin/main` `7e94959af0` (production changes since the note's `7fb57fa32c`: `process_plant.py`, `pump_mode.py` and the card only), #4871 `da424242e6`, #4859 `1959104b71`, the umbrella `b41ce49608` with its verdict `a1f56321c9`, and the schema handoff `561637d958` with its block verdict `f6542bb27c`.
- Line numbers in `optimizer.py` are at `da424242e6`. Token count: not reported by the harness.

Two points block. Both are local to `design.md` 4, 6 and 7. The rest of the shape holds.

## Revise points

1. **architecture-unsound: `design.md` 4, per-group comfort.** The note adds a group's offset to `min_temp` and `unwidened_min_temp` of the config the solve is given. `away.solve_bands` (`away.py:397-423`) has by then applied two absolute rules to those figures: widening stops at `ECONOMY_ABSOLUTE_FLOOR` (15 °C, `const.py:1806`), and away replaces every figure with the setback target. The offset moves the result past both. Measured with the real `solve_bands` and `get_temp_bounds`, default config, applying the note's rule by `replace`; floors are day / night:

   | Case | House | Group, note's rule | Group, band rule on its own figures |
   |---|---|---|---|
   | No mode, house 19, group 16 | 19.0 / 18.5 | 16.0 / 15.5 | 16.0 / 15.5 |
   | Economy, house 19, group 16 | 17.5 / 17.0 | **14.5** / 15.0 | 15.0 / 15.0 |
   | Economy, house 17, group 16 | 15.5 / 15.0 | **14.5** / 15.0 | 15.0 / 15.0 |
   | Economy and open window, house 19, group 16 | 16.5 / 16.0 | **13.5** / 15.0 | 15.0 / 15.0 |
   | Away at 16, house 19, group 16 | 16.0 / 15.5 | **13.0 / 12.5** | 16.0 / 15.5 |
   | Null: economy and window, group equal to house | 16.5 / 16.0 | 16.5 / 16.0 | 16.5 / 16.0 |

   In economy the day floor also ends up below the night floor. A holiday target is absolute too (`_comfort_pair`, `holiday_setback`), and the offset moves it the same way (read, not measured). The D12 row "Every group moves by the house's own change" states the fault as the wanted behaviour, and the evidence row "Economy lowers a group with its own minimum" would pass with it.
   - Fix wanted: say how `zone_configs` gives each group the result of the house's rules on the group's own figures: widening stops at the absolute floor and never raises a floor already under it, and away and holiday are the caps they are for the house. State what a group warmer than the house does when away. Correct the D12 row. Make the evidence row assert these floors, with the offset-after-clamp form as its mutant. Absolute group bounds, which the note rightly rejects, are not needed for this.
   - Carry: R12-NZONE-SOLVER

2. **class-open: `design.md` 6 and the sibling table, reference thermostat.** Two sites have no disposition: `_thermostat_held_state` (1091; branch at 1116, `need` at 1120), which the note's own command prints, and `_held_unreachable` (1206; call at 1228), which it calls. Both pass `h.room_temperature` as the one target for every zone, and rely on it equalling every zone's temperature so that the pull-back term is zero. The note's `_held_zones` puts zone k at that temperature plus its offset, which breaks the premise. Measured with the note's K-form demand, two direct zones on the test house, -5 °C outdoors:

   | Offset of zone 1 | Steady need, target per zone | Steady need, scalar target as called today |
   |---|---|---|
   | 0 (null) | 4.90 kW | 4.90 kW |
   | -2 K | 4.70 kW | **40.90 kW** |
   | +1 K | 5.00 kW | **1.85 kW** |

   A 40.90 kW need reads as unreachable, so the reference sags and the published saving moves with it. `_settlement_schedule` has the same shape: one `targets` list (961) serves the one zone it judges, and `design.md` 7 sums over all zones without naming each zone's own target.
   - Fix wanted: name both functions in 6; say that every demand call takes a `[K]` target, the held calls included; name the per-zone targets in 7 and in the baseline's per-step call; add an evidence row for a two-group house with different targets whose held state draws its steady need, with the equal-target house as null.
   - Carry: R12-NZONE-SOLVER

## Decisions, open

- `decision: orchestrator`: move `adjoint_q_gradients` and `allocate_group_heat_qp` to Round 13, as the note asks. The reason is confirmed: an uncalled function and an uncalled method planted in `zone_solver.py` at `7fb57fa32c` turn `tests/structure.py` red on `dead_top_level_symbols` and `dead_methods`, both 0 at the unplanted base. The same ruling must cover `StepOperators.step_matrices`, which the note only carries: ADR-R12-033 on `plan/r12` says the boundary exposes `(A_step, B_step)`, and the approved umbrella specifies the method and its test. The ADR text and the umbrella need the matching amendment before the PHYSICS fixer relies on the carry.
  Carry: R12-NZONE-PHYSICS
- `decision: orchestrator`: the tank over-credit as its own group. The finding reproduces (below), and this group's null control does forbid the correction.
  Carry: dismissed: needs the orchestrator's new group
- `decision: orchestrator`: the `after` edge to R12-SEAM-money-settlement. No pull request by that name is among the 300 most recently updated, and ADR-R12-033 makes it a prerequisite. The note mentions it under "Stack and order" but not under "Decisions".
  Carry: R12-NZONE-SOLVER

## Verified

- **Spike, rerun.** On #4871: comfort K = 2 equal on 400 of 400 rows, K = 1 penalty differs on 166, stored heat 0 of 3,000 differ twice, demand 0 of 4,000 differ, adjoint error 4.8e-6 at K = 32. On #4859 stored heat and demand are also bit-equal. Comfort differs there, as expected: #4859 lacks #4871's ceiling price.
- **Null control moves.** In the spike, legacy weights 0.5 / 0.5 changed to 0.6 / 0.4: 0 of 400 rows stay equal.
- **Carried finding, both tables, four kernels.** `main`: Haswell and SkylakeX reach 48.23 and 48.24 °C and save 1.6533; Prescott and Nehalem stay at 26.60 °C and save 0. #4871: all four stay at 26.60 °C. Fixed charge +1.1661 and +1.0789, and -0.0677 and -0.1328 at the end COP.
- **Merge claims.** #4859 and #4871 conflict in `optimizer.py` only. `setback_mask`, `tail_floor` and `plan_price_fn` are in none of `da424242e6`, `1959104b71`, `7fb57fa32c` and `origin/main`.
- **Name collision.** `zone_trajectories` is a method (2898), called at `coordinator.py` 3220 and 4906, so `zone_temps` is right. Both `rooms.floor_limits` calls splat into `SolveLimits` (6228, 10992).
- **Schema repair.** No `handoff/r12-fix-nzone-schema-r2` existed at this review. The block is one cause: `entry_config._zone_groups` warns on every parse. The repair's last working snapshot makes the parse silent and logs the refusal through a latch at setup. It leaves `zone_groups.py`, the `comfort_*` fields, the legacy figures and the value of `EntryConfig.zone_groups` as they are, so nothing in this note moves with it.
- **Matrix.** Read against the umbrella's matrix, not run: there is no code. The rows cover the setups that reach the solver; language, card and `actuation_slot` belong to other groups. The no-groups column rests on the parity above. In the groups column the mode row is wrong (point 1).
- **Seam.** `zone_solver.py` keeps one owner, matches the umbrella's module table and names no import cycle. No open pull request touches `rooms.py`. Size L fits.

## Notes for the fixer

- Restack on the repaired schema head, not `561637d958`, which is blocked.
  Carry: R12-NZONE-SOLVER (item ns-1)
- Groups can be stored on a house whose `two_zone_enabled` is still true. `_zone_setpoints` (4208), `_build_result` (4260), `_settlement_schedule` (956) and `zone_trajectories` (2903) then take the two-floor arm unless groups are tested first. Give that house a test of its own.
  Carry: R12-NZONE-SOLVER (item ns-2)
- `hold_demand_kw` and `_buffer_charge_ceiling` multiply the summed UA by one house target. With groups the demand is the sum of each zone's UA times its own target gap; the UA function alone does not cover it.
  Carry: R12-NZONE-SOLVER (item ns-3)
- The unset weekend and holiday figures are None: leave them None instead of adding an offset. `raised_floor` takes the mold floor per group, after the group's own band.
  Carry: R12-NZONE-SOLVER (item ns-4)
- The linear breach grows with K (275.6 at K = 1, 8819.1 at K = 32), so the split-house test must include a day on which the floor binds. On a day without a breach the term is zero and the test cannot decide what the note asks of it.
  Carry: R12-NZONE-SOLVER (item ns-5)
- `away.delivered_floor_c` gives the pump and power-guard rails one house floor. With groups it needs the groups' own.
  Carry: R12-NZONE-CYCLE-SURFACE (item ns-6)
- #4854 conflicts with #4859 in `optimizer.py`, and #4809 changes the `OptimizationConfig` class that 4 extends. Merge order covers both, but the note's "other functions" understates the overlap.
  Carry: R12-NZONE-SOLVER (item ns-7)



LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-nzone-solver-r2`