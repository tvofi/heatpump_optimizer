Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. CRITICAL PATH. PRODUCTION group R12-NZONE-SOLVER (size L), building the APPROVED design design/nzone-solver 3dad8dc1 (design-verdict/r12-nzone-solver 88d17cf5).
Start NOW with the parts that touch nothing PHYSICS or tank-credit produce: section 4 (the writing side: away.py's rules per group, own_figures in the new zone_solver.py, zone_bands through solve_bands, the one line each in whatif.py and price_tiles.py) with its tests. Build nothing that nothing calls. Stack on #4871's reviewed head 1d8f7cf7803437ba84e21ad6212e92a7fbfd172e (git fetch origin pull/4871/head) and on NZONE-SCHEMA ca6960e5ec2e94eb214b86d15866045b3ddac130 (handoff/r12-fix-nzone-schema; its r3 repair is being made: take its later head by merge), say `stacked on <head>`. The rest (sections 2, 5 to 9, 11) waits for NZONE-PHYSICS (handoff/r12-fix-nzone-physics) and R12-SEAM-solver-tank-credit (handoff/r12-fix-solver-tank-credit): a NOTE tells you when each hands off; take it in by merge then, not at its pull request's merge. The pull request is not opened before the whole design is built.
Finding texts: design-input/r12-finding-texts f6b271e8, findings/D<n>.md; read yours before you hand off; an id without a section there stays an open carry, named as unbuilt, nothing more. If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c; no other scope edits. tests/features.py has about 30 text units left in its scope: new checks and comments go into the features_* files.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.
Push to refs/heads/handoff/r12-fix-nzone-solver and the body with tools/audit/seat/body_push.sh.

## The design review, in full (every carry is yours, word for word)
Design review: approve 3dad8dc1cabb7106d9bedabee52aa564c873fac2

- **Reviewed:** revision 3 of `design.md` and `spike.py` at `3dad8dc1ca`, against the verdicts `cb8da0f715` (round 1) and `6d84dbc382` (round 2).
- **Checked against:** the solver at `da424242e6` (#4871), `origin/main` `9f4fa043ef`, the schema handoff `ca6960e5ec`, the umbrella `78359e6f99` and the amended ADRs at `d3822d5065`. `optimizer.py` lines are at `da424242e6`, all others at `9f4fa043ef`.
- Token count: not reported by the harness.

All three earlier points are closed. The table of readers and writers in section 4 misses one reader of the floor array. It is a note and not a revise point: the site only builds a candidate that the solve adopts if it is cheaper, so no choice there can give a wrong plan, and the shape of the design does not change. It must still be handled, because left alone it fails when groups are stored (item ns-13).

## The three points

Points 1 and 3 were checked with a second implementation, written from the text of section 4 and not from the spike, run through the real `solve_bands`, `price_tiles.specs`, `scratch_copies` and `get_temp_bounds`.

1. **Round 1, per-group comfort: closed.** Round 1's cases give the floors that review asked for (day / night):

   | Case | House | Group, minimum 16 | Null: group without figures |
   |---|---|---|---|
   | No mode | 19.0 / 18.5 | 16.0 / 15.5 | 19.0 / 18.5 |
   | Economy | 17.5 / 17.0 | 15.0 / 15.0 | 17.5 / 17.0 |
   | Economy, house 17 | 15.5 / 15.0 | 15.0 / 15.0 | 15.5 / 15.0 |
   | Economy and open window | 16.5 / 16.0 | 15.0 / 15.0 | 16.5 / 16.0 |
   | Away at 16 | 16.0 / 15.5 | 16.0 / 15.5 | 16.0 / 15.5 |

   Carry: dismissed: closed by revision 2, still closed
2. **Round 1, reference thermostat: closed.** Section 6 changed only in the sentence about the held need, and that is now right. The spike reproduces 4.68, 4.50 and 4.77 kW with each zone's own target and 40.68 and 1.74 kW with the scalar one. The own-target figures also follow by hand: the exchange cancels in the sum, which leaves the UA times the two gaps to outdoors.
   Carry: dismissed: closed by revision 2, still closed
3. **Round 2, an override reaches every group: closed.** For a group that stores no figures: the lower tile gives 20.0, the higher one 22.0, and away at 16 with an ask of minimum 18 and day 19 gives 18.0 / 17.5 / 19.0. These equal the house, where revision 2 gave 21.0, 21.0 and 16.0. Over 4,500 random houses with seven groups each, with and without away, economy and an open window:

   | Check | Cases that fail |
   |---|---|
   | A tile moves every target of the group by its degree, floor and ceiling still | 0 of 63,000 |
   | The same without `zone_shift_c` (mutant, one third of the houses) | 14,118 of 21,000 |
   | A group without figures equals the house after an ask | 0 |
   | Not away, an ask equals saving the setting and solving | 0 |
   | Floor under the ceiling | 0 |

   Carry: dismissed: closed by revision 3

## The table of readers and writers

- **Writers: complete.** After construction, the configuration a solve reads is written only by `publish_config` (4354, 10617), `_solve_hubs` (6146 to 6163) and `scratch_copies`. `scratch_copies` has one caller, and `async_simulate` the four the note names.
- **Config readers: complete.** All ten `target_temp` lines of R7 and the lines of R8 match the code. `get_temp_bounds` and `get_comfort_temp` are called only where R2, R5, R6 and the sibling table say.
- **Array readers: one missing,** `_derive_hold_schedule`, item ns-13. The others are in sections 3, 6, 7 and 9.
- **The key `zone_shift_c`.** The quiet-window and wood readers ignore a key they do not know, the store admits any numeric one, and the service schema refuses it, as the note says.

## The delta

- **Spike rerun,** every mode at `da424242e6` and `override` at `9f4fa043ef` too: the figures in the note reproduce, and the two `override` outputs are identical. The other three BLAS kernels were not rerun.
- **Seam.** `away.py` still owns the mode rules, `zone_solver.py` the group's figures, and the two new one-line edits go into the module that owns each rule. No import cycle.
- **Sibling designs.** Of the other `design/*` refs, all searched except the N-zone physics ones, only `r12-seam-solver-objective` names the functions of section 4. It leaves `_build_comfort_bounds` and its four-part return alone, so nothing clashes.
- **Decisions.** None is open. The three functions not built agree with this review's brief and the amended umbrella.

## Notes for the fixer

- `_derive_hold_schedule` (5312, called at 4999) reads the floor array and is in no table. It runs `targets[hold] = floors[hold]` with a mask of n steps. With floors `[K, n]` that raises an IndexError on a house with groups and a valve the plan may write. The valve has one target, so pass it one series per step, for example the highest of the zones' floors, and add a test that solves a house with groups and `smart_write` on a day with a price peak.
  Carry: R12-NZONE-SOLVER (item ns-13)
- Section 9 takes the away drop as "its own minimum less its floor after step 2 of 4", but section 4 no longer has numbered steps for writing. The figure is the group's stored minimum less its entry's `unwidened_min_temp`, or `min_temp` where no rule widens. A group that stores only a maximum needs the house's minimum before away, which is the banded unwidened minimum plus `away_floor_drop_c`, cut to 0.5 K under its maximum.
  Carry: R12-NZONE-SOLVER (item ns-14)
- `mold_cap_c` is a house figure kept in the entry for a group that stores only a minimum, a maximum or a night figure. While away, a card ask that raises the target lifts the house's mold cap but not that group's. Take the cap from the scratch target where the group stores no day figure, or state the difference.
  Carry: R12-NZONE-SOLVER (item ns-15)
- The stack section does not name R12-SEAM-modes, which the amended umbrella and ADR-R12-033 put before this group. Check that it has merged before dispatch.
  Carry: R12-NZONE-SOLVER (item ns-16)
- The umbrella lists `optimizer.py`, `rooms.py` and `ledger.py` as this group's files. The note now edits `away.py`, `whatif.py` and `price_tiles.py` and leaves `ledger.py` alone. The roster row should say so, so that groups in flight on those files are ordered.
  Carry: R12-NZONE-SOLVER (item ns-17)
- `zone_solver.py` also needs `ECONOMY_ABSOLUTE_FLOOR` from `const.py`; the import list in the note omits it. Import it, never write 15 again.
  Carry: R12-NZONE-SOLVER (item ns-18)


## Roster brief
Owner ruling (2026-12-21), Stage A (Zone groups, ADR-R12-033; designer.md owed before fixer, pipelined behind R12-NZONE-PHYSICS umbrella design; Stage-B-ready for Round 13 One zone per room). Add a new pure zone-solver helper module under custom_components/heatpump_optimizer/ extracting vectorized [B, K, n] _comfort_terms_batch, _terminal_cost, _stored_thermal_energy, _thermostat_demand, _settlement_schedule, and generalized K-group zone_trajectories on OptimizationResult in optimizer.py, unblocking rooms.py comfort-floor lift (CONF_ROOM_LIFT_ENABLED) on multi-zone houses with per-group comfort targets and room-derived margins. Design the [B, K, n] state and derivative boundary cleanly for Round 13 Stage B analytic adjoint gradients or a convex QP/LP per-room heat-allocation subproblem, never black-box K*n finite-difference L-BFGS-B. Preserve ledger.py REFERENCE_BASIS stability and bitwise parity for legacy K=1 and K=2 (null control: golden fixtures unchanged; zero tests/structure_budgets.json raises). Do not touch coordinator.py.

## Carries
- Measured finding routed here under finding-propagation: the owner of the terminal credit, R12-SEAM-solver-objective, has handed off (#4871 open), and this is the live solver-seam group. The strict xfail "flat-price 1z valved (carnot=True)" that #4835 added in tests/physics_metamorphic.py is host-dependent: on Linux CI it reads XFAIL (sav=1.6533, buffer 26.60 -> 48.24 C), on macOS arm64 it XPASSes (sav=0.0000, buffer 26.60 -> 26.60), so tests/features_model.py is red on every macOS gate run. Control: main d61fb33c08 alone and #4835 head ed892048 both show it (measured by the round-12 merge seat while checking #4860). Precondition, two halves. (a) The test must not depend on which basin the solver lands in: assert the property on a host-independent quantity, or claim both readings by name; never only drop strict. (b) Product: the same inputs pre-heat the buffer to 48 C at a flat price on one platform and do nothing on the other; reproduce on Linux and say why the solutions differ (the finding is _deferred_energy_cost pricing the tank delta at the buffer cap COP, #4835 body). #4871 at 9b6c9be995 leaves the oracle unchanged; check its Linux reading first, and re-measure at your own merge base.
- tests/physics_metamorphic.py's strict xfail flat-price 1z valved (carnot=True), from #4835, reads XPASS on Apple Silicon (sav=0.0000 def=0.0000 buf 26.60->26.60) and XFAIL on Linux, so tests/features_model.py is 347 of 348 on macOS. Control: the solve run at cfd6c77f and at ba97b02c on macOS is bit-identical; cloud part h of da7d20be logs the XFAIL. Asked for: a check that does not depend on the host, with the defect still pinned on Linux.
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-04, D5-s4-15, D5-s4-20, D5-s7-01, D6-s4-01, D6-s5-14, D6-s6-14, D6-s7-14, D6-s7-16, #4531, #4532, #4376, #4371, #4372, #4526, #4387, #4393. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-nzone-solver`