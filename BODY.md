R12-SEAM-services-repairs (`ADR-R12-011`: a handler logs or raises, never both). The body published earlier on this topic described R12-SEAM-learners-admission; the code was this group's, and this body replaces that one.

- #4467: `handle_diagnose_interval` and `DiagnoseIntervalButton.async_press` raise without a WARNING first; the worker's own text stays at DEBUG and as the chained cause.
- #4468: an unbridged price failure, a refused token and an unexpected update error log at DEBUG and raise; Home Assistant's coordinator writes the one ERROR and the one recovery INFO. A bridged outage never fails the refresh, so its WARNING and its recovery INFO stay. The entry-held latch for unexpected errors is gone with the line it latched.
- #4453: `apply_topology` judges the layout on the stored configuration with this call's `dhw` and `wood` applied. That alone would have broken the setup tab: its tank buttons sent the published layout with each toggle, so wood-off on a `two_tank_4way` install would be refused. `layout` is therefore optional, an omitted one leaves the stored choice alone, and a tank button names only the tank it switches. A call naming nothing writes nothing.
- #4694: one spelling of a float range (`_float_range`) and one validator per hour and fraction setting.
- #4466: `debugger._dumps` and `_parsed` map non-finite floats to null, so a stored snapshot written before this change is also read clean.
- #4470: the `accuracy_drift_rolled_back` repair states what to check, as the plan's architect note asks. The alternative in the issue, announcing the rollback outside Repairs, would remove a persistent notice users see today and was not taken.
- #4476: the entry parameters are typed `HeatPumpOptimizerConfigEntry`, and `tests/doc_claims.py` now counts `Any`, `object` and missing annotations.

No issue was fixed another way on main: each one's harness still reads the defect at the merge base (`## Null control`).

Closes #4467
Closes #4468
Closes #4453
Closes #4694
Closes #4466
Closes #4470
Closes #4476

### Behaviour per supported setup

Only #4453 differs by setup; the other fixes read no plant axis. Each row is a cell of the round-trip check in `tests/features_surface.py`: a tank button pressed off and on again (or on and off), both calls accepted, no layout written, and the model back on the layout it started from.

| setup | layout before | after the hot-water button twice | after the wood button twice |
|---|---|---|---|
| no hot water | `no_valve` | `no_valve` | `no_valve` |
| one zone | `single_tank_valve` | same | same |
| several zones, slab fed direct | `valve_upper_direct_slab` | same | same (`two_tank_4way` while wood is on) |
| combi tank | `single_tank_valve` | same | same |
| separate tanks, layout derived or stored | `two_tank_4way` | same | same (`single_tank_valve` while wood is off) |
| hybrid, stored single-tank layout | `single_tank_valve` | same | same |

### Not built: the five carries

Carries D17-s3-02, D10-s2-02, D17-s3-03, D17-s3-05 and D1-s3-79 are not in this diff. `REGISTER-r12.json` holds their verdicts only, and no ref on origin carries their claim, evidence or harness; the same ids in round 11 name other findings. Without the text, neither liveness at main nor the owning file can be checked. They need their finding text pushed before any seat can build them.

## Head

`347318b4ecc36463d040d7f74faf83f777be532c`

