Mutation-test debt for `custom_components/heatpump_optimizer/name_match.py` (R11-MUTPIN-name-match). Lands the three pins the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/name_match` of 9b4c5e73a1), applied with `mutation_table.apply_drained` against this tree (result `changed`; `git diff --stat 004f30d3f5 3f27f27d60 -- custom_components/heatpump_optimizer/name_match.py` is empty, so every pin re-keyed on its own line), and kills the seven sites no closure driver killed with seven new checks in a new span of `tests/features_surface.py`, `R11-MUTPIN-name-match: the name matcher's guards and bounds`. `tests/features.py`, where the matcher's corpus checks live, is frozen (R11-OWNER-FEATURES-SPLIT: its `lines` cap refuses growth), and `dev/audit/harnesses/features_freeze.py`'s seam rule homes a span naming only `name_match` and `device_prefill`, neither in its module table, to `surface`; `tree_refusals()` reads 0 at the head. Kill rate 10/10 sites in scope killed and pinned; 0 equivalent, 0 gap. The one survivor-register row for the module, `name_match.py:score_name GUARD_OFF 9f3c78a6`, is now pinned and leaves `tests/mutation_survivors.json` by `record_survivors`' own rule (a row stays only while its anchor is unpinned on the same `old`); it was the register's only row whose anchor is not unpinned, so no other module's row moved. Re-measured at the merge base: the ten unpinned sites are the ten the box drew, at the same lines, and no other PR pinned any of them.

The seven survivors and what now kills each (all through the production symbol, no formula re-implemented):

- `score_name GUARD_OFF 9f3c78a6` (`if not wanted or not name:` to `if False:`): a phrase with no words divided by zero. Check: `score_name("outdoor temperature", "--")` and `(…, "")` are `0.0`, and `score_name("", "outdoor temperature")` is `0.0`; a raise is reported as a value, so the mutant fails the check rather than crashing the script.
- `_device_words CMP_BOUND c558a347` (`< 2` to `<= 2`): a two-record device lost its prefix. Check: two `rotenso_windmi_…` records give `("rotenso", "windmi")`, one record gives `()`.
- `_device_words CLAMP_DROP 4979b537` (`min(len(common), len(run))` to `(len(common))`): an entity id that is another's whole leading run indexed past its end. Check: `sensor.pump_outdoor_temperature` with `sensor.pump`, in both orders, gives `("pump",)`.
- `_names GUARD_OFF d3d6f9cc` (`if device and words[: len(device)] == device:` to `if False:`): the device's words were never stripped. Check: the entity-id name of `sensor.rotenso_windmi_outlet_water_temperature_t1` reads `outlet water temperature t 1` under the device `("rotenso", "windmi")`, unstripped under `()`, and the original name, which does not start with the device words, is unchanged in both.
- `_passes GUARD_OFF 9e954a9e` (the device-class filter to `if False:`): a Celsius sensor with no device class passed the outdoor role's filter. Check: `matches` on `Outdoor temperature`, °C, `device_class=None` is `[]`; the same record with `device_class="temperature"` fills exactly the outdoor role.
- `matches CMP_BOUND 1a9c0b53`, both mutants of the line (`best >= threshold` to `>`, and `best - runner_up >= margin` to `>`). Checks: under `name_score` fixed at 0.5, `threshold=0.5, margin=0.25` suggests the one candidate (score 0.5 on the threshold); with scores 0.75 and 0.5 the lead 0.25 equals the margin and suggests. The scores are dyadic, so the subtraction is exact. The margin mutant is also killed by `tests/features.py`'s existing genuine-tie check (`margin=0.0`), the threshold mutant by nothing at the base; the anchor pins both only when both die.

Carry 0 (R11-MUTATION-SURVIVOR-ROUTING, item d3950a78: a `gap` row carries `owner` and `due`): this PR writes no `survivor_triage` row of any verdict (`git diff --name-only 3f27f27d60 HEAD -- tests/mutation_ledger/survivor_triage/` is empty), so no row owes either key; the one register row it touches, `name_match.py:score_name GUARD_OFF 9f3c78a6`, leaves with its pin. The carry's control, `python3 tests/mutation_table.py --routing`, is not in the tree at 3f27f27d60 (`error: unrecognized arguments: --routing`), so it reads only after that group merges.

D12 combination matrix: no `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction. The name matcher serves the config flow's device pre-fill; the new checks reach the optional-sensor axis through the hard filter, each row asserted:

| record | role filter | device class | unit | suggested |
|---|---|---|---|---|
| `Outdoor temperature` | outdoor (sensor, temperature, °C) | `temperature` | °C | outdoor role (null control: the filter admits it) |
| `Outdoor temperature` | outdoor | none | °C | nothing |
| single record, scores fixed 0.5 | every temperature role | `temperature` | °C | one role, score on the threshold |
| two records, scores 0.75 / 0.5 | every temperature role | `temperature` | °C | the 0.75 record, lead on the margin |

## Head

`92267066605f451da44b3da8c2902dca14ea9c86` merges the authored code head `f90e85bbf3caef8afc48faedba38b46c672bea91` and then merges origin/main `c6e70c0b9c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

f90e85bbf3caef8afc48faedba38b46c672bea91, merge base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a (origin/main at 2026-12-06T10:40Z). The pull request read `DIRTY` at fdda72676b, so f90e85bbf3 merges origin/main 8a9c9a5e54 into it (fixer.md step 6).

