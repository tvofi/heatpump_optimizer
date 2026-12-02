R11-OWNER-COOLING-AUTORETURN: an opt-in return to heating from a cooling mode. This builds the approved design `design/R11-OWNER-COOLING-AUTORETURN` at 726e84d230 (`Design review: approve`), option (a).

A new option, `no_cooling_circuit`, is off by default and offered only once a mode select is configured. It declares that a cooling mode is never meant on this install. With it on, `supply_hold.return_heating` writes the heating counterpart to the mode select when the live select reads Cooling: Heating + DHW for Cooling + DHW, Heating for Cooling, each falling back to the other when the select does not offer it. The return runs at two points:
- in the cycle (`supply_hold.cycle_pass`), before `pump_signals.read`, so the same pass reads the select as heating and lands the switch-on the plan or a boost asks;
- in the supply gate (`supply_hold.supply_write`), before its cooling check.

Guards, in order: the option is on, the optimizer is not Off, the entry is not released, the select is live and reads cooling (never the cycle's last good reading), the slot is a writable domain, a heating mode is offered, and the last write in the episode is at least `RETRY_MINUTES` old. `fault_hold.consult` is checked last, so a pass refused for another reason moves no latch.

A new repair, `pump_mode_cooling_kept`, is raised once if the select still reads cooling `ECHO_GRACE_S` after a write. On an install with the option on it replaces the cooling repair. A refused switch-on still sets `cooling_asked`, so a lagged acknowledgement lands at the next step tick (#3864's P2).

`_option_for` and `_MODE_DOMAINS` move from `pump_arbiter.py` to `pump_mode.py` as `option_for` and `WRITABLE_DOMAINS`, beside the new `heating_for` and `write_mode`. This is the design's structure payment: `module_excess_loc` falls from 21428 to 21423, and it is recorded. The option is in `strings.json`, en/sv/de, `docs/configuration.md` and `README.md`. The owner-routed defaults are built: Q1 writes the counterpart, Q2 retries every `RETRY_MINUTES`, and Q3 has no early refresh.

**Departure from the design's evidence plan.** The design put its tests in `tests/features.py`. The features freeze (`dev/audit/harnesses/features_freeze.py`) refuses new spans and lines there, so the span is in a new seam script instead: `tests/features_actuation.py` (home seam actuation, 26 checks). It brings the freeze's plumbing: a `run.sh` line, a `case_select.SCRIPTS` entry, its closure, and the +2/+2 `ci_budgets.json` raise the freeze docstring prices (see `## Raise justification`). `tests/features.py` is byte-identical to main.

Other test-side edits:
- `config_flow_steps.py`: the registry render seed now holds a mode select, as it already holds a power switch for the frost hold, so the `when`-gated row renders.
- `dev/audit/rounds/round11/D12/s3/duties.py`: ported to `pump_mode.option_for`.
- `tests/entities.py`: the log-flood allow-list registers the two new warning lines beside `note_cooling`'s (N2).
- The golden `config_flow` fixture gains the option row; it is re-recorded and claimed in `tests/golden/claimed_drift.txt`.
- The mutation ledger drops six pins that the resolver move rewrote.

At this head `tools/pr/prepr.sh` ran with no step skipped, its CI predictor included. At the earlier head a41b229e1d, prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. The code steps ran beforehand as the scoped gate (`GATE_SCOPE=auto GOLDEN_MODE=drift`, `MODE: SCOPED -- 33 script(s) run, 3 scoped out.`) on this branch at f873cdae52. The scripts whose inputs moved after that run were rerun at the head: features_actuation, golden, structure, config_flow_steps, doc_claims, `env_drift.py --all <base>` and entities. Every red they printed is listed under `## Null control`.

After that, origin/main 42d4b33cf3 was merged in. Without the ledger merge drivers, `tests/structure_budgets.json` and `tests/closures.json` conflict, and the predictor refused the unmerged head. At the merge head a41b229e1d, these were rerun and pass: features_actuation (26/26), structure, `features_freeze.py --check`, config_flow_steps, doc_claims, golden (drift against the new base), the mutation harness (23/0) and `ci_predict.py` (no red predicted). The architecture score still reads `dS +0.0000 NULL`.

**The design's notes for the fixer, each built in this pull request:**
- N1: `InputReader` reads `hass.states` when called, so the cycle call sits before `pump_signals.read` at net zero lines.
- N2: the return's warning, and `write_mode`'s on a failed call, are registered in `tests/entities.py` beside `note_cooling`'s.
- N3: `tests/structure.py` re-measured at the base and the head; the move records `module_excess_loc` down.
- N4: the fault guard calls `fault_hold.consult`, which is what `fault_hold.gate` calls after #3872.

**Design items settled with no carry.** #3864's preconditions P1 and P2 are on main, as R11-OWNER-COOLING-GUARD is done. The return relies on `live.known` and on `cooling_asked` releasing a refused ON. The design's carry to R11-OWNER-MODE-LEGS (item return-mode-writer) has no live destination, because that group is done and on main. This branch starts from that main, and its return writes through `pump_mode.write_mode`.

**Carry 0 (roster, routed 2026-12-02 from the R11-ARBITER-PLANT carries handoff): not built in this pull request, by its own terms.** It reassigns button, entry_config and store in the features freeze's SEAMS table. It also moves the R10-DRAW-MAP-EVIDENCE part B span from `tests/features_surface.py` into `tests/features_actuation.py`. Its text says to build it once this group's PR is on main, because this PR creates that script and its `ci_budgets` raise. It stays on this group's roster entry for the follow-up that runs after the merge. Carry: R11-OWNER-COOLING-AUTORETURN (item carry-0-seams-after-merge)

## Head

e85a0773b5602a4e5fb4b439ce3f775e588c1994

`574498fd89` merges origin/main `6aee1e5b92` into `97729a40ca`, which adds one commit to `00daf997d3`, the `handoff/r11-owner-cooling-autoreturn` tip that merges the PR head `e848da373c`. That commit types `return_heating`'s entity as `str` within its complexity budget and probes the return's two bounds exactly, with the two pins those checks earn (see the red checks below). The merge conflicted only in `tests/ci_budgets.json`. There main had raised `script_runs_per_push` 60 -> 62 and `script_runs_full_case_pr` 72 -> 74 for its own new script, `tests/boost_duration.py`. Both scripts are counted, so the merged rows read 64 and 76.

Below it, `e848da373c` is `mutation-autofix`'s 17 pins. `05a8c0a370` is an unset-entity guard in `return_heating`, which this head replaces. `6970293a03` and `55b770023b` merge origin/main at the v10.1.15 stamp. `58e856be0b` adds only this PR's own row, `dev/programme/delivery/4006.md`, and `c0a8fed1e5` merges origin/main `c33242b84f` into the authored code head `a41b229e1d`.

## Mutation proof

`python3 dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py HEAD` copies HEAD with `git archive`, applies each mutant, and runs `tests/features_actuation.py`: `BASELINE 0 failing`, `RESULT mutants=23`, `RESULT survived=0`. Each mutant, with the number of checks that go red:

```
KILLED option guard (supply_hold.py): 2 failing
KILLED Off guard (supply_hold.py): 1 failing
KILLED released guard (supply_hold.py): 1 failing
KILLED live-cooling guard (supply_hold.py): 1 failing
KILLED writable-domain guard (supply_hold.py): 1 failing
KILLED no-heating-mode guard (supply_hold.py): 1 failing
KILLED cadence guard (supply_hold.py): 4 failing
KILLED fault consult (supply_hold.py): 1 failing
KILLED notice echo-grace compare (supply_hold.py): 3 failing
KILLED notice raise (supply_hold.py): 2 failing
KILLED episode end clears the record (supply_hold.py): 2 failing
KILLED end clears the notice (supply_hold.py): 1 failing
KILLED cooling_asked on refusal with the option on (supply_hold.py): 3 failing
KILLED ISSUE_COOLING suppressed with the option on (supply_hold.py): 3 failing
KILLED gate return before its check (supply_hold.py): 4 failing
KILLED cycle pass return (supply_hold.py): 4 failing
KILLED counterpart order, Cooling (pump_mode.py): 8 failing
KILLED counterpart order, Cooling + DHW (pump_mode.py): 1 failing
KILLED heating_for offered filter (pump_mode.py): 3 failing
KILLED write_mode refused answers False (pump_mode.py): 1 failing
KILLED write_mode not offered answers False (pump_mode.py): 1 failing
KILLED coordinator cycle call deleted (coordinator.py): 1 failing
KILLED coordinator cycle call moved below the read (coordinator.py): 1 failing
```

The two comparison bounds in `return_heating` that the pin run left alive are killed at this head by `tests/features_actuation.py`, each mutant applied by hand at the head:

```
KILLED echo grace >= -> > (supply_hold.py:252): 1 failing (cooling return: null control: the select still Cooling raises it)
KILLED retry cadence < -> <= (supply_hold.py:257): 1 failing (cooling return cadence: one write inside RETRY_MINUTES, ...)
```

## Null control

- **Failing first.** HEAD's `tests/features_actuation.py` was run against the merge base's `custom_components/` (9ad238f108): `19 of 26 FEATURE CHECKS (ACTUATION SEAM) FAILED`. The 7 that pass are the null controls and the no-write guards: the option off writes nothing, the gate alone with the option off writes nothing, and nothing is written when the optimizer is Off, the select is unavailable, the slot is a sensor, the select reads Heating, or the entry is released.
- **Option off.** At the head, the option off writes no mode and no switch-on and still raises the cooling repair, which is the base behaviour (`cooling return: null control: the option off ...`).
- **Reds the local gate printed that this diff does not cause:**
  - `optimality.py` `one|summer_negative|shoulder` (claim closed) and `stress.py` (timing, RSS and `shoulder: cheaper than holding the setpoint [4.67 vs 3.96]`): both fail the same way at the merge base 9ad238f108 on this host. Optimality fails on the same closed claim, and stress on the same `[4.67 vs 3.96]` plus CPU and RSS timing checks, which measure this machine.
  - `typing_ruler.py`: `/opt/hpo/venv-ha` is missing on this host.
  - `card.mjs`: out of memory on this host.
  - `entities.py`: only "a measured script's late-writing descendant is waited for, not recorded as nodata" fails, which reads Darwin's `/proc` gap. The `a3:`/`a4:`/`hb:` FAIL lines are the self-tests' planted outputs inside passing checks.

## Figures

none

## Red checks

- `budget-raise-gate / budget-raise-gate`: red by design until an approving review at this head. The `tests/ci_budgets.json` raise awaits mandate approval under 6893738184. It was 60 -> 62 (`script_runs_per_push`) and 72 -> 74 (`script_runs_full_case_pr`) at 58e856be0b, and is 62 -> 64 and 74 -> 76 over origin/main 6aee1e5b92, which took 62 and 74 for `tests/boost_duration.py`; `## Raise justification` records each payment tried and its `Architecture score: dS` line. No cheaper detector exists: the gate is the detector, and it answers at review time at no standing cost.
- `tests / typing`: red at 58e856be0b and at e848da373c on two mypy errors in `supply_hold.return_heating` (`union-attr` at the entity's domain split, `arg-type` at the `write_mode` call), because `heat_pump_mode_entity` is `str | None`. The guard `05a8c0a370` added (`if not entity or ...`) types clean, but it raised `return_heating` to cyclomatic complexity 26 over its budget of 25 (`tests/structure.py`: `FAIL functions_cc_over_15 26 > 25`). At this head the entity is the configured id or an empty string, and the lookup drops its own `None` branch. With no entity there is still no state, and the live-cooling guard returns first. `tests/typing_ruler.py --mypy` under the pinned `tests/requirements-typing.txt` toolchain reads `ALL 9 typing-ruler checks PASSED`, and `tests/structure.py` reads `STRUCTURE RATCHET PASSED`. A cheaper detector exists: the ruler under the pinned venv runs in about four minutes. It was not run before the a41b229e1d handoff, whose local gate set `typing_ruler.py` aside for a missing `/opt/hpo/venv-ha`. No countermeasure is built here.
- `tests / mutation`: red at 58e856be0b on 19 unpinned sites, and at e848da373c, after `mutation-autofix` pinned 17, on two `CMP_BOUND` survivors in `return_heating`: `now - last >= timedelta(seconds=ECHO_GRACE_S)` (line 252) and `now - last < timedelta(minutes=RETRY_MINUTES)` (line 257). Their checks probed past each bound. At this head `tests/features_actuation.py` probes each bound exactly, each mutant turns one check red (`## Mutation proof`), and both are pinned. `python3 tests/mutation_table.py --pin-killed --base origin/main` now reads `0 new unpinned site(s)`.
  At e85a0773b5602a4e5fb4b439ce3f775e588c1994 (`fb6c0d5225` plus a clean merge of origin/main): `--pin-killed` on 574498fd89 pinned the one site still open, `supply_hold.py:249 GUARD_OFF`, killed by `tests/features_actuation.py`; `PIN KILLED: 1 pinned, 0 left unpinned`; no survivors.
- `tests / closures`: red at 58e856be0b, `UNDER-SCOPED` for `tests/entities.py` and `tests/doc_claims.py`, each of which reads `tests/features_actuation.py`. Both closures list it at 00daf997d3 and at this head, so it is repaired. A cheaper detector exists: `tools/pr/ci_predict.py`, prepr's predictor step, in about 15 minutes. It names `entities.py` and was skipped at the a41b229e1d handoff (`PREPR_SKIP_CLOSURES=1`); it did not name `doc_claims.py`. No countermeasure is built here.


## Unpinned sites

- custom_components/heatpump_optimizer/pump_arbiter.py:1357 BOOLOP: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_arbiter.py:1357 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_arbiter.py:1359 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_arbiter.py:1748 BOOLOP: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_arbiter.py:1748 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_mode.py:338 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_mode.py:343 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_mode.py:349 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_mode.py:356 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/pump_mode.py:357 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:211 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:216 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:249 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:252 CMP_BOUND: pinned at this head (`tests/features_actuation.py` probes `ECHO_GRACE_S` exactly)
- custom_components/heatpump_optimizer/supply_hold.py:252 GUARD_OFF: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:257 BOOLOP: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:257 CMP_BOUND: pinned at this head (`tests/features_actuation.py` probes `RETRY_MINUTES` exactly)
- custom_components/heatpump_optimizer/supply_hold.py:262 RETURN_DEL: pinned by mutation-autofix (e848da373c)
- custom_components/heatpump_optimizer/supply_hold.py:267 GUARD_OFF: pinned by mutation-autofix (e848da373c)

## Raise justification

`tests/ci_budgets.json` `script_runs_per_push` 62 -> 64 and `script_runs_full_case_pr` 74 -> 76, over origin/main 6aee1e5b92. It was 60 -> 62 and 72 -> 74 over the earlier base. Main has since recorded its own +2/+2 for `tests/boost_duration.py`, and this branch's script is one more on top. This is the cost the features-freeze docstring prices for a new seam script, under mandate 6893738184 (scope all).

Payments tried: (1) the span in `tests/features.py`: the freeze refuses new spans and lines. (2) the span in an existing seam script (`features_plan.py`, `features_surface.py`): the freeze refuses a span whose home seam is another one, and this span's home is actuation (`features_freeze.py --seam`). (3) netting a script run out elsewhere: every other run in the lane is a distinct measured script, and removing one deletes working coverage, which rule 2 forbids. No payment improving the architecture exists for a count of script runs; the production half of the change pays its own structure row (`module_excess_loc` 21428 -> 21423).

Architecture score: dS +0.0000 NULL

## Forward-carry

none

## Friction

none