`PRE-PR: 347318b4ecc36463d040d7f74faf83f777be532c 0000000000000000000 rc=0` (scoped: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; the suites the gate scope selects were run separately)

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD`:

- `PROOF custom_components/heatpump_optimizer/services.py:1544 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (#4467)
- `PROOF custom_components/heatpump_optimizer/debugger.py:168 LINE_REVERT: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit` (#4466)

By hand, one edit each in a worktree copy, the suite green before it:

- #4453, `**toggles` dropped from the validated configuration: `tests/features_surface.py` fails "apply_topology validates layout against data | options | this call's toggles".
- #4453, the tank button sends the layout again: `tests/card.mjs` fails "a tank toggle names no layout, so the stored one is kept".
- #4468, the unbridged branch of `note_price_outage` back at ERROR: `tests/features_surface.py` fails "through DataUpdateCoordinator.async_refresh(), two cycles lost to an unexpected error, or to a price source with nothing published, log one ERROR".
- #4470, the old repair sentence back: `tests/features_surface.py` fails "the accuracy_drift_rolled_back repair says what to check".
- #4476, `async_setup_debugger`'s entry back to `Any`: `tests/doc_claims.py` fails "no entry/config_entry parameter reading ConfigEntry attrs is typed Any, object, or unannotated".
- #4694, `_UNIT_FRACTION` starting at 1.0, or the idle hot-water range starting at 6: `tests/features_surface.py` fails "every range spelled through a shared validator takes both its ends".

## Null control

Finder harnesses from `refs/heads/r12pre/find/*`, run at the merge base `c2f41ca8ac4ee9382702b0d19c31ab8dfb575871` and at `347318b4ec`, each named with its sha1:

| issue | harness (sha1) | metric | merge base | head | unmoved control |
|---|---|---|---|---|---|
| #4467 | `A_action_exceptions.py` (`6d59f14e437d`) | `log_and_raise` | 2 | 0 | `bare_raise`, `swallowed` 0 at both |
| #4468 | `B_setup_log_raise.py` (`dbaaacfcd0fd`) | `warn_logs_per_not_ready_retry` | 1.00 | 0.00 | `B_setup_log_raise_null.py` (`116f7bc6dbe9`): `null_issues_warn_logs` 0 at both |
| #4468 | `B_setup_log_raise.py` | `warn_logs_before_auth_failed` | 2 | 0 | `auth_raises_config_entry_auth_failed` 1 at both |
| #4468 | `C_logcount.py 5` (`dbe83bbea129`) | loss lines, recovery lines, on each of its three failing paths | 2, 2 | 1, 1 | its bridged-price, weather and Open-Meteo lines are the same at both |
| #4453 | `svcA_topology_toggle_order.py` (`11985f2a3173`) | `mismatches` | 3 | 0 | `--perturb` at the merge base reads 0 |
| #4466 | `g2_diagnostics.py` (`c243b3287c37`) | `nonfinite_cells` of 24 | 6 | 0 | `crashes`, `missing_sections`, `privacy_leaks` 0 at both |
| #4470 | `g2_repair_issues.py` (`f79b476560c8`) | `no_action_keys_raised` | 1 | 0 | `write_failed_raised` 1 at both; the repair is still delivered at the head |
| #4476 | `entry_any.py` (`e658c8172c03`) | `entry_any` | 16 | 0 | `unconfirmed_entry_params` 110 at both |
| #4694 | `m7_prototype.py --null` (`78b7a1a62d75`) | `literal_clone_copies` | 107 | 95 | `duplication_copies` 9, `shape_copies` 29 at both |

The #4453 harness's second metric, `layout_after_wood_round_trip`, goes from `single_tank_valve` to `two_tank_4way` for the wrong reason: it still names the layout, so its wood-off call is refused and wood never goes off. The round trip as the card now makes it is the check behind the table above; at the merge base every one of its calls is refused.

The range table for #4694 also passes with the merge base's `services.py` in place, so no accepted range moved.

## Figures

- `python3 tools/audit/archscore/score.py --diff origin/main`: Architecture score: dS +0.1699 (`literal_clone_copies` 107 -> 95)
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no budget raised

## Unpinned sites

Each was run as a mutant and killed by the named suite; `mutation-autofix` records the pins.

- `custom_components/heatpump_optimizer/coordinator.py:6024 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:6105 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:6775 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:6799 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:6803 RETURN_DEL`: killed by `tests/typing_ruler.py`
- `custom_components/heatpump_optimizer/debugger.py:158 GUARD_OFF`: killed by `tests/debug_collect.py`
- `custom_components/heatpump_optimizer/debugger.py:160 GUARD_OFF`: killed by `tests/debug_collect.py`
- `custom_components/heatpump_optimizer/debugger.py:162 GUARD_OFF`: killed by `tests/debug_collect.py`
- `custom_components/heatpump_optimizer/debugger.py:164 RETURN_DEL`: killed by `tests/debug_collect.py`
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:104 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1131 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1179 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1179 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1192 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1192 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1197 RETURN_DEL`: killed by `tests/typing_ruler.py`

The six `if TYPE_CHECKING:` guards and the trailing `return None` in `_fetch_tibber_prices` are triaged as equivalent under `tests/mutation_ledger/survivor_triage/`.

## Red checks

- `mutation` (`tests / mutation`): red by construction on the 17 sites under `## Unpinned sites` until `mutation-autofix` pins them. No cheaper detector is owed: `tools/pr/ci_predict.py` names the same sites before the push, and each is already shown killed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