Resolution delta, the only thing that moved since fdda72676b: one conflict, `tests/mutation_survivors.json`, taken as the union of both sides. Against 3f27f27d60 this branch deleted 5 lines (the `name_match.py:score_name GUARD_OFF 9f3c78a6` row) and main added 120 (24 nightly survivor rows, `ci: record nightly kills`); the merged file is main's with those 5 lines removed (`git diff origin/main f90e85bbf3 -- tests/mutation_survivors.json` is exactly that deletion) and fdda72676b's with those 120 added (`git diff fdda72676b f90e85bbf3 -- tests/mutation_survivors.json` reads +120 -0). It is valid JSON in `mutation_table.survivors_text` canonical form (131 rows). No other file was edited: `git diff --stat origin/main f90e85bbf3` reads the same 12 files, +159 -5, as `git diff --stat 3f27f27d60 fdda72676b`. One of main's 24 new rows, `name_match.py:_device_words CLAMP_DROP 4979b537`, measured at 3f27f27d60, names a site this branch pins; the union keeps it, because the record is no disposition (`unpinned_sites` never reads it, `tests/closure.py` lists the file `INERT`) and `record_survivors` retires a row whose anchor is pinned at the next `mutation-ledger-push`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`, the spec the drained `_device_words` guard's and the seven survivors' own mutants (`old` = the source line, `new` = the operator's text as `mutation_table.py --list` prints it), run at the head (the margin mutant in a second run of the same command, the first having reached this seat's 235 s tool bound after the seventh):

```
mutant_run: per-mutant timeout 109s = max(60, 3 x max(tests/features_surface.py recorded 36s, this host's baseline 26.0s))
SURVIVED NULL
KILLED 299_GUARD_OFF
KILLED 315_GUARD_OFF
KILLED 315_CMP_BOUND
KILLED 321_CLAMP_DROP
KILLED 339_GUARD_OFF
KILLED 349_GUARD_OFF
KILLED 409_CMP_BOUND_threshold
SURVIVED NULL
KILLED 409_CMP_BOUND_margin
```

and the same spec and command at the merge base 3f27f27d60, without the new span:

```
SURVIVED NULL
SURVIVED 299_GUARD_OFF
SURVIVED 315_GUARD_OFF
SURVIVED 315_CMP_BOUND
SURVIVED 321_CLAMP_DROP
SURVIVED 339_GUARD_OFF
SURVIVED 349_GUARD_OFF
SURVIVED 409_CMP_BOUND_threshold
SURVIVED NULL
SURVIVED 409_CMP_BOUND_margin
```

so every kill in `tests/features_surface.py` is the new span's. The six new `killed_by` records name `tests/features_surface.py`. The three drained pins keep the box's measurement in their `reason` (`seats/name_match/drain.log`: rc=0 failed=0 to rc=1 failed=1): `_device_words GUARD_OFF c558a347` by `tests/features.py`, `family RETURN_DEL da9e8e97` and `_device_words RETURN_DEL 8659d460` by `tests/typing_ruler.py`; neither script changes here.

## Null control

The NULL mutant (no edit) SURVIVED at both ends above. The unmutated head passes `tests/features_surface.py` (`ALL 511 FEATURE CHECKS (surface) PASSED`, the seven new checks among them; 504 at the base). The drain's own null control, `name_match.py:63 NULL_COMMENT`, survived every driver (`seats/name_match/drain.log`).

## Figures

- name_match.py unpinned sites, base 10 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/name_match.py' | grep -c UNPINNED` per operator; GUARD_OFF 4 -> 0 (12 listed), CMP_BOUND 3 -> 0 (5 listed), CLAMP_DROP 1 -> 0 (1 listed), RETURN_DEL 2 -> 0 (7 listed), BOOLOP 0 -> 0 (4 listed), CONST 0 -> 0 (2 listed); RAISE_DEL lists no name_match.py site. The 31 listed equal `mutation_table.inventory()` filtered to the module. Null control for the count: the base reading of 10, which a rule missing the sites would read as 0.
- Kill rate: 10 killed / 10 in scope (3 drained, 7 new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED name_match.py rows of `--list` over every LISTED operator.
- Survivor rows for name_match.py: `grep -c heatpump_optimizer/name_match.py tests/mutation_survivors.json` reads 1 at 3f27f27d60, 0 at fdda72676b, 2 at origin/main 8a9c9a5e54 and 1 at f90e85bbf3 (main's `_device_words CLAMP_DROP 4979b537` row, pinned here, retired by the next nightly push as above); `ls tests/mutation_ledger/survivor_triage/ | grep -c name_match` reads 0 at both.
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/features_surface.py` `ALL 511 FEATURE CHECKS (surface) PASSED`, each rc=0; `run.sh`'s run-always `tests/env_drift.py --claims-only`, `tests/closure.py selftest` and `tests/layout.py` rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Freeze: `features_freeze.tree_refusals()` (`dev/audit/harnesses/features_freeze.py`) returns 0 refusals at the head; `git diff --stat 3f27f27d60 HEAD -- tests/features.py` is empty. Null control: the first cut of this branch put the span in `tests/features.py` (+94 lines), and `tests/entities.py` refused it: `tests/features.py has 106546 lines, above the 106452 tests/features_frozen_budgets.json records`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

