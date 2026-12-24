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

## Red checks

- `tests/entities.py`, the EntryConfig census: red at `ca6960e5ec2e94eb214b86d15866045b3ddac130` on the new read in `entry_config.warn_refused_zone_groups`. Dispositioned here; the whole script passes, 3295 checks. Controls on the census alone: the reviewed head's lists refuse the module, a second read added to it is refused as stray, and the read removed leaves a stale row. The cheaper detector is that census, whose cost is the script's own run.
- `python3 tests/closure.py no-copies`: red at the same head on `_slot` and `_lost`, both only names that a test script also uses. Renamed; it exits 0. It is itself the cheap detector, seconds alone, and a scoped `prepr.sh` skips it, so it was run by hand.
- The log-flood barrier of `tests/entities.py`, red before that head, was repaired in it: the WARNING moved from the parse to setup.
- `tests / mutation`: red by construction on the sites under `## Unpinned sites`; `mutation-autofix` pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
