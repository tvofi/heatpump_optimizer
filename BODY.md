Publishes the six room-source entity roles `room_source_{a,b}_{surface,power,flag}_entity` as `setup_topology` slots (#4301 body item 53f6faa5, owner order 2026-12-15; carried by R11-OUTSIDE-WOOD-MASONRY-HEATER-P2 Forward-carry item fc939598). Group R11-ROOM-SOURCE-ROLE-SLOTS, stacked on R11-OWNER-ROLE-SLOT-PICKERS (#4347): cut from #4347's head `e45f735d36fc095ebfae5601c12d128e686007ac`, so its diff against main includes #4347's until that merges.

- `room_source.ENTITY_ROLES` keys the six rows `(config key, slot, role)`; `room_source.read_entity_keys(config)` is the set the model reads: per slot `specs` returns, its flag plus the surface probe (stored kind) or power probe (instant kind), the split `specs` already applies to `surface_entity`/`power_entity`.
- `topology._SLOTS` appends one row per role, place `upper_zone`, domains equal to the options picker's (`("sensor",)` with class temperature or power; `FLAG_DOMAINS` for the flag). The rows are built from `room_source.ENTITY_ROLES`, so `topology.py` reads no new `.const` name.
- `_slot_driven` (the "does this slot have a consumer" predicate) now also takes `room_keys`: a room-source role is shown only where `read_entity_keys` holds it. Without that gate, `upper_zone` (always present) would show the six rows on every install and move `setup_topology` for installs that set no room-source key (the brief's precondition).
- The six slots are drawn in the house box (`upper_zone`). A room source's zone answer (`room_source_{a,b}_zone`) does not choose the box, because `_SLOTS` places are static (`POSITION_PLACES` derives from them), and the brief fixes the place to `upper_zone`.
- Labels added in every `topology._TRANSLATIONS` language (`_SV`, `_DE`, `_FI`, `_NB`, `_DA`), each in the register of its table's "Stove or flue sensor" row. The checks are in `tests/features_surface.py`, section `R11-ROOM-SOURCE-ROLE-SLOTS`. `tests/entities.py`: the six roles leave `_UNPUBLISHED_ROLES`, and the `_ROOM_SIDE` reason, now unused, is deleted.

Alternatives considered: (1) six `CONF_ROOM_SOURCE_*` imports in `topology.py` lost: `topology.py` reads 50 distinct `.const` names, and six more put it over `const_modules_over_50` (the `_FANOUT` reason's cap). Keying the rows from `room_source`, which owns these keys, needs no cap raise. (2) Show a role whenever its slot's kind is set (the brief's test wording) lost: a surface slot on an instant heater has no reader (`specs` drops it) and its options picker is hidden (`config_flow._room_source_fields` gates), so the diagram would offer an assignment nothing reads. (3) The gate as an extra `and` in `describe_setup` lost: it took `describe_setup` past cc 15 (`functions_cc_over_15` 26 > 25); it belongs in `_slot_driven`, which already owns the consumer question.

## Head

`86d835f9e962fd0744ae68e79615a72bddc40e78` is this PR's head: the merge of origin/main `f68df35fe70128e73dc88fa28f593d08fcc17a5c` (v10.4.20, committed 2026-12-19T03:36Z; measured 2026-12-19T04:2xZ, `date -u`) into `c890799f90c0fee79f937d76570d55b64400f4b2`. It is the repair of the cloud CI result `ciproxy/4353-c890799f` (`VERDICT: FAIL`, only failure `node tests/card_drift.mjs 841de52392807b9a74aca70757083f19e16c72f6` -> `DRIFT setup_single_buffer (unclaimed)`). The merge had no conflict. It brings main's own edits into four files this PR also touches: `tests/entities.py`, `tests/config_flow_steps.py`, and `dev/audit/rounds/round4/D6/claims.{json,md}`, which the D6 ledger driver merged. The PR's own diff (`git diff --stat $(git merge-base origin/main HEAD)...HEAD`) is unchanged: 11 files, +192/−24. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, so nothing is re-recorded.

The repair changes no code and adds no claim. The drift is main's own, read against a stale base:

- Reproduced: CI's merged tree (`git merge-tree --write-tree b284abb1ea c890799f90` = `e6ed6b5be6`, the tree `RESULT.md` names) against `841de52392` prints `DRIFT setup_single_buffer (unclaimed)`, rc 1.
- Control, main alone: `b284abb1ea` (CI's main, with no line of this PR) against the same `841de52392` prints `DRIFT` on `setup_single_buffer`, `setup_two_tank`, `setup_coil`, `layout_editing_dragged`, `layout_editing_tidy` and `picker_open_filtered`, rc 1. The `setup_single_buffer` hunk is the same in both renders: the `-`/`+` lines of that state's diff, indentation stripped, give the same md5 (`b9d1b6978b2acc82644781eaebd4b8b1`) in both logs. The state moved on main between `841de52392` and `b284abb1ea`. The commits that move it are `be71a2c3d4` ("claim the six admin Setup states the assistant block moves") and the v10.4.18/v10.4.19 stamps. Main's claim for those states was written for main's own diff, so this PR's run, measured from the older base, reads them as unclaimed.
- PR head alone: `c890799f90` against `841de52392` reads `identical` in all 50 states, rc 0. This diff touches nothing under `www/`: `git diff --stat $(git merge-base origin/main HEAD)...HEAD -- www/ tests/golden/` is empty.
- At this head, three-dot (`CLAUDE.md` rule 3): `node tests/card_drift.mjs f68df35fe7` (the merge base) prints `card_drift: identical in all 50 states`, rc 0, `setup_single_buffer` included. Both claim files match origin/main byte for byte (`git diff --quiet origin/main HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt && echo CLAIM-FILES-BYTE-IDENTICAL-TO-MAIN` printed it). The PR claims nothing, by `claim-files.md`.

Re-run at this head, `PYTHONPATH=tests/hastub`: `tests/plan_view.py` exit 0; `tests/card_drift.mjs f68df35fe7` `identical in all 50 states`; `tests/config_flow_steps.py` `ALL 1039 checks PASSED`; `tests/env_drift.py --claims-only f68df35fe7` `claims hygiene: ... ok`; `GOLDEN_REF=f68df35fe7 GOLDEN_MODE=drift tests/golden.py` `NO UNCLAIMED DRIFT: 57 scenario(s) checked against f68df35fe70128e73dc88fa28f593d08fcc17a5c`, `NO STALE FIXTURE`; `tests/features_surface.py` `ALL 826 FEATURE CHECKS (surface) PASSED`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`. Scope `closure.py select --diff f68df35fe7`: `MODE: SCOPED -- 34 script(s) run, 9 scoped out`, the same set as before the merge. Everything else is left to CI, which is the authority. The code figures below were measured at `c890799f90` and earlier heads. The merge leaves the PR's own diff unchanged, so they stand as measured.

The record of earlier heads, kept as it was measured:

`c890799f90c0fee79f937d76570d55b64400f4b2` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (HEAD has 1 parent(s), not a 2-parent merge), so prepr checked this head.

`c890799f90c0fee79f937d76570d55b64400f4b2` is this PR's head: one commit on `6c3f1ec28e186b19e551eb3c016ae1654053d12f`, the repair of review block `probe/rev-4353-a654b7a1` (`class-open: axis language unenumerated`). origin/main is at `734967f4b4c46e93318711bd9c53f6f3cd439a50`, 2026-12-19T00:58Z; `git merge-tree --write-tree origin/main HEAD` exits 0 (D6 claims resolved by the ledger driver).

Repair: the six room-source slot labels gain their `_DE`, `_FI`, `_NB` and `_DA` entries in `topology.py`. The class-closing check now reaches them: `tests/features_surface.py`'s `_d12_rows` gains `room sources A stored, B instant` (masonry + air-to-air) and `room sources A instant, B stored` (electric-panel + stove), so the check "every D12 setup row reads the same plant in every language, with every slot label and summary heading translated" iterates all six role labels over every `_TRANSLATIONS` language. The two rows also join the perturbation check (each moves the English text away from `full`), which passes.

- Failing test first, at `6c3f1ec28e` with the new rows only: `FAIL every D12 setup row reads the same plant in every language, ... [room sources A stored, B instant/de: English labels ['room_source_a_surface_entity', 'room_source_a_flag_entity', 'room_source_b_power_entity', 'room_source_b_flag_entity']; ...` for de, fi, nb and da, `1 of 826 FEATURE CHECKS (surface) FAILED`. With the translations: `ALL 826 FEATURE CHECKS (surface) PASSED`.
- Mutation proof of the entries, by hand (the added lines are dict entries `mutant_run.py --list` does not draw; it draws only `STMT_DEL` of each whole table at `topology.py:364`, `:513`, `:607`, `:702`, a load-time NameError not counted as proof). One entry deleted per language, driver `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, each `1 of 826 FEATURE CHECKS (surface) FAILED` on the D12 check:
  - de `Room heat source A power`: `room sources A instant, B stored/de: English labels ['room_source_a_power_entity']`
  - fi `Room heat source A power`: `room sources A instant, B stored/fi: English labels ['room_source_a_power_entity']`
  - nb `Room heat source B firing or on/off`: `room sources A stored, B .../nb` red
  - da `Room heat source B surface temperature`: `room sources A instant, B stored/da` red
  The A-power and B-surface kills come from the second row alone, so neither row is redundant.
- Reviewer's harness `ev/lang_probe.py` (A masonry + B air-to-air), `PYTHONPATH=tests/hastub:custom_components python3 lang_probe.py`. At `6c3f1ec28e`: `LANG sv: 4 room-source slots, 0 untranslated`; `LANG de|fi|nb|da: 4 room-source slots, 4 untranslated` each. At the head: `LANG sv: 4 room-source slots, 0 untranslated`, `LANG de: 4 room-source slots, 0 untranslated`, `LANG fi: 4 room-source slots, 0 untranslated`, `LANG nb: 4 room-source slots, 0 untranslated`, `LANG da: 4 room-source slots, 0 untranslated`. Companion with the kinds swapped (A electric-panel, B stove; the probe's text with that one line changed), reaching the other two labels: `4 untranslated` in de, fi, nb, da at `6c3f1ec28e`, `0 untranslated` in all five at the head.
- Null control: for each of the 13 pre-existing `_d12_rows` (no room source), one sha1 of every slot `(key, label)` and the rendered summary in en plus all five `_TRANSLATIONS` languages, computed with `topology.py` from the merge base `841de52392`, from `6c3f1ec28e` and from the head: the three 13-line outputs are byte-identical (`diff base fix && echo NULL IDENTICAL` printed `NULL IDENTICAL`, likewise PR head vs fix). A dropped translation table entry would leave them identical too, so the control is the 4 mutants above, which the same rows do not see and the two room-source rows do.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED -- 0 new unpinned site(s) against 841de52392807b9a74aca70757083f19e16c72f6 to drive`, `PIN KILLED: nothing to pin`.
- Scoped gate `closure.py select`: `MODE: SCOPED -- 34 script(s) run, 9 scoped out`, unchanged by this commit (it touches two files already in the diff). Re-run at the head: the scripts the repair reaches, `PYTHONPATH=tests/hastub`: `tests/features_surface.py` `ALL 826 FEATURE CHECKS (surface) PASSED`; `tests/entities.py` `ALL 3227 ENTITY CHECKS PASSED`; `tests/config_flow_steps.py` `ALL 1038 checks PASSED`; `tests/doc_claims.py` `ALL 475 checks PASSED`; `tests/guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED`; `tests/assistant.py` `ALL 164 assistant checks PASSED`; `tests/typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`; `tests/plan_view.py` exit 0; `tests/card.mjs` `ALL CARD CHECKS PASSED`; `GOLDEN_MODE=drift tests/golden.py`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE`. `tests/card_drift.mjs` exits 1 with `6 problem(s)` (`setup_single_buffer`, `setup_two_tank`, `setup_coil`, `layout_editing_dragged`, `layout_editing_tidy`, `picker_open_filtered`, unclaimed) against origin/main `734967f4b4`; run at `6c3f1ec28e` it prints the same six, and the two logs, with temp paths and timestamps stripped, compare equal (`cmp a2 b2 && echo IDENTICAL` printed it). The repair moves no card state; the six are inherited from the head it repairs and left to the orchestrator and CI, which this repair was told to keep out of its diff (`card_drift.mjs` reads `origin/main`'s tip, not the merge base). Not run locally: `tests/stress.py` (CI's mutation check), `tests/features.py` and the other `features_*` scripts, `tests/golden`-adjacent `solar_alignment`/`wood_advisor`/`boost_*`/`cycle_lane`/`block_duty`, `harness_headers`, `md_tables`, `arch_score_head`, `deployment_shape`, `debug_collect`, `finite_boundary`, `manual_plan`, `env_drift`; CI runs them.

The record of earlier heads, kept as it was measured:

`6c3f1ec28e186b19e551eb3c016ae1654053d12f` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

The head is `cd16c49a8d6d1828d9e5988a482d75bd89553678`, with origin/main at `841de52392807b9a74aca70757083f19e16c72f6`, 2026-12-18T22:17Z. The full scoped run was measured at `0383951ee1348d8021889da4bbc2289e4807d0a7`. The branch was cut from `e45f735d36fc095ebfae5601c12d128e686007ac`, #4347's head at dispatch. #4347's head then moved twice, to `10f49e533e0946ab6fce69d53cbc8d13343bb45e` and then `269295ca8b31791102495b1e61062c5a9248f14b`, both merges of main, and both are merged in here. After the second merge, the scripts its delta reaches were re-run at this head:

- `tests/config_flow_steps.py`: `ALL 1038 checks PASSED`.
- `tests/entities.py`: `ALL 3227 ENTITY CHECKS PASSED`.
- `tests/features_surface.py`: `ALL 826 FEATURE CHECKS (surface) PASSED`.
- `python3 tests/structure.py`: no `FAIL` line.
- `tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted`, plus the one unpinned site below.

The other figures are from `0383951ee1`; `tests/features.py` and the D6 harness are unaffected by the merged delta. `git merge-tree --write-tree origin/main HEAD` is clean.

Repairs on this head:

- The checks moved from `tests/features.py`, which is frozen (`features_frozen_budgets.json` `lines`, refused by `tests/entities.py`), to `tests/features_surface.py`.
- `tests/closures.json`: `tests/stress.py` was re-recorded with `tests/derive_closures.sh --single tests/stress.py`. Its closure gains `room_source.py` and `learning_freeze.py`, which `topology.py` now imports. `ci_predict.py` had predicted `UNDER-SCOPED` on both, and it now prints `no closures, fast, governance or instrument red predicted`.
- `tests/config_flow_steps.py`'s slot-picker census gained two room-source installs.
- `docs/configuration.md`'s `assign_entity` key list and count went from 32 to 38, with `dev/audit/rounds/round4/D6/claims.{json,md}` regenerated. C25 read `documented=32 measured=38 **false**` before this change and `documented=38 measured=38 **true**` after it.

## Mutation proof

Re-run at the repair head `c890799f90`, where the 30 added translation lines shift every `topology.py` line past `_DE` (line 364) by +30 (`1195` reads `1225`, `1113`/`1114` read `1143`/`1144`; `228` is unmoved):

- `PROOF custom_components/heatpump_optimizer/topology.py:1225 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

The lines below were measured at the earlier head, at its line numbers. `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"`, re-run at the head after the merge:

- `PROOF custom_components/heatpump_optimizer/topology.py:1195 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/topology.py:1113 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. With the gate off, every room role shows on every install.
- `PROOF custom_components/heatpump_optimizer/topology.py:1114 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/topology.py:228 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. This mutant changes the device class.
- `PROOF custom_components/heatpump_optimizer/room_source.py:272 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. This mutant deletes `read_entity_keys`' return.

The other mutants `--list` draws are `STMT_DEL`/`LINE_REVERT` of a name binding or an import: `topology.py:30`, `topology.py:1104`, `topology.py:140`, `topology.py:145`, `topology.py:238`, `topology.py:246`, `topology.py:1166`, `topology.py:1178` and `room_source.py:263`. Each was killed, but by a load-time or NameError failure, when the block lived in `tests/features.py`, before the move to the seam script. None of the nine is counted as proof of the behaviour. The `_SV` rows are pinned by the Swedish-label check, and a deleted row reads `en == sv`.

Failing test first. The test was run before the first commit, against the base's `topology.py`, and printed `FAIL room-source roles are setup slots exactly when the model reads them [rows=18 two_tank=[False, True] bad=[('none', 'A stored', [], ['room_source_a_flag_entity', 'room_source_a_surface_entity']), ...` and `FAIL a published room-source slot carries its entity, place, domains and class [{}]`. It was later moved verbatim from `tests/features.py` into `tests/features_surface.py`, because `features.py` is frozen.

Vacuous probe (round note), `python3 vacuous_probe.py --repo . --head HEAD --base <base> --body BODY.md`, run against #4347's head as the base (`10f49e533e0946ab6fce69d53cbc8d13343bb45e`): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`. Against main's merge base it reads `C 17`, and all 17 lines are in `custom_components/heatpump_optimizer/config_flow.py`. Those lines belong to #4347's diff and are proved in that pull request; none of them is this group's.

## Null control

Probe `rs_probe.py` (below, in `## Figures`), `describe_setup` over 3 wood layouts (none, wood one tank, wood two tanks `two_tank_4way`) × 5 source cells (no source; kind `none` with surface and flag probes stored; A stored; A instant; A stored + B instant) × 2 languages = 30 rows, run at `e45f735d36` and at the head, JSON compared row by row: `rows 30 identical 12 differ 18`. The 12 identical rows are exactly the 6 no-source and the 6 kind-`none` rows. Each of the 18 differing rows has `rest_identical True` (every other field and every pre-existing slot equal) and adds only the roles the model reads, e.g. `none|A_stored|en added [('room_source_a_flag_entity', ...), ('room_source_a_surface_entity', 'Room heat source A surface temperature', 'sensor.s')]`. If the gate were missing, the 12 rows would differ too.

Goldens: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` exits 0 at the head, so no fixture drifts. A configured room source changes no golden install, which is the null control for this axis. `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are untouched by this diff.

## Figures

- D12 matrix (the brief's axes: no source / A only / A and B, with and without a wood tank, single and two-tank layouts, plus stored vs instant kinds and kind `none` with probes stored): `tests/features_surface.py` check "room-source roles are setup slots exactly when the model reads them", 3 wood cells × 6 source cells = 18 rows. The check asserts its own preconditions: `_rss_n == 18`, `two_tank_modelled` reached both `False` and `True`, and `len(ENTITY_ROLES) == 6`. Expected set per row: `slot_active` and the kind's role, computed from `room_source.kind_is_stored`, not from `read_entity_keys`.
- Picker census: `tests/config_flow_steps.py` `options_slot_pickers_offer_slot_domains` adds two installs (A stored + B instant, A instant + B stored), so each of the six pickers renders, and it compares each offered domain set to `ASSIGNABLE_KEYS` exactly: `ALL 1027 checks PASSED`. Before those installs it printed `FAIL every role slot is rendered on some options page of some install [unrendered=['room_source_a_flag_entity', ... 'room_source_b_surface_entity'] []]`. That failure is the census refusing a slot it cannot drive.
- `python3 tests/structure.py`: `const_modules_over_50=4` (`ok 4 <= 4`) and `functions_cc_over_15=25`, both flat against the base. With the gate inline in `describe_setup` it read `FAIL functions_cc_over_15 26 > 25 (+1)`.
- `python3 tools/audit/archscore/score.py --diff e45f735d36fc095ebfae5601c12d128e686007ac` (the production delta over #4347, measured before the merge): `Architecture score: dS +0.0000 NULL`.
- Scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 34 script(s) run, 9 scoped out`. Every `scope.run` script except `tests/stress.py` (CI's mutation check) was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` at the merged head. Every script exits 0 except `tests/harness_headers.py`, which read `3 of 112 HARNESS HEADER CHECKS FAILED` (the D6 C24/C25 claims above). After the doc repair, `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py` reads `ALL 112 HARNESS HEADER CHECKS PASSED`. `tests/doc_claims.py` and `tests/md_tables.mjs` were re-run after the doc edit: `ALL 475 checks PASSED` and exit 0.
- Null-control probe `rs_probe.py`, run as `PYTHONPATH=<tree>/tests/hastub:<tree>/custom_components python3 rs_probe.py` at each tree. It is a one-off and is not committed. Its full text:

```python
import json
from heatpump_optimizer import topology as t
base = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "dhw_tank_volume": 200.0,
        "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}
wood = {"none": {}, "wood1": {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"},
        "wood2": {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt", "topology_layout": "two_tank_4way"}}
src = {"none": {}, "kindnone_probes": {"room_source_a_kind": "none", "room_source_a_surface_entity": "sensor.s",
                                       "room_source_b_flag_entity": "binary_sensor.f"},
       "A_stored": {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"},
       "A_instant": {"room_source_a_kind": "air-to-air"},
       "AB": {"room_source_a_kind": "stove", "room_source_b_kind": "electric-panel", "room_source_b_power_entity": "sensor.p"}}
out = {f"{w}|{s}|{lang}": t.describe_setup({**base, **wc, **sc}, lang)
       for w, wc in wood.items() for s, sc in src.items() for lang in ("en", "sv")}
print(json.dumps(out, sort_keys=True, default=str))
```

## Red checks

- `tests / fast (3.14)`: red at `c890799f90` on `node tests/card_drift.mjs 841de52392...` -> `DRIFT setup_single_buffer (unclaimed)` (`ciproxy/4353-c890799f`). Not this diff's: main alone (`b284abb1ea`) shows the same hunk against the same base. At this head, measured from the merge base `f68df35fe7`, it reads `identical in all 50 states` (`## Head`). Cause: a pull request's `card_drift` run measures against a base older than main's tip, so it counts main's own already-claimed card moves as the PR's. Process state: CI measured main's merged tree against the PR's pre-merge base, and merging main fixes it. The cheaper detector is `card_drift.mjs <merge-base>` at the merged head, run here in seconds. It exists, so no new detector is owed.
- `tests / coverage-ratchet`: `policy_lint.mjs --pr-body` reports this red from the history of the 29 commits since main. Those commits are #4347's (R11-OWNER-ROLE-SLOT-PICKERS), and no commit of this group has run CI. Its run is `success` at #4347's heads `e45f735d36` (actions run 50341957970) and `10f49e533e` (actions run 50366818537), and this branch merges `10f49e533e`. The red was on an earlier #4347 commit, superseded there, and this diff neither causes nor carries it. #4347's own body answers it. No detector is owed here.
- `tests / mutation`: predicted red by `tools/pr/ci_predict.py` (`ADDED UNPINNED custom_components/heatpump_optimizer/topology.py:1113 GUARD_OFF`), on the ledger pin alone. The site is killed (`## Mutation proof`), and `mutation-autofix` writes the pin. The cheaper detector already exists and was run here: `ci_predict.py` locally, a few seconds per run. No new detector is owed.

## Unpinned sites

- `custom_components/heatpump_optimizer/topology.py` `_slot_driven` `GUARD_OFF` is pinned on this head by the bot's `ci: pin killed mutants` commit (`tests/mutation_ledger/.../_slot_driven.GUARD_OFF.b346d119.json`, killed_by `tests/features_surface.py`). The repair adds no site: `mutation_table.py --pin-killed` prints `nothing to pin` (`## Head`).

## Forward-carry

none

## Friction

- `dev/governance/roles/fixer.md`: cost: `mutation_table.py --pin-killed` took about 56 min for one mutant, because its drivers include `tests/features.py` (1276 s baseline) and `tests/entities.py` (1225 s). Its result is refused when the head moves during the run, and the closures re-record, which also ran about 17 min, moved it. Carry: dismissed: sequencing, not a defect; the pin falls to `mutation-autofix`.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


