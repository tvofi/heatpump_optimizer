R12-NZONE-SCHEMA. Built on #4897 (R12-SEAM-store), which is on main since; main is merged in, and the diff to review is `origin/main...HEAD`.

The zone-group schema that the other zone groups of Stage A build on (ADR-R12-032, `design/r12-nzone-physics-r2` at `b41ce49608a797377389793b51e61d57ec20d171`). No form writes it yet and no model reads it, so nothing changes for any install.

- `zone_groups.py` (new, pure): `ZoneGroupSpec` and `ZoneActuationSlot`; the reader `validate_zone_groups_payload`, which admits a stored list whole or raises `ValueError` naming the group and the rule; its inverse `serialize_zone_groups`; the symmetric `build_inter_zone_matrix`; and `legacy_zone_groups`, which states a house without groups as one zone or two floors, each figure the parameter itself.
- `CONF_ZONE_GROUPS` is one option key. `EntryConfig.zone_groups` parses it; a refused list reads as `()` and stays in the entry as stored. The entry's setup names the reason in one WARNING; the parse is silent, since some callers parse the raw entry on every state read. A settings reset and its undo keep it, the hidden actuation slot included.
- `store.DOMAINS["thermal_learning"]` declares the learned splits per group (`zone_loss_ratios`, `_samples`, `_anchors`, `_entities`), keyed by a new `slug` kind that asks `zone_groups.is_valid_group_id`. R12-NZONE-LEARNER writes them.
- `ThermalParameters.envelope_thermal_mass` sums the legacy groups in place of its own two-zone branch.

Behaviour to know:

- A load does not hold the groups to the plant; a save does (`wood_tank`, `room_entities`). Otherwise removing a thermometer, or adding a wood tank, would drop every group at the next start.
- A key this version does not know refuses the list. Ignoring it would lose it at the next save.
- Shares are relative weights and are stored as given. The legacy form puts the loss coefficients themselves there, so nothing is rounded.

## Departures from the brief and the design note

- "Retire inline two-zone checks in `entry_config.py`": there are none to retire, as the note's own table says. `grep -nE 'two_zone|upper_|lower_' custom_components/heatpump_optimizer/entry_config.py` lists the parsed keys the legacy form reads, the reset's wiring, and `FACTORY_PINNED`'s zone mode, which a house in auto mode needs because a reset drops the masses it is inferred from. The branch retired is `envelope_thermal_mass`, in `thermal_model.py`.
- `zone_bypasses_valve(p)` is not here. It reads `p.nzone_active` and `p.zone_groups`, which R12-NZONE-PHYSICS adds, and without a caller it would raise `dead_top_level_symbols`.
- The module imports `numpy`, which the note's import column omits and its `build_inter_zone_matrix` signature needs.

## What the next groups meet

Each point is already theirs in the design note (sections 3.1, 3.5 and 8), so none is a new carry. `carry_audit.py` routes both groups on `origin/handoff/audit-r12-roster`; the body lint still reads round 11's roster, which has neither.

- R12-NZONE-PHYSICS adds `zone_bypasses_valve(p)` beside `nzone_active`, and `ThermalParameters.from_config` holds the parsed groups to the wood tank itself, since `EntryConfig` reads them without the plant.
- R12-NZONE-PHYSICS divides each share by its sum: they arrive unnormalised.
- R12-NZONE-CYCLE-SURFACE adds `label` to `diagnostics.TO_REDACT` before any form writes one: it is free text in the entry's options.

## Alternatives

- Range checks in `ZoneGroupSpec.__post_init__`: the legacy form must carry a stored figure as it is, out of range or not, so the check sits at the payload.
- A list of known keys beside the dataclass: a second owner of the field names. The reader writes the parsed group back and compares instead.
- The conductance rules repeated in the reader: it builds the matrix, which owns them.
- A budget raise for symbols without a caller: not needed, each one is reached.
- Setup's read of the stored groups, in place of the census classification: no existing reader answers it. `EntryConfig.zone_groups` is the parse, `()` for a refused list as for none, and it drops the reason. A refusal field on `EntryConfig` would be state for one log line; an iteration over the fields to find the key would hide the read from the census. So `entry_config.py` joins `_EC_MIGRATED` with this one site dispositioned, and any later read in the module is refused; a module-wide `_EC_RESIDUAL` row would admit it.

