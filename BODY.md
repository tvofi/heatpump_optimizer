R11-RECUT-dhw-charge-heat (#3769's open arm, D2-s3-08): the hot-water draw learner (`DhwProfileLearner`) booked the start dip of a charge the plan never flagged as a draw. R11-SEAM-learners part 2 (#3933) measured that the learner's whole input (time, reading, plan flag) is identical for that dip and for a real draw that triggers the charge, so no rule over that input separates them. This pull request gives the learner the input that does: the hot-water heat the heat counter delivered over each interval. It books each episode's draw by the energy balance.

Refs #3769 (its open arm, D2-s3-08; the roster derives no issue for this pull request to close)

## Architecture

**The input chosen: the heat counter's hot-water heat, set against the tank's net rise.** `heat_energy.HeatEnergyMeter.dhw_heat_step` (new) returns one cycle's counter step as a `HeatStep`. It carries two figures. `dhw_kwh` is the step at the meter's own `booked_dhw_share`, positive only where hot water is evidenced: the dwell saw the duty, or `unplanned_charge`'s tank rise past `UNPLANNED_CHARGE_RISE_K`. `dhw_max_kwh` is the most hot water can have taken: the dwell's share where observed, else the whole step. It is `None` unless the counter read at both of the cycle's instants and did not go back. It is also `None` unless the counter is declared to see the hot water (`CONF_HEAT_METER_SEES_DHW`) with no immersion element or pump heater on, the condition `observe_cycle` is now told (`sees_dhw`). The coordinator passes it to `async_learn_dynamics(tank, heat)`.

**The rule.** `dhw_learning.UnflaggedCharge` (new, beside `ChargeSettle`) holds an unflagged, unsettled, unfrozen interval whose beyond-standby fall books more than one counter step. Each later interval joins the episode while `dhw_kwh` is positive, or for `DHW_CHARGE_SETTLE_HOURS` until it is. The first interval after the heat stops joins and closes the episode, since its reading is clear of the dip. The held falls' draw is then `sum(dhw_max_kwh) - cap * (net rise + sum(standby))`. Each held fall keeps that share of its own beyond-standby part, clamped to [0, 1]: the episode never books more than the falls book one by one. The kept falls reach the usage hours and the draw statistics through `_learn_fall`, which the current interval's own path now shares.

**The draw that triggers a self-setting pump's charge** books what the balance leaves. That is the draw itself, since the charge's heat refilled it on top of the net rise. The dip books nothing, since the charge's heat covers the net rise alone. The balance uses `dhw_max_kwh`, the upper bound: space heat the counter saw over an unobserved interval inflates the heat, so it can only keep more of a fall, never erase a real draw.

**What an install without the input books: exactly what it booked before.** That covers no counter, a counter not declared to see the hot water, a heater on, a counter unread at either end, and a counter step coarser than the booking. Each gets `None` or is released at share 1. The null controls below measure it.

Alternatives rejected:

- **The pump's own hot-water flag (the mode dwell) as the learner's heating flag.** The unflagged charge would then look planned, and D2-s3-08's heated-interval rule would drop its dip. It would drop the triggering draw too: in m5_tankfall's `draw_then_charge` shape the draw lands on the interval ending at the first heated sample, which that rule refuses. The flag carries no energy, so it cannot tell the dip from the draw. It enters this design only as the dwell's share in `dhw_kwh`.
- **Widening `DrawStats.take_back` to any fold an unheated rise follows** (R11-SEAM-learners' design section 5). It erases the triggering draw, the carry's own finding, because the rise follows both shapes alike.
- **A rule over the readings alone** (tank rise past `UNPLANNED_CHARGE_RISE_K`): `unplanned_inputs_equal_draw_then_charge=True` at this head, as at the base, so it cannot separate the arms.
- **For an install without the counter, dropping the fall on any unflagged rise.** That under-books every real draw a self-setting pump answers, and an under-booked draw shrinks the p90 ready target, so the tank comes up short. The over-booking kept instead costs standby on a target one dip too high.
- **Moving the occurrence label into `dhw_draws`** (tried as a payment, reverted). `tests/entities.py`'s D17-s3-51 consumer census follows same-module parameters only, and lost sight of the in-force resolution.

## D12 combination matrix

The change reads the tank thermometer, the heat counter, the mode dwell and the plan split. Each row is pinned in `tests/features_inputs.py`'s #3769 span (the freeze's home for it: `features_freeze.py --seam`) unless named otherwise.

| axis | row | behaviour | pinned by |
|---|---|---|---|
| heat counter (optional) | absent | `heat=None`: books as before | `dip_none`/`draw_none` arms; harness `none` |
| heat counter | present, declared to see hot water | the episode rule | `dip_rise`, `dip_mode`, `draw_rise`, `draw_mode` |
| `CONF_HEAT_METER_SEES_DHW` | off (default) | no step: books as before | `_uf_w[1]`, `_rc_cyc[False]`, meter `unseen`/`default` |
| mode entity (optional) | absent | evidence on a rise past the band only, heat counted whole | `dip_rise`, `spread`, meter `rise`/`flat` |
| mode entity | present, live | evidence from the dwell's share | `dip_mode`, meter `observed_flat` |
| immersion / pump heater | on | no step: books as before | `_uf_w[2]` |
| counter resolution | coarser than the booking | not held: books as before | `coarse`; harness `coarse` |
| DHW | none (no tank sensor) | the learner is not called, as before | `tests/features.py`'s `#2499` check (`_r10do_notank`) |
| DHW | separate tank with diverter | the rule | every learner arm |
| DHW | combi store | unreached: the coordinator calls the learner only off a combi store (`not combi`, unchanged) | `tests/features.py`'s `R10-COMBI-TANK` spy |
| secondary heat | wood, wood coil or generic external heat | the fold's own skip while it heats: nothing books | `wood` arm |
| secondary heat | PV | unreached: PV feeds the pump's draw, not the tank outside the counter; a PV diverter is the immersion row | n/a |
| buffer, mixing valve, control surface, emitters, zones, cooling | any | unreached: none of them is an input the rule reads | n/a |

Null control: goldens byte-identical (`## Null control`). Perturbation: the counter dropped (`heat=False`), the mode entity dropped (`rise` against `mode`) and the counter's hot-water declaration dropped (`sees_dhw=False`) each move the rows that reach them.## Null control`). Perturbation: the counter dropped (`heat=False`), the mode entity dropped (`rise` against `mode`) and the counter's hot-water declaration dropped (`sees_dhw=False`) each move the rows that reach them.

## Head

717205a5840e59be5231deba1dda66f8ea034a83, measured against merge base 0dca3ae40a2b4215429fef610fdf3c5f73770c04 (`origin/main` at 2026-12-06T23:57Z; `git merge-tree --write-tree origin/main HEAD` reports no conflict).

## Mutation proof

- The fix's own revert, the coordinator's hand-off: `python3 tools/audit/seat/mutant_run.py --probe --diff 0dca3ae40a2b...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:6649 LINE_REVERT' --cmd "env PYTHONPATH=tests/hastub python3 tests/features_inputs.py"` printed `PROOF custom_components/heatpump_optimizer/coordinator.py:6649 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`.
- The rule: `mutant_run.py --diff 0dca3ae40a2b...HEAD --path custom_components --max-mutants 200 --cmd "env PYTHONPATH=tests/hastub python3 tests/features_inputs.py"` killed every drawn mutant of `UnflaggedCharge`, `_learn_fall`, `ChargeSettle.quiet`, `HeatEnergyMeter.dhw_heat_step` and `observe_cycle`'s step, and printed `SURVIVED` for these only. The dataclass defaults of `UnflaggedCharge.charged` and `heat_kwh` (CONST_SWAP, STMT_DEL) are set at every hold before any read, and are not ratcheted kinds. Three float-equality bounds (CMP_BOUND: `UnflaggedCharge.step` 69f247d5 and 79f82f21, `UnflaggedCharge._joins` 98274c5c) are triaged `gap` under `tests/mutation_ledger/survivor_triage/dhw_learning.py/`, each with both strict sides pinned. `heat_energy.py`'s LINE_REVERT of the `observe_counters(` argument line is equivalent: `heat_kwh` is that same expression, bound one line earlier. The coordinator call's GUARD_OFF is killed by `tests/features.py`'s `#2499` check (a tank reading reaches the DHW learner; `--probe` PROOF with that block as `--cmd`).
- Ledger rows this diff moved: `coordinator.py:HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF 70566ae1` -> `dcec4c58` (the PROOF above). `dhw_learning.py:DhwProfileLearner.async_learn_dynamics GUARD_OFF 8c4a78f5` -> `DhwProfileLearner._learn_fall GUARD_OFF 8c4a78f5`, the same line text, re-driven by `python3 tests/mutation_table.py --anchor "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._learn_fall GUARD_OFF 8c4a78f5" --scripts tests/features.py`: `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified`.

## Null control

- No counter: every learner arm with `heat=None` books what the base learner books. The harness's `none` arm reads 0.9280 kWh at both ends, and `tests/features_inputs.py`'s `dip_none` == `draw_none`.
- The plain-draw rows (`_uf_plain`, a Saturday and after a charge's provisional fold): the metered and the unmetered learner give equal bookings, day-type profiles and day counts.
- Goldens: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0dca3ae40a... ./tests/run.sh`'s `env_drift.py`: 37 fixtures `byte-identical`, and every `may-drift` fixture `did not move here`.
- The finder's harness at the head (below) reads its unplanned arm flat at both ends. It feeds no counter, so it is an install without the input, which this fix leaves alone by design.

## Figures

- Finder's harness, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py` (sha1 aa0c7910309b52c2e9502baad1cc27928ffa544f), at 0dca3ae40a and at the head alike: `booked_kwh_unplanned_max=3.0160`, `booked_kwh_draw_then_charge_max=3.0160`, `booked_kwh_long_max=0.0000`, `booked_kwh_short_max=0.0000`, `unplanned_inputs_equal_draw_then_charge=True`. Flat by design: it hands the learner no counter.
- Companion, `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py` (sha1 7a02177f81d5140e77370f76111caec3169093c2, landed here). The same m5_tankfall traces on a separate tank, with the counter's `HeatStep` per interval. Base 0dca3ae40a: `booked_kwh_unplanned_counter_max=0.9280`, `booked_kwh_draw_then_charge_counter_min=0.9280`, `booked_kwh_planned_counter_max=0.0000`, `booked_kwh_unplanned_none_min=0.9280`, `booked_kwh_unplanned_coarse_min=0.9280` (`learner_takes_heat=False`). Head: `0.0000`, `0.9280`, `0.0000`, `0.9280`, `0.9280` (`learner_takes_heat=True`). The defect arm falls to 0, and the null control (`draw_then_charge`) and the planned control stay put. Perturbation `--perturb-no-dip`: every arm reads `0.0000` at both ends.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, with `class_excess_loc` 16985 -> 16994 recorded (`## Raise justification`).
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- Scope: `python3 tests/closure.py select --diff 0dca3ae40a --workdir "$D"`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0dca3ae40a2b... ./tests/run.sh` ran them at 3fea869571, before the seam move and the last ledger rows. Its five reds were each repaired and re-run alone at this head: `tests/features.py` (spies; below), `tests/entities.py` (the D17-s3-51 census, then the features freeze) `ALL 2898 ENTITY CHECKS PASSED`, `tests/doc_claims.py` (the 40-word comment ratchet) `ALL 449 checks PASSED`, `tests/structure.py` `STRUCTURE RATCHET PASSED`, and `tests/typing_ruler.py` (mypy `--strict` on the step's narrowing and the trailing return) `ALL 9 typing-ruler checks PASSED` and `ALL 12 typing-ruler source checks PASSED`. The other 29 scripts were green in that run, `tests/stress.py` and `tests/harness_headers.py` included.
- `PYTHONPATH=tests/hastub python3 tests/features.py` at the head: `ALL 6457 FEATURE CHECKS PASSED` (the frozen script: two learner spies take the new `heat` argument, net 0 lines). `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 38 FEATURE CHECKS (inputs) PASSED`. `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 0dca3ae40a2b`; 30 unpinned sites, below.
- Typing: `/opt/hpo/venv-ha/bin/python -m mypy --strict ... custom_components/heatpump_optimizer` (the ruler's invocation) prints no error at the head.

## Raise justification

`class_excess_loc` 16985 -> 16994: `DhwProfileLearner` (506 -> 515 lines, past `GOD_CLASS_LOC_LIMIT` 300) takes the `UnflaggedCharge` field, the `heat` argument, the episode step, the released falls and `_learn_fall`. `_learn_fall` is shared with the current interval's path, which shrank by the same lines. Everything else the rule needs sits outside the class: `UnflaggedCharge`, `Held` and `HeatStep`.

Payments tried: (1) the occurrence label moved to `dhw_draws` (-5): taken, then reverted, because `tests/entities.py`'s D17-s3-51 consumer census follows same-module parameters only and the moved call hid the in-force resolution from it, so the census went red. (2) The spent `v4.0.0 T3` banner (-1): taken. (3) The D2-s3-08 note kept as its comment rather than a second docstring (-2): taken. (4) `async_load_profile` sharing `apply_payload`'s profile parse: net +2, the log and samples handling differs, not taken. (5) `normalize_profile` out of the class: a move with no simplification, and four tests reach it as a method, not taken. (6) The released falls' learning moved into `UnflaggedCharge` through callbacks: code moved off the measured class with no design gain, not taken. (7) The standby-cooling learner (`async_learn_cooling`, `apply_cooling_rate`, `set_cooling_rate`, `_standby_rate`) split into its own class: a real concern boundary, but outside this group's seam, with coordinator readers and four ledger rows to re-point, not taken here.

Architecture score: dS +0.0000 NULL

The raise is recorded under mandate 6893738184 (scope `all`, in force until 2026-12-15T12:00Z), with the reason in the commit message.

## Red checks

- `mutation` (predicted, `tests / mutation`): red on the 30 sites this diff adds with no ledger row, listed under `## Unpinned sites`. Each was killed in this branch's drive; `fixer.md` step 2 leaves `--pin-killed` to `mutation-autofix` (`ci-autofix.md`), whose commit pins them. The cheaper detector is `python3 tools/pr/ci_predict.py`'s mutation arm (seconds), which predicted it before the push; the survivors are triaged in the tree.
- `budget-raise-gate`: red by construction while `tests/structure_budgets.json` raises `class_excess_loc` 16985 -> 16994, until an approving review at the head: the owner's, or one under mandate 6893738184 reading `## Raise justification`. It is the raise's gate, not a defect. The cheaper detector is `python3 tests/structure.py` (seconds, run before every push), which caught the growth before any push; none cheaper exists.

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:1133 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:151 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:201 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:203 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:203 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:206 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:206 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:206 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:208 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:209 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:211 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:213 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:214 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:219 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:221 CMP_BOUND*2`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:221 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:225 CLAMP_DROP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:229 CLAMP_DROP*2`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:229 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:233 CLAMP_DROP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:236 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:555 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:563 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:573 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/dhw_learning.py:577 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/heat_energy.py:499 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/heat_energy.py:500 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/heat_energy.py:500 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/heat_energy.py:500 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)
- `custom_components/heatpump_optimizer/heat_energy.py:511 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed in this branch's drive of `tests/features_inputs.py` (`## Mutation proof`)

## Forward-carry

none

## Carries

- Carry 0 (D2-s3-08's unflagged arm, from R11-SEAM-learners carry 5): built here. The rule tells the dip from the triggering draw by the charge's metered heat against the net rise, with m5_tankfall's `draw_then_charge` shape as the null control (`## Figures`). Re-measured at 0dca3ae40a: `booked_kwh_unplanned_max=3.0160` against `booked_kwh_long_max=0.0000`, as the carry reads.
- Carry 1 (body item 19430434): built here. Its precondition is met: the input (the counter's hot-water heat against the tank's net rise), and what an install without it books (as before), both under `## Architecture`.
- Carry 2 (body item 988e6b41): built here, the same precondition as carry 1 from r11-repair-3933's body, met by the same input and rule.
- Carry 3 (item 33de40d6): already dismissed in the brief (#4044: an unmeasured hypothesis with no tank series in the tree). Nothing is built; `TANK_RISE_C` and `UNPLANNED_CHARGE_RISE_K` are unchanged.

## Friction

- `fixer.md`: cost: step 5's scoped gate met the features freeze (`dev/audit/harnesses/features_freeze.py`) only inside `tests/entities.py`, after a 13-minute run, where `python3 dev/audit/harnesses/features_freeze.py --check` answers in seconds. Carry: dismissed: one instance, and the freeze's own docstring states the rule

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
