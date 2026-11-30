# Design: R11-D3-PINS-fabric (round 11, size L)

Architect note, extended (`dev/governance/roles/designer.md`). Tests only: no
file under `custom_components/` changes, so no production seam takes a cut.

| input | ref |
|---|---|
| roster entry (brief, findings, after, carry) | `handoff/audit-r11-roster` 9cc8a6f64e |
| plan revision 5: `ADR-011-survivor-pins.md`, `D3-FOLD.json`, `d3_fnstate.py` | e8aefbb452 (on `handoff/plan-r11-d3-amend` f70dde9ef8) |
| the 47 verdicts and their probes | `handoff/audit-r11-judge-D3` a826f55f8c, wave baseline 92d38ecb64 |
| code read at | `origin/main` da4b59e381 |
| predecessors | R11-ARCH-fabric-learner merged 167c12567e (#3947); R11-SEAM-cycle-reporting merged (#3845, main's tip); R11-OUTSIDE-START-APPROACH #3907 open, head bdaa5d8c74 on base da4b59e381 |

ADR-011 fixes the pin home and the proof and says no designer is owed. This
note exists because the group is L and carries the #3947 forward-carry, and
because #3947 moved 13 of the 47 sites after the ADR was written. It narrows
ADR-011 and changes no rule in it.

## 1. Findings

47 verified, class I1 (#3755): 10 medium, 37 low. Every finding has a finder
harness, the probe `dev/audit/rounds/round11/D3/s1/wave/<box>/probes/probe_<key>.py`
at a826f55f8c (`<key>` is 16 hex in boxes g01, g02 and g04 to g10, and 8 hex in
g03 and g11). Re-located at da4b59e381 by patch text
(`d3_fnstate.py D3-FOLD.json origin/main --group R11-D3-PINS-fabric --ids`:
same 21, changed 22, gone 0, module 4):

- **Part F, 13 sites now in `fabric_learning.py`** (moved by #3947):
  622996d7, 0e6080e5, 021dc214 (constants); b3a8cff2, 59027d3b, 2700e28d,
  9d324a1d, bb1abbfc, 74dbcc2e (`fold_buffer_cooling`); 59337f7f, 4542deee,
  e347b689, 72fbe692 (`fold_internal_gains`). `HOUSE_LOSS_MAX_STEP` is now the
  re-anchor's threshold gate, not a per-interval step: the probe of 021dc214
  measured the re-anchor, so the finding stands, but on the new reading.
- **Part C, 34 sites still in `coordinator.py`**, grouped by function:
  `_apply_learner_payloads` 3 (all medium); `_async_watch_learning_drift` 2
  (medium; 2ec5fda2 is the first `if day_counted:`, the judge's site 9685);
  `_external_heat_config` 1 (medium); `_fold_solar_aperture` 5 (1a24365a
  medium); `_interval_space_power` 1 (medium); `_track_curve_comfort` 2
  (ff56936f medium); `_observe_cop_health` 3; `_on_power_event` 2;
  `_record_quiet_comfort_period` 3; `_settle_defrost` 2; `_confidence_margins` 2;
  `_async_learn_house_heat_loss` 2; `_file_lead_predictions` 1 (the second
  `if 0 < idx < len(trajectory):`, the judge's site 10231); `_fold_capacity_envelope` 1;
  `_run_system_identification` 1; `_update_external_heat_detection` 1 (the
  coordinator's `if state.active:`, not `external_heat.py`'s); module-level
  `_fold_flow_lift` 1 (the coordinator's `if curve is None:`, not
  `thermal_model.py`'s); `COP_LEARNING_MAX_STEP` 1, read by `_fold_cop_evidence`.

## 2. Owning seam

No production owner: nothing under `custom_components/` is written, so step 2's
two-owner stop cannot fire. `tests/seam_map.json` places the 18 coordinator
functions in four seams (learning 7, core 8, grid 2, fetch 1); `D3-FOLD.json`
puts them all under the learners seam. That labels the work and assigns no
production cut. The fixer owns two test scripts and one ledger:

- `tests/guard_pins.py`, for part C. Its recorded closure reaches
  `coordinator.py` and `fabric_learning.py`, and it records 7.7 s.
- `tests/features_surface.py`, for part F only if a part-F site still
  survives there (§6). Its span "fabric_learning: the fabric folds as
  functions of interval values" holds #3947's checks of these functions.
- `tests/mutation_ledger/killed_by/`, one row per closed key, plus the carry's
  re-pointed rows (§5).

## 3. Shape

**Part C** becomes one block in `tests/guard_pins.py`, `# --- R11-D3-PINS-fabric`,
with helpers prefixed `_lrn`, and one `_lrn`-prefixed pins function
returning `dict[str, bool]`, registered in `main()` beside `_money_pins`, as `R.check(f"R11-D3-PINS-fabric {name}", ok)`.
Each pin drives the finding's own entry point on a live coordinator,
`HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg))`, the
probes' `coord()`. `FakeHass` and `FakeEntry` are already imported. It feeds
the input at which the patch moves the probe's number and asserts the outcome
the probe measured as a literal: for example, the restored price shape 1.3
against the fresh 1.0 (cf7be12d), or 1.5 h `max_sample_hours` at a 60 min
interval with 1.0 h at 30 min as the in-test null (c087dc28). A pin never
recomputes the production expression (`tests/README.md`), and never recompiles
a method as the probes do: the proof mutates the file (§6).

**Part F**: no new code is expected. The pins already exist in
`tests/features_surface.py`; §6 gives the spike's reading.

Data flow and invariants: no production behaviour, payload key, entity
attribute or stored key changes. Golden fixtures are not touched.
`tests/features.py` does not grow (the freeze holds); no new test script is
added; `tests/run.sh` is unchanged.

## 4. Alternatives

- **Part C beside its existing checks in `tests/features.py`.** That is ADR-011
  part 2's first choice, refused: the freeze (`dev/audit/harnesses/features_freeze.py`
  rule 2) caps its line count, and the file records 2235 s against 7.7 s, so
  each pin would also cost the pin lane's budget (`COSTLY_PIN_SECONDS` 900).
- **Part C in `tests/features_surface.py`.** Refused by the freeze's rule 3: a
  span that names only `coordinator` (excluded from the vote) is homed to
  `cycle`, so it is refused in a `surface` script.
- **A new seam script for `cycle`.** Refused by ADR-011 part 2. It also adds
  2 to `script_runs_per_push` and 2 to `script_runs_full_case_pr` in
  `tests/ci_budgets.json`, a raise that `tests/guard_pins.py` avoids at no cost.

## 5. The carry (item 3d3d23cb), re-measured at da4b59e381

The port the carry asks for is done on main: #3947's merge put the fabric
folds block in `tests/features_surface.py` (its span homes to `surface`,
because `fabric_learning` is in no `SEAMS` list of `features_freeze.py`, not
to `model` as the carry predicted), and the #3795 retention block in
`tests/features_plan.py`. `features_freeze.py --check` reads `HOLDS (0 refusal(s))`.
No seam script is created, so the `tests/ci_budgets.json` raise does not arise.

What is still owed is the re-pin. Of #3947's rows, 41 still name
`tests/features.py`: 39 under `killed_by/fabric_learning.py/` and 2 under
`killed_by/price_model.py/` (`@module.CONST.130e5a38`, `PriceShapeLearner.fold.GUARD_OFF.8640956a`).
The checks that killed them moved. The fixer re-points each row to the
script that holds the check now, but only on a measured kill there
(`mutation_table.py`'s rule: "re-point a row only on a measured kill by a
driver still in the net"). It edits each row's `killed_by` and `reason` and
leaves `anchor` and `old` byte-identical, so `completeness_problems` reads
the row as before. A row whose site the new script does not kill keeps its
`tests/features.py` row and is listed in the body. The same rows are part F's
evidence (§6).

## 6. Evidence, by file

**Spike** (this seat, at da4b59e381, macOS; it never merges). The 13 part-F
patches went through `tools/audit/seat/mutant_run.py --spec <13> --cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"`.
Result: NULL SURVIVED; 12 of 13 KILLED; **74dbcc2e SURVIVED** (fixer note
f3b10a01). The 12 are non-findings at da4b59e381, already pinned by #3947's
checks, and their kill is the re-pin's measurement (§5). Spec and output are
`spike/specF.json` and `spike/specF.surface.out` at 4fdd9702cf, this ref's
first commit. Part F is
therefore one judge return of 12 and one triage, not 13 pins.

Per finding the fixer runs, in ADR-011's order, at its own merge base:

1. `python3 -I dev/audit/rounds/round11/PLAN/d3_fnstate.py dev/audit/rounds/round11/PLAN/D3-FOLD.json HEAD --group R11-D3-PINS-fabric --ids`
   (both files from e8aefbb452, run from a checkout that has them).
2. The probe at a826f55f8c, re-anchored. A probe recompiles a *coordinator*
   method from its source and asserts the anchor occurs once. The 22
   `changed` probes may need their `old` re-located, and the part-F probes need
   their arm re-pointed at the `fabric_learning` function the site now sits in.
3. The kill check. Part F: the spike's command. A site killed there is a
   non-finding at the base. List it for the judge, write no pin, and record the
   kill as the re-pointed row (§5). Part C:
   `dev/audit/rounds/round11/D3/pins-fabric/run.sh`, shaped like
   `dev/audit/rounds/round11/D3/pins-plant/run.sh`: one spec `guard_pins.json`,
   driven through `mutant_run.py --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"`.
   Run it once before the pins are written, to find the sites an existing
   check already kills (a non-finding), and once after, where every pinned
   entry must read KILLED.
4. Failing first: each pin fails under its patch and passes without it. Both
   runs go in the body, as the run.sh output.

**Mutation targets** are the 47 patches of `D3-FOLD.json`, each `old` widened
by neighbouring lines until it occurs once in its file at the base (the
sibling specs' rule). The four ambiguous texts are pinned in §1.

**Null controls.**
- `mutant_run.py`'s NULL mutant must read SURVIVED.
- Per pin, the probe's own null input must read the same in both arms
  (for example, a snapshot whose entries are not dicts for the three
  `_apply_learner_payloads` guards).
- For the re-pin, a comment-only edit of `fabric_learning.py` must survive
  `tests/features_surface.py`.

**Ledger.** One `killed_by` row per closed key, named by module, function,
mutant kind and key, written by `mutation_table.py --pin-killed` against the
base where it reaches the site; else by hand in the same form.

## 7. Budget, hot files, serial position, split

- **Budgets.** `tests/structure.py` measures `custom_components/` only, so a
  tests-only diff moves none of the metrics `tests/structure_budgets.json` keys
  (derive the list as the file's keys less `recorded_at`). The fixer confirms
  this with the scoped gate. `tests/features_frozen_budgets.json` is
  untouched, `tests/ci_budgets.json` is untouched, and the mutation ledger's
  kill rate can only rise. dS 0, as ADR-011 predicts.
- **Hot files.** `tests/guard_pins.py`, `tests/closures.json` (the new run.sh
  joins `tests/harness_headers.py`'s closure, as `pins-plant/run.sh` did) and
  `tests/mutation_ledger/`. #3977 (+1028 lines in `tests/guard_pins.py`) and
  #3978 (+932) are open on the same file. They land first; this group rebases,
  and `fixer.md` steps 2 to 8 re-run.
- **After-edges.** #3947 and #3845 are merged, and this note reads their
  result. #3907 rewrites `_interval_space_power` (b6ac2d53) and
  `_file_lead_predictions` (d915157f), but not the mutated lines. The b6ac2d53
  pin runs on a coordinator with no learned approach, where
  `draw_range.inside_approach` is `None` and the commanded total is main's.
  The d915157f pin asserts the lead predictions filed (the probe's `len4`
  arm: `[]` against an `IndexError`), not what `note_promise` is handed,
  which #3907 changes. Each pin should hold on main and on #3907's head; the
  fixer runs both pins at both. **If #3907 lands differently** (it moves either
  function, or the commanded total no longer falls back when there is no
  approach), re-run `d3_fnstate.py --between $(git merge-base origin/main <3907 head>) <3907 head>`,
  re-locate both sites by text, and rebuild those two pins only; the other 45
  are unaffected.
- **Split.** L holds. If the window runs out, ADR-011 part 6 applies. Part 1:
  the 10 medium sites, part F and the re-pin. Part 2: the low part-C pins,
  cut as `R11-D3-PINS-fabric-p2`.

### Notes for the fixer

- 74dbcc2e: at the tie `observed == rate` the two alphas differ by 1 ULP in the new rate (the judge's arm read `1.6564106040767905` against a value that differs in the last digits). Probe it at the base; a pin that asserts a last-bit float is no behaviour pin. Return it to the judge as a non-finding, or as an equivalent `survivor_triage` row, with the probe output. Carry: R11-D3-PINS-fabric (item f3b10a01)
- 425a9196 moves no plan action (`behaviour_differs_<phase>=0`): only the off-loop job count moves. Pin the job count the probe reads (`offloop_jobs_*`), not an action. Carry: R11-D3-PINS-fabric (item f3b10a02)
- f2a191b4's probe reads a DEBUG record count and the published flag, and the flag does not move. Pin the record through a `logging.Handler` on the coordinator's logger, as `_MoneyCount` in `tests/guard_pins.py` does. Carry: R11-D3-PINS-fabric (item f3b10a03)
- The 39 `fabric_learning.py` rows' killer, `tests/features.py`, is over `COSTLY_PIN_SECONDS`, so the sampled pool passes these sites over after two draws. Re-pointing the rows is what puts them back in that lane, and it is why the re-pin is worth doing. Carry: R11-D3-PINS-fabric (item f3b10a04)
- `fabric_learning` is in no `SEAMS` list of `dev/audit/harnesses/features_freeze.py`, so its spans vote `surface`. That is out of this group's scope (an instrument change under the freeze); it goes to the round-end instrument triage as a proposal, not an edit here. Carry: R11-D3-PINS-fabric (item f3b10a05)