## Head

`875864e07b5c0677edc5093e63c0974261220ee1` is `08b653e8` with #4909's `30cde02f` (one comment split) merged in by the repository's merge drivers, with no hand resolution.

`08b653e8266a24ef5a31945e6135c81e965fe342` is `dba91e16` with #4909's fix `ab8f1d38` merged in by the repository's merge drivers, with no hand resolution.

`dba91e161cc472ff6facc03a0b9c72c77ed44413` is the reviewed head `2d9479b74e` with `c93e0369` (#4845, #4880, #4879 and main) merged in by the repository's merge drivers; it lands after #4845, #4880, #4879 and R12-EVAL-REGRET-INSTALLS.

`2d9479b74e15db7a5bca0523d4694e53dc01b3b5`: main merged in at `29be5a78490e575a46c17cc2798f3d868a6f12c8` by the tree's merge drivers, without which `tests/closures.json` and `tests/structure_budgets.json` conflict. Since the reviewed `ca6960e5ec2e94eb214b86d15866045b3ddac130` this branch's own delta is two names in `zone_groups.py` (`_slot` is `_read_actuation_slot`, `_lost` is `_lost_keys`, no behaviour) and one classification in `tests/entities.py`. `dev/audit/config/scopes.json` is main's. Main moved while the suites ran, so each figure names its tree:

- this head: `tests/features_inputs.py`, `tests/structure.py`, `no-copies`, and the EntryConfig census of `tests/entities.py` alone;
- its first parent `1b8eaba34b111c7a9b1a0b6ef91a6e0041890ee6` (main at `0ad00ad3c490ca5b405179bdf6f703acc335f069`): `tests/entities.py` whole, the golden drift, the `PROOF` line, the score;
- `9d9115465e3ea12ad5733e65ca9c90def4ae3ecb` or its parent (main at `9f4fa043ef2479bdf117be9265ed451635d18163`): the rest of the scoped gate. The later trees differ from it by main's own commits only; it was not run again on them, and CI runs it.

Not taken again, since only names moved: the sweep of every mutant under Mutation proof, and the 20,000 houses under Null control.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant '<site>' --cmd 'python3 tests/features_inputs.py'`:

- `PROOF custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Every mutant `--list` draws from `custom_components/` was driven against the new checks alone, taken out of `tests/features_inputs.py` as one block, and so were the `BOOLOP`, `CONST` and paired `CMP_BOUND` sites `ci_predict.py` lists beside them. Two survive, both equivalent: the `TYPE_CHECKING` guard (triaged in `tests/mutation_ledger/survivor_triage/zone_groups.py/`; `tests/typing_ruler.py` is green under it) and `store.py`'s `LINE_REVERT`, which spells the shared `_LOSS_RATIO` out again.

Carried survivor, `const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4` (run 50704142578): `tests/guard_pins.py` passes on the head and fails 1 of 636 under the mutant, by the check main already had. It is pinned to that script and its row leaves `tests/mutation_survivors.json`.

## Null control

- An entry without the key parses to `()` and its setup logs nothing, and `legacy_zone_groups` states its zones; no consumer reads either yet.
- Beside the refused payloads, the same payloads on each rule's edge are admitted.
- `envelope_thermal_mass` equals the replaced expression bit for bit on 20,000 random houses, half with two floors.
- No golden fixture or claim file is edited.

## Figures

- `python3 tests/features_inputs.py`: passes, with the 23 new checks.
- `python3 tests/structure.py`: passes; `class_excess_loc` 16209 to 16207, recorded. No raise.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS +0.0000 NULL`
- The scoped gate, `tests/closure.py select`: every script it names was run, on the trees under Head, and exits 0 but `tests/harness_headers.py`, where 1 of 112 checks fails on the speed of the box: `sysid_estimator_frontier.py` is held to 240 s of CPU and took 371 s. Run beside each other there, `origin/main` took 403 s and `9d911546` 383 s, so the branch does not slow it. `tests/golden.py` is replaced by its drift form, `python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture, 57 scenarios.
- Domain of the reader: the `_ZG_REFUSED` table in `tests/features_inputs.py`, each payload one step outside a rule with the words its refusal must carry, and nine payloads on the edges.
- Seams: `git grep -n 'legacy_zone_groups\|validate_zone_groups_payload\|is_valid_group_id' -- custom_components` lists every caller of the module.

## Setup matrix

| setup | behaviour | checked by |
|---|---|---|
| one zone | the group `house`, slab-heated; parameters untouched | `tests/features_inputs.py` |
| two floors | the groups `upper` and `lower`; the lower one bypasses the valve only where the slab is fed direct | `tests/features_inputs.py` |
| two floors with a wood tank | no circuit bypasses the valve; a save of groups that would is refused | `tests/features_inputs.py` |
| no room list, or groups of one room | groups without rooms are admitted; one room is an ordinary group, so one group per room needs no migration | `tests/features_inputs.py` |
| hot water, combi tank, hybrid source, control on or off | not read by the schema | `tests/features_model.py`, `tests/features_surface.py` |

## Unpinned sites

- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:643 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_inputs.py` fails on it.

Carried in from #4909's commits (`c93e0369`), which this head contains; the sites and answers are #4909's own:

- `custom_components/heatpump_optimizer/coordinator.py:1665 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1709 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7080 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:737 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:837 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:851 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:21 CONST`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:66 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:70 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:76 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:78 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:82 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:89 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:93 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:104 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:110 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:112 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:119 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:138 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:141 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:143 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:148 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:153 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:160 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:171 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:195 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:198 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:201 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:242 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:249 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:260 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:270 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:283 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:288 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:294 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:298 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:301 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix

## Architecture score

- coord_footprint: 2509 at main 29be5a78 and 2515 at `dba91e16` (job 159334700160). The rise is the stack's that the head contains: #4907 adds ten (a failed cycle hands its writes back, a failed or refused write reaches the step tick, a release to an absent entity stays owed) and #4845 takes three off, which is 2516; this change takes one off that.

## Red checks

Carried in from #4879's commits, which this head contains; the answers are #4879's own:

Carried in from #4880's commits, which this head contains; the answers are #4880's own:

Carried in from #4845's commits, which this head contains; the answers are #4845's own:

Carried in from #4855's commits, which this head contains; the answers are #4855's own:

Carried in from #4907's commits, which this head contains; the answers are #4907's own:

Carried in from #4843's commits, which this head contains; the answers are #4843's own:

- `governance / wave-script` at `c0d43e053a` (job 159140921162): `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904
  repaired it. This head holds #4904, and the same check is green on main `7e94959a` (job 159154055304). The cheaper detector is the script itself, run locally.
- `gate` at `c0d43e053a` (job 159146400444): it aggregates that red and runs that were cancelled before a verdict, `governance / env-matrix` among them.
- `check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): refused this diff merged with main `7e94959a`; repaired as described under `## Head`. That command is
  the cheaper detector; it exists.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
Repair round 1: `tests/entities.py` caught `archscore.shared_inplace_writes` above its `ci_budgets.json` row on a draft of this repair, before any push. The seeding became a method of the class that owns the fields. No CI run exists at the new head.

- `tests / typing`: red on a commit of the batch below this head, not on this group's. Of the 11 commits in `origin/main..3a00e18d32`, the check ran on three and none failed: `3a00e18d32` and `8f4b36f271` success, `74a9878f59` cancelled. `tests/typing_ruler.py` exits 0 at `6acc8043fc`. The cheaper detector is that script, 23 s here, already in the scoped gate.

- `governance / policy-docs` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / closures` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: `tests/class_ratchet.py` read N-stale-step-actuation 31 above its record of 30 before this merge. The cause was the enumerator, fixed by #4873, which this head now holds: the script exits 0 here with every count at its record.
- Repaired here, both red at `8f4b36f271` (run 51210915602) and green at main `c2f41ca8ac`:
  - `tests / fast (3.14, 2/4)`: `tests/entities.py` had 3 failures because `ComfortLearner.observe_quiet_period` was not in the N-confounded-learner census. It is registered as guarded.
  - `tests / fast (3.14, 3/4)`: N-silent-zero read 53 above 52. A setpoint override refused by a freeze now logs the reason instead of returning silently.
  - `tests / mutation`: 26 unpinned sites. All 26 are pinned here by `tests/mutation_table.py --pin-killed`, 0 left.
- Cheaper detector: `tests/class_ratchet.py` takes under a minute, and the fixer's scoped gate already names it. The first handoff did not list it.

- `pr-contract / pr-contract`: red at `1959104b71` (job 159182258617, a commit of #4859 that this head holds) because the body then did not name `governance / wave-script`; no code check. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body` with the red list, which answers in seconds.


`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. Main holds #4874's enumerator, and against it this head reads `P11` 19 against 19 and `N-swallowed-failure` 54 against 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of the pull request's history, from the batch once merged into it. At this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` repaired it there; the rebuild records the same entries again with the tool, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict. At this head, one pass on a four-core cloud box against main `d46b45d398`, is green: 136 of 136 checks, the whole-solve CPU median 1.109x of the baseline beside it.

`tests / mutation`: red before the review repair on sites with no ledger row; each now has one, and none is unpinned at this head. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

`check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): red on the earlier rebuild once merged with main, D5 seat `s2` over 4500 units; repaired by the seat move under `### What changes`. That command is the cheaper detector, it exists, and it answers in seconds.


- `arch-score / arch-score`: red at `b1ba6677b1` (job 159226021949) because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. The cheaper detector exists: `python3 tools/audit/archscore/score.py --diff <merge base>` before the push names the metric, and it answers in minutes.

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `tests / closures` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: red on the class ratchet, `N-stale-step-actuation` seams=31 above 30 (#3764); the row `tests/class_ratchet.py` below answers it.
- `gate`: the aggregate. Job 158275950279 at `81019ef910` failed because run(s) 51231848083 and 51239601440 at that head were still being judged and their gate decides; its log names no failed lane. It has no cause of its own and no cheaper detector.
- `tests/class_ratchet.py`: was red at `2479d9c289`, `N-stale-step-actuation` 31 against its recorded 30 (#3764). The added row was `_freq_view`, which publishes a dict and writes to no device; the old enumerator joined calls by bare name. #4873 is now on main and resolves the receiver: at `638142e321df70fcb00cc6abe9baf4b22d3987e2` the class reads 26 at its recorded 26, and `python3 tests/class_ratchet.py` ends `failed=0`. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/ratchet.py --class N-stale-step-actuation` before the handoff.
- `tests / typing` (job `158180632437`, at `d78ba59519`): red on a commit of #4842 that the batch tree carries, one mypy error above the recorded 0. It is not this group's: the lane's pinned mypy passes on the base and on this head (`python tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED` at both). No cheaper detector is owed here.
- `tests / mutation`: was red on the 21 unpinned sites, which are now pinned in this diff. Cheaper detector: `tools/pr/ci_predict.py --only mutation`.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.


- `governance / wave-script` at `81a35b0c` and, below #4843, `1959104b` and `c0d43e05`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `81a35b0c`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4859, #4907, #4855): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / mutation` and `tests / mutation-autofix` at `ad1ea5dc9a`: the unpinned sites of finding 1, repaired here. The cheaper detector exists: `tools/pr/ci_predict.py` lists added unpinned sites before a handoff, and it lists none now.
- `tests / fast (3.14, 4/4)` at `ad1ea5dc9a`: `tests/class_ratchet.py`, N-swallowed-failure 56 over 54, inherited from main. Main repaired it in `0c3dbf01`, which this head contains; the script passes here. The same script runs locally before a handoff.
- `tests / closures` at `ad1ea5dc9a`: cancelled, no failing script named. No cheaper detector: the limit is the runner's.
- `gate` at `ad1ea5dc9a`: the aggregate of the above. It has no cause of its own.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: on `main` in `tests/entities.py`, on a line this pull request does not change. The template is rendered in a test and compared as text. No cheaper detector: the alert is CodeQL's own.


- `governance / wave-script` at `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `c70ca3d1`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.


- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / fast (3.14, 3/4)` at the reviewed head: `tests/doc_claims.py` #4476, the untyped `entry`. Repaired; the script is green here.
  Cheaper detector: that script itself, 210 s, which the scoped gate selects for this diff.
- `gate` at the reviewed head: the run that holds that shard aggregates it; the edit-triggered run names no defect, as the review read it.
- `tests / closures` at e3bcf5b88e: `COPY-CLAIMED`, `ISSUES` in `tests/validate.py`. Repaired by the rename. Cheaper detector: `closure.py no-copies`, about 12 s;
  `prepr.sh` runs it, and `PREPR_SKIP_CODE=1`, which this branch's handoffs set, skips it.
- `tests / mutation` at e3bcf5b88e: `ADDED UNPINNED` on the three guards above. Repaired: all three are pinned. Cheaper detector: `prepr.sh`'s
  unpinned-sites step, which had named them.
- `pr-contract` at e3bcf5b88e: the body did not name `tests / closures` under this heading. Repaired by the line above; the check re-reads the body when it is updated.
- `gate` at e3bcf5b88e: aggregates the reds above.

At this head, everything below it included, against origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16174 (main 16227), `max_class_loc` 7312 (main 7380), `module_excess_loc` 21313 (main 21371)), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a` and the D5 and D6 unit count (D5 `s2` 4160 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.

At `ab09cd6f`: `tests/validate.py`, `entities.py`, `doc_claims.py` and `class_ratchet.py`, the scripts the delta since 404749e2ca selects, exit 0,
and so do `structure.py`, `guard_pins.py` and `closure.py no-copies`. The rest of the scoped gate is CI's.

Local: `GATE_SCOPE=auto GOLDEN_MODE=drift` run of `tests/run.sh` on the parent commit, 43 scripts passed, 2 scoped out, `stress.py`,
`harness_headers.py` and `env_drift.py --all` included. 
At the merged head 404749e2ca0d70acabccba9cf092b76d96aae6a4, against 9e8d9ab5f8: `tests/features_surface.py`, `entities.py`, `doc_claims.py`, `class_ratchet.py`, `structure.py`,
`typing_ruler.py`, `guard_pins.py`, `features.py`, `features_plan.py`, `features_inputs.py` and `config_flow_steps.py` exit 0, and so does
`env_drift.py origin/main --all`. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad; with `--drop`, 56 bad.
The other scripts the scoped gate selects were not run at this head; CI runs them.
At the previous merged head 21b15ccd13238630bd97901d2f10990994ae23ca: the 41 scripts the scoped gate selects against 5edddfc24f were run; 40 pass and `tests/harness_headers.py` has one red (next lines),
some of them by `tests/run.sh` in drift mode and the rest directly, `tests/golden.py` through `env_drift.py --all`; `tests/stress.py` and
`tests/harness_headers.py` ran alone. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad, and 56 bad with `--drop`.
`tests/harness_headers.py`: 111 of 112, twice; `sysid_estimator_frontier.py` reads 264 s and 261 s of CPU against its 240 s headroom, while one run
of the script on plain main passed. The harness costs what the box's load makes it cost: two copies of each tree run at the same moment read 269 and 273 s
at this head and 286 and 288 s on main, and run alone 189 s here and 216 s on main, with the same RESULT values. It imports `sysid.py`, `thermal_model.py`
and `presets.py`, which this diff does not touch. CI's own run of the script decides.
The proofs under `## Mutation proof` were not re-taken: the lines they name are unchanged, and their numbers are those of the head they ran at.


- `tests/entities.py`, the EntryConfig census: red at `ca6960e5ec2e94eb214b86d15866045b3ddac130` on the new read in `entry_config.warn_refused_zone_groups`. Dispositioned here; the whole script passes, 3295 checks. Controls on the census alone: the reviewed head's lists refuse the module, a second read added to it is refused as stray, and the read removed leaves a stale row. The cheaper detector is that census, whose cost is the script's own run.
- `python3 tests/closure.py no-copies`: red at the same head on `_slot` and `_lost`, both only names that a test script also uses. Renamed; it exits 0. It is itself the cheap detector, seconds alone, and a scoped `prepr.sh` skips it, so it was run by hand.
- The log-flood barrier of `tests/entities.py`, red before that head, was repaired in it: the WARNING moved from the parse to setup.
- `tests / mutation`: red by construction on the sites under `## Unpinned sites`; `mutation-autofix` pins killed sites after the push.

## Approval

Pending `@tvofi` approving review: the diff against main shows `dev/governance/dimensions/D15.md`, which is R12-EVAL-regret-installs' edit (#4909), carried in by this head, not this change's.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
