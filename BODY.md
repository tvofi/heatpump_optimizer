R11-DOCS-SUPPORTED-INSTALLS, stage (b): the supported-installs table the owner asked for (tvofi 2026-12-05), built to the approved design `design.md` at 4ffc77fa507a809f72530babb106591255ceb5b1 (design/r11-docs-supported-installs, revision 3), approved by `Design review: approve 4ffc77fa...` at 803dcaab8886a2bb4bda2252cae69f7c252eb2c5. No production file changes.

`docs/setup.md` gains "Before you start: what works on your install": one static markdown table between the comment markers `begin supported-installs` / `end supported-installs`, a row per user-facing feature, a column per install axis that gates one (hot-water tank, throttling mixing valve, buffer tank of 100 L or more, wood or secondary heat, cooling circuit, indoor sensor, room list, two zones), the control path, and "Also needs". README links it from "Supported heat pumps and controls" and from the head of "Known limitations".

No cell is written by hand. The registry `dev/audit/config/supported_installs.json` names per row a gate of one declared kind (k1 a production config predicate, k2 a const key's non-None presence, k3 a `ThermalParameters` property or a coordinator predicate on a stub carrying only `thermal_params`, k4 the observed null control, k5 a payload projection over its producer's view), its owning module, and `planned: <GROUP>` (registry only) while an open group changes it. `python3 tools/audit/enumerate.py d12-installs` evaluates each gate on every subset of the eight axes at each of the five control levels (none, on/off switch, set-point, heat-curve entity, frequency entity), under both absent forms of the cooling axis, and renders per design.md §2 "Cell rule": `yes`, `needs X`, `needs X or Y`, `not with X`, `not supported`, with the empty-M branch (`also_needs`, `unsupported`, else refused) and the two-sided `yes` witness. `--markdown` prints the docs block, `--installs` the 22 installs of the null control. `tests/doc_claims.py`'s new arm `check_supported_installs` compares the page's block with the generator line by line, observes the null-control row on all 22 installs, and refuses an `_OPTION_FIELDS` gate no row or `not_user_facing` entry names (check (i)) and a row gate its owning module no longer references (check (ii)).

Departures from the design, each forced by the tree at this head:

- Rows whose predicate has not merged leave the table, as §3 says ("each row names its production symbol at stage (b) or leaves the table"): "Tank standing loss by surroundings" (R11-D12-tank-ambient, handed off, unmerged), "Tank surroundings read per step" (R11-D12-tank-ambient-entity, not started), and "Cooling planned": R11-D12-cooling-writers merged in #4114 (this base) and added no config predicate, only a run-time hold on the pump's mode reading cooling (`supply_hold`, `_space_let_go`), so the cooling-circuit field's lambda is a `not_user_facing` entry with that reason (design Carry 2's else branch). The Cooling column stays and reads `yes` on every row: no feature row is gated by it. "Also needs" stays and reads `—` on every row until a row declares `also_needs`.
- The README links the section anchor, not a per-row anchor: a row anchor needs inline HTML in a table cell, and the block is kept plain markdown. Known limitations keeps its prose; its head now says the table holds which feature needs which part of an install.
- The control-surface levels include `none` (the install E): a gate true with no actuator is `yes`, one true only on some levels is `needs <levels>`, one false only on some is `not with <levels>`.
- k5 additionally declares the view fields its projection reads (`reads: ["show_whatif"]`), recorded on a read-only mapping (`SiReads`), so verdict note 1's "pin that the projection reads `show_whatif` and nothing that the empty horizon zeroes" is a refusal in the adaptor rather than prose.
- The axes are one per optional sensor or install choice, and `si_check_bundles` refuses an axis two of whose keys, each removed alone from the full install or from E plus the axis, move different rows. The design's indoor rows (design.md lines 46-48: `needs indoor sensor`, `needs indoor sensor`, `needs room list`) render from the code with the indoor sensor and the room list as two axes. The design's single buffer column is two, `Throttling mixing valve` (`CONF_MIXING_VALVE_MODE`, defined by `sensor.valve_throttling`) and `Buffer tank of 100 L or more` (volume and probe, defined by `buffer_is_store`): the check refused the bundle, because the valve mode alone gates the mixing-valve recommendation (`valve_throttling` reads the mode only, sensor.py:2334) while the buffer row needs the valve and the volume. The valve row now reads `needs mixing valve`, where the bundle printed `needs buffer tank`.
- A k1 axis-defining predicate is also run on a recording mapping with the axis absent, and any key it reads outside the axis's key set is refused. Without it, design §6's p3 (drop `CONF_EXTERNAL_HEAT_ENTITY` from the wood key set) could not redden: an absent axis sets none of its keys, so the true-present/false-absent check alone never sees a key missing from the set.

## Setup matrix

The D12 axes the table reaches, every combination evaluated by the universe (256 axis subsets x 5 control levels = 1280 installs per row and absent form), plus the invariance probes (`CONF_PRICE_SOURCE: tibber`; emitters radiators/radiators and floor/floor) that every row gate must not move with on E and on F:

| axis / level | rows that need it (computed) | check |
|---|---|---|
| hot-water tank | hot-water planning, legionella | universe cells; `check_supported_installs` block comparison |
| throttling mixing valve | buffer as a store, mixing-valve recommendation | same; bundle refusal arm (valve folded into buffer) |
| buffer tank of 100 L or more | buffer as a store | same |
| wood or secondary heat | wood planning, savings counts wood's heat | same; p1, p1b below |
| cooling circuit (two absent forms) | none; the agreement check runs on every row | universe refusal arm "cells differ across an axis's two absent forms" |
| indoor sensor | measured room, house learner | same; bundle refusal arm (room list folded into indoor) |
| room list | room thermometers | same |
| two zones | two-zone model | same |
| control: on/off switch | switched off in expensive hours, frost hold | same |
| control: set-point (water unit) | flow lift and heating ceiling | same |
| control: heat-curve entity | heat-curve shift | same |
| control: frequency entity | compressor frequency control | same |
| control: none, every axis absent (E) | plan published | null control below |
| emitters, price source | none: a gate moving with them is refused | `si_check_spec` invariance arm |

Null control (D12): no production file changes, so every golden is byte-identical; the null-control row ("Price-optimised 24-hour plan, published on sensors") is observed on E, F, each F minus one axis, each E plus one axis and each E plus one control level (22 installs).

## Head

`cfe37a3047698d84fe2b4729a6e4c3f86751f902` is this PR's head: one repair commit on `d27328c67fca4abfaa8ea22b83bc43fe70e05be7`, answering verdict/4132 9a5237b8 (`Fix review: blocked d27328c6... class-open: axis d12 unenumerated (e.g. room list present, indoor sensor absent)`). `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main was not merged.

Head delta for re-review from `d27328c67fca4abfaa8ea22b83bc43fe70e05be7`: `git diff d27328c67fca4abfaa8ea22b83bc43fe70e05be7..HEAD`, in dev/audit/config/supported_installs.json, tools/audit/enumerate.py, docs/setup.md and README.md. No production file moves.

- `supported_installs.json`: the `indoor` axis is two, `indoor` (`CONF_INDOOR_TEMP_ENTITY`, "Indoor sensor") and `rooms` (`CONF_ROOM_TEMPERATURE_ENTITIES`, "Room list"); the `buffer` axis is two, `valve` (`CONF_MIXING_VALVE_MODE`, defined by k3 `sensor.valve_throttling`) and `buffer` (`CONF_BUFFER_TANK_VOLUME`, `CONF_BUFFER_TANK_TEMP_ENTITY`, defined by k3 `buffer_is_store`). The rooms row's hand note ("an indoor sensor alone does not give it", footnote [7]) is dropped: the cell says it.
- `enumerate.py` `si_check_bundles`, called from `si_check_spec`: per axis, on the full install and on E plus the axis alone at the full level, the set of the axis's keys whose own removal moves each row; more than one distinct non-empty set is refused, naming each row and its keys.
- `enumerate.py` `si_self_test`: four planted arms on axis `w` with keys `w`, `w2` (rows gated on `w` and on `w2`: refused; the same rows with `w` and `w2` split: accepted; one row on `w`, one on `w and w2`: refused; both rows on `w and w2`: accepted), two live-registry arms (`_si_bundle` folds `rooms` into `indoor`, and `valve` into `buffer`: each refused), the installs count 18 -> 22, and the wood-axis arm finds its axis by id (`_si_axis`), no longer by index.
- docs/setup.md's block regenerated (`python3 -I tools/audit/enumerate.py d12-installs --markdown`); README's link sentence names the new columns.

The planted arm, bundled against split, on the live registry (`run("d12-installs", <copy>)` with `_si_bundle` applied):
- `indoor+rooms: REFUSE axis indoor: its keys gate different rows, so it bundles independent choices; split it: house-learner by ['indoor_temp_entity']; measured-room by ['indoor_temp_entity']; rooms by ['room_temperature_entities']`
- `buffer+valve: REFUSE axis buffer: its keys gate different rows, so it bundles independent choices; split it: buffer by ['buffer_tank_volume', 'mixing_valve_mode']; valve by ['mixing_valve_mode']`
- the split registry at this head: passes, 160 lines.
- The registry at d27328c6 (`git show d27328c6:dev/audit/config/supported_installs.json` into a copy) under this head's enumerate.py: `REFUSE: axis buffer: ...` as above, rc 2.

The three indoor rows at this head against the reviewer's split (evidence/split_markdown.txt): the same cells, one column further right for the valve column, and the rooms row without `[7]`.

Earlier heads:

`d27328c67fca4abfaa8ea22b83bc43fe70e05be7` merges the authored code head `7d28869eee7ed12135710f0239635dc2a1017d38`.

`7d28869eee7ed12135710f0239635dc2a1017d38` is this PR's head, measured 2026-12-06T15:32Z against origin/main `0718b3c629` (Merge #4099): `f30b8b11` merges origin/main `0718b3c629` into `27539adf9f06fb031b5e7d1532130e6520c2a786` with the claim-file and ledger drivers (`merge_main_with_drivers`, no conflict; `tests/closures.json` resolved by LEDGER-MERGE; `env_drift.py --drop-inherited` moved nothing). The merge tree is byte-identical to CI's merge ref `98a82271` (`git diff --quiet 98a82271 f30b8b11`). Then one commit, `7d28869e`, re-cuts D5 in `dev/audit/config/scopes.json`.

Head delta for re-review from `27539adf9f06fb031b5e7d1532130e6520c2a786`: the main merge plus `git diff f30b8b11..7d28869e`, two lines in `dev/audit/config/scopes.json`. `tools/plan/**` leaves D5 seat s6's glob `tools/{ci,coverage,devices,merge,plan,release,replay,site}/**` and joins s10 beside `tools/policy/**`. No other file moves, and no production file.

Why a re-cut rather than a cap raise or a trim: the cap's own `_rule` says "a seat that grows past it is re-cut here, never sampled", and `bugclasses.json` records a raise of this cap (#3872, 4500 -> 4513) as a metric-gamed block. Trimming this diff's enumerate.py docstrings by 7 units would cut text the design's arms describe, and the next main commit adding a unit to s6 would turn the red back on. s10 (`tools/policy/**`, `.claude/`, harnesses, `tests/g*`) is the governance-tools seat with headroom; `tools/plan/` (replan, size_durations) is programme tooling beside it.

`27539adf9f06fb031b5e7d1532130e6520c2a786` was this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`d98ffe07a70093ef054c7017413d983128ea474e` was this PR's head: one repair commit on `310e21a85e11002c9c38f059072a2f5287d7ba8d`. Scoped prepr was clean there (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`). `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main was not merged.

Head delta for re-review from `310e21a85e11002c9c38f059072a2f5287d7ba8d`: one commit, `git diff 310e21a85e11002c9c38f059072a2f5287d7ba8d..HEAD`, in tests/closures.json only, one added line.

- d98ffe07 `tests/closures.json`: `./tests/derive_closures.sh --single tests/entities.py` (Linux) adds exactly `tools/audit/enumerate.py` to tests/entities.py's closure (631 files). The recording would also drop three listed files (`dev/audit/rounds/round5/D11/seat-b/corpus_churn.py`, `tests/golden/card_claimed_drift.txt`, `tools/pr/figure_registry.json`); the derive keeps them, so they do not move.

`310e21a85e11002c9c38f059072a2f5287d7ba8d`, the previous head: four commits on `9ce0619f9e7e13c439eec018dfe37e37c2618e32`, described next.

Head delta for re-review from `9ce0619f9e7e13c439eec018dfe37e37c2618e32`: four commits, `git diff 9ce0619f9e7e13c439eec018dfe37e37c2618e32..HEAD`, in tools/audit/enumerate.py, tests/doc_claims.py, tests/closure.py and tests/closures.json. No other file moves, and no production file.

- a7bd0724 `enumerate.py`: `PRODUCTION = ("d12-installs",)`. `self_test(production=False)`, the bare `--self-test` the governance job runs, runs every universe but that one, and says so on stderr (`leaving out d12-installs: tests/doc_claims.py runs its arms`). `self_test(production=True)` runs that universe's live arm, its planted arms and `si_self_test` alone. The live loop, the `PLANTED` loop (now `planted_arms(us)`) and the closing report (now `finish()`) are shared, not duplicated.
- cdeb2e82 `enumerate.py`: `--self-test --production` runs `self_test(production=True)` from the command line.
- 310e21a8 (with a7bd0724) `tests/doc_claims.py` `check_supported_installs`: one more check runs `sys.executable -I tools/audit/enumerate.py --self-test --production` and requires rc 0, `SELF-TEST passed`, and no bare-mode `leaving out` line. It runs in the tests job, whose interpreter imports the integration.
- 1ec0da15 `tests/closure.py`: `tools/audit/enumerate.py` and `dev/audit/config/supported_installs.json` join `INERT_EXCEPT`, the route `text_ledger.py` took. `tests/closures.json`: `./tests/derive_closures.sh --single tests/doc_claims.py` (Linux) adds both to doc_claims.py's closure (2 lines; 323 files). A re-derive after 310e21a8 moved nothing.

This settles the question the previous repair seat left in BLOCKED.md on handoff-wip/r11-docs-supported-installs, with its option (b): the d12-installs arms leave the bare self-test for doc_claims.py. Option (a) adds a requirement to the job and option (c) redesigns R1, and the brief forbids both. Options (b) and (c) both conflict with the brief's "every other part of this PR stays as it is"; (b) is the one that keeps every arm. A reviewer who wants a different design blocks on it.

`9ce0619f9e7e13c439eec018dfe37e37c2618e32` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4132.md`. The authored code head is `41b76d6de445b16306dcba7a98a8436aae692fe2`.

`17e87a84ffdbcfc9dee8068fc549a99c84a94476` merges origin/main `f6ac703681` into the authored code head `41b76d6de445b16306dcba7a98a8436aae692fe2` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`41b76d6de445b16306dcba7a98a8436aae692fe2`, merge base 3f27f27d600a4427b574d282377658979ecb700f (origin/main, Merge #4114), measured 2026-12-05T23:00Z to 2026-12-06T01:00Z.

## Mutation proof

At this head, `python3 tools/audit/seat/mutant_run.py --probe --diff 0718b3c629e8df7da8167fb20d604ccd7ca593e5...HEAD --cmd 'python3 -I tools/audit/enumerate.py --self-test --production' --mutant 'tools/audit/enumerate.py:<line> GUARD_OFF'` (lines 706, 720, 754 unmoved by the repair):

- `PROOF tools/audit/enumerate.py:706 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (monotonicity refusal)
- `PROOF tools/audit/enumerate.py:720 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `yes` branch)
- `PROOF tools/audit/enumerate.py:754 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the two-absent-form agreement)
- `PROOF tools/audit/enumerate.py:815 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the new bundle refusal, `if len(sets) > 1:`)

`tools/audit/enumerate.py:793 STMT_DEL` (the `si_check_bundles` call) is not a mutant this diff draws (`mutant_run: refusing: ... is not a mutant this diff draws`); :815 GUARD_OFF disables the same refusal.

Earlier, at 310e21a8:

The fix adds lines and reverts none, so there is no LINE_REVERT. The cell rule's and the adaptors' predicates, re-probed at 310e21a8 (merge base f6ac7036) with the command that now runs their arms, `python3 tools/audit/seat/mutant_run.py --probe --diff f6ac7036...HEAD --cmd 'python3 -I tools/audit/enumerate.py --self-test --production' --mutant 'tools/audit/enumerate.py:<line> <OP>'`. All 16 print PROOF. Their lines moved +3, above the head commit's three docstring lines and one added `--production` line (at 41b76d6d they were 612, 660, 703, 707, 710, 711, 715, 717, 719, 725, 740, 744, 751, 768, 786 and 788):

- `PROOF tools/audit/enumerate.py:615 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (`si_mapping`: the adaptor's refusal of a non-mapping (None))
- `PROOF tools/audit/enumerate.py:663 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (k5: an empty/one-step disagreement or an undeclared read refused)
- `PROOF tools/audit/enumerate.py:706 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (monotonicity refusal)
- `PROOF tools/audit/enumerate.py:710 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (separability refusal)
- `PROOF tools/audit/enumerate.py:713 CMP_BOUND: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the minimal-set computation)
- `PROOF tools/audit/enumerate.py:714 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the unreadable-requirement refusal (|M| > 2, or a disjunction of non-singletons))
- `PROOF tools/audit/enumerate.py:718 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `not with` branch)
- `PROOF tools/audit/enumerate.py:720 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `yes` branch)
- `PROOF tools/audit/enumerate.py:722 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `needs X` branch)
- `PROOF tools/audit/enumerate.py:728 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the two-sided `yes` witness)
- `PROOF tools/audit/enumerate.py:743 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the non-empty-M branch (also_needs or unsupported on a gate true somewhere refused))
- `PROOF tools/audit/enumerate.py:747 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the e1 `also_needs` branch)
- `PROOF tools/audit/enumerate.py:754 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the two-absent-form agreement)
- `PROOF tools/audit/enumerate.py:771 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the one-observed-row refusal)
- `PROOF tools/audit/enumerate.py:789 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (an axis's defining predicate true present, false absent)
- `PROOF tools/audit/enumerate.py:791 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (an axis predicate reading outside its key set)

The doc_claims arm, mutated by hand in a `git archive HEAD` copy, each run of `check_supported_installs` alone (`tests/doc_claims.py` is outside prepr's draw):

- `si_block_drift` returning `[]`: KILLED by "one flipped cell is red (null control)" and "a production gate flipped moves the generated block (null control)"
- `si_plan_published` returning `True`: KILLED by "the observable reads false when the solve raises (its null control)"
- `si_unnamed_gates` dropping the unnamed set: KILLED by "a new gated field no row names is red (null control)"
- `si_unreferenced` guard to `False`: KILLED by "a gate its module no longer references is red (null control)"

Red first: `check_supported_installs` alone, the arm and the generator in the worktree, docs/setup.md as at the merge base (no block): `FAIL docs/setup.md's block is the generator's output, line by line [the page carries no supported-installs block with a feature row]`, 1 of 10 checks failed; with the generated block, 10 of 10 pass.

The repair (a7bd0724..310e21a8), at 310e21a8:

- The bare check, `python3 tools/audit/seat/mutant_run.py --probe --diff f6ac7036...HEAD --cmd "<bare>/python3 -I tools/audit/enumerate.py --self-test"`. `<bare>` is a `python3.12 -m venv --without-pip` interpreter with no packages, like the governance runner's:
  - `PROOF tools/audit/enumerate.py:1204 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the planted arms keep to the mode's universes)
  - `PROOF tools/audit/enumerate.py:1216 STMT_DEL: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the mode's universe set)
- By hand, because the probe's git-archive copy fails `tests/doc_claims.py` on the unedited tree (rc 1, rule B UNMEASURED): `python3 tests/doc_claims.py` in a checkout at 310e21a8.
  - `enumerate.py:1470 LINE_REVERT` (`return self_test()`, the `--production` flag dropped): `FAIL enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration  [leaving out d12-installs: tests/doc_claims.py runs its arms`, 1 of 460 checks failed.
  - `enumerate.py:1227 GUARD_OFF` (`if False:`, so production mode falls through to the bare body): the same FAIL line, 1 of 460. This mutant passed the first version of the check (rc and `SELF-TEST passed` only), so the check now also requires no `leaving out` line.
  - Unmutated: `ok   enumerate.py --self-test --production: ...`, `ALL 460 checks PASSED`.

## Unpinned sites

`python3 tools/audit/seat/mutant_run.py --diff 3f27f27d60...HEAD --path tools/audit/enumerate.py --cmd 'python3 -I <scratch>/si_only.py' --report-only` (every diff mutant of enumerate.py, the killing command running `si_self_test`, the planted d12-installs universe arm and the docs-block comparison), at 7fbf6b2a, before the last guard removal: 50 SURVIVED. Each, by site:

- `SI_STEP` CONST_SWAP (a one-step price 2.0 for 1.0), `sys.path.insert(1, p)` for 0, `range(len(ids) + 2)` for `+ 1` (a combination longer than the set is empty), `return got[1]` and `return out[1]` past the guard that the two are equal: equivalent mutants, no killing check exists.
- `SiReads.__iter__` RETURN_DEL: no gate iterates an install (each reads keys by `get`, `in` or `[]`); `__iter__` is the Mapping ABC's required method. Equivalent for every gate in the registry.
- The `if not reg.get("axes")` guard (GUARD_OFF, STMT_DEL): deleted in the next commit, a row false on every install already refusing a registry with no axis; its arm stays.
- The repair's driver lines, not probed: `planted_arms`'s loop body (1206-1214, moved unchanged from `self_test`), `finish()` (1196-1200, moved unchanged), the production branch's calls (1228 `planted_arms(us)`, 1229 `si_self_test(arm)`, 1230 `return finish()`) and 1217 `live`'s root. Deleting one removes arms rather than reddening one, the same class as the next bullet.
- 37 sites inside `si_self_test` and `_si_refused` (CONST_SWAP of planted values 1 to 2, CALL_DEL / STMT_DEL of an `arm(...)` call or a planted edit) and `self_test`'s call of `si_self_test`: the self-test's own arms and their driver; deleting one removes an arm rather than reddening one.

## Null control

At the merge base the universe does not exist (`python3 -I tools/audit/enumerate.py d12-installs`: `invalid choice: 'd12-installs'`, rc 2) and docs/setup.md carries no block. Perturbations at the head, each in a `git archive HEAD` copy:

- p1 (design §6): `wood_furnace_on` returning True: `FAIL the registry renders (enumerate.py d12-installs --markdown) [axis wood: its defining predicate is not true with it present and false with it absent]`.
- p1b: `saving_includes_wood` returning True: `FAIL docs/setup.md's block is the generator's output, line by line [line 15: page "| Savings figure counts wood's heat [6] | yes | yes | needs wood or secondary heat | ...", code "| Savings figure counts wood's heat [6] | yes | yes | yes | ..."]`.
- p2: the arm's own "the observable reads false when the solve raises (its null control)" makes `coord._solve_record` raise on F - wood and reads `False`; green on the 18 unperturbed installs.
- p3: `CONF_EXTERNAL_HEAT_ENTITY` dropped from the wood axis's key set: `REFUSE: axis wood: its defining predicate reads ['external_heat_entity'], outside its key set`, rc 2.
- A k5 projection made to read `cheaper` too (`saving_includes_wood` patched in-process): `Refuse: wood_fuel.saving_includes_wood must read only ['show_whatif'] of the view, ...: read ['cheaper', 'show_whatif']`.

- The repair's null control: `python3 -I tools/audit/enumerate.py d12-installs`, `--markdown` and `--installs` are byte-identical at 9ce0619f and at this head (`cmp`: 128 lines sha256 412db549e872..., 34 lines 9be2e9d1f8ab..., 1 line 952dfedc0f42...). docs/setup.md and the registry are unchanged.

## Figures

- D5 seat s6, `text_ledger.py` M4 units (`python3 -I tools/audit/check_scopes.py --repo .`, its D5 line): 4491 at origin/main `0718b3c629`, 4499 at `27539adf`, 4507 at the merge `f30b8b11` (`FAIL D5 ... over ledger.max_units 4500: s6 holds 4507 units`, rc 1), 4271 at this head (`ok D5`, rc 0); s10 4075 -> 4311 at this head; every other D5 seat unchanged.
- Where s6's +16 comes from (`check_scopes.blob_units(repo, ref)('D5', f)` per file at each ref): `tools/audit/enumerate.py` 33 at the merge base `f6ac7036` and origin/main, 49 at `27539adf` (this branch's +16). Main's own +8 in s6: `tools/audit/seat/pr_args.sh` 273 -> 279, `tools/audit/seat/update_pr.sh` 32 -> 34.
- `python3 -I tools/audit/check_scopes.py --self-test --repo .`: rc 0 at `27539adf`, at the merge base `f6ac7036` and at origin/main `0718b3c629` alone; at this head `SELF-TEST passed (every perturbed scope refused)`, rc 0. At `f30b8b11` (no re-cut) the live check exits 1 on D5 s6, which is the arm `null control: the live D5 and D6 pass the cap and the line` CI read False.
- `python3 -I dev/audit/harnesses/owner_only_channel.py`: `RESULT arms=48 failed=0`, rc 0 at this head; `RESULT arms=48 failed=1` (`FAIL SCOPES null`), rc 1 at `f30b8b11`, the null control.
- `python3 tests/structure.py` at this head: STRUCTURE RATCHET PASSED.
- Scoped gate at this head: `MODE: FULL -- every test script runs` (`tests/closure.py select --diff 0718b3c629`), reason: `tests/closure.py changes the gate itself`; left to CI.
- 128 cells (16 rows x 8 columns): `python3 -I tools/audit/enumerate.py d12-installs | wc -l`; its per-column cells: `python3 -I tools/audit/enumerate.py d12-installs | cut -f2 | sort | uniq -c` (cooling=yes 16, also=— 16).
- 18 null-control installs, each a published plan of 96 steps, status `optimal` (0.53-3.56 s each in a scratch prototype of the same observable): `python3 -I tools/audit/enumerate.py d12-installs --installs` then `si_plan_published` per install (the arm's own loop); the arm's check reads them all true.
- 7 distinct `_OPTION_FIELDS` gates, 3 named by rows and 4 `not_user_facing`: `PYTHONPATH=tests/hastub:custom_components python3 -c "from heatpump_optimizer import config_flow as c; print(sorted({f.when.__name__ for f in c._OPTION_FIELDS if f.when}))"`.
- enumerate.py self-test at this head: `python3 -I tools/audit/enumerate.py --self-test` 166 arms (unchanged), `--self-test --production` 60 arms (54 at d27328c6, plus the four planted and two live bundle arms).
- 160 cells (16 rows x 10 columns) at this head: `python3 -I tools/audit/enumerate.py d12-installs | wc -l`; 22 null-control installs: `python3 -I tools/audit/enumerate.py d12-installs --installs`, each a published plan per doc_claims' arm (`ok   the null-control row: a plan is published on every install --installs prints`).
- docs/setup.md's block is byte-identical to `python3 -I tools/audit/enumerate.py d12-installs --markdown` at this head; `python3 tests/doc_claims.py`: `ALL 460 checks PASSED`, 2 min 43 s on this host.
- enumerate.py self-test: 220 arms at 9ce0619f under venv-ci, and none in a bare python3 (ModuleNotFoundError). At this head: 166 bare (`python3 -I tools/audit/enumerate.py --self-test`, the same 166 the merge base runs) plus 54 (`--self-test --production`) = 220. No arm was dropped.
- doc_claims at this head: 460 checks pass, the new one included (`python3 tests/doc_claims.py`). At 41b76d6d: 459 checks pass, 1 min 21 s on this host against the 56.1 s `tests/closures.json` records (the arm's 19 setups): `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`. Its closure and seconds are re-recorded by closures-autofix (prepr ran with `PREPR_SKIP_CLOSURES=1`, owner ruling).
- Scoped gate: `MODE: SCOPED -- 4 script(s) run, 36 scoped out` (`tests/closure.py select --diff 3f27f27d60`); doc_claims, entities (2896 pass), harness_headers (112 pass), md_tables (0 swallowed, orphaned or misrendered lines) green. `dev/audit/rounds/round4/D6/claims.{md,json}` are that harness's re-run output: C108 counts 106 relative links, 103 before, the three this diff adds.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no budget moved.

## Red checks

- `governance / instrument-self-tests` (job 146121133005 at 27539adf, merge ref 98a82271): introduced by this branch merged with main, repaired at this head (7d28869e). The two failing steps were `tools/audit/check_scopes.py --self-test --repo .` (arms `null control: the live D5 and D6 pass the cap and the line`, `the default verdict passes the live scopes`, `the default invocation exits 0 on the live scopes` and `the verdict's plant in .claude/workflows/ is a D5 unit` read False) and `dev/audit/harnesses/owner_only_channel.py` (`FAIL SCOPES null`). The `selftest_scope self-test: 178 checks, N failed` lines and the `FileNotFoundError: 'bash'` in that log are `selftest_scope_mutants.sh`'s killed mutants; the self-test step itself printed `178 checks, 0 failed`. Cause: neither side alone, the sum. This branch's `tools/audit/enumerate.py` adds 16 D5 units to seat s6 (4491 -> 4499 at the base it was cut from), main added 8 more (`pr_args.sh`, `update_pr.sh`), and the merge holds 4507 against `ledger.max_units` 4500. Repair: re-cut D5, `tools/plan/**` from s6 to s10. Cheaper detector: `python3 -I tools/audit/check_scopes.py --repo .` (under 2 min) on the merge with current main before handoff. Scoped prepr does not run it, and the head alone passes it, so only a check of the merge tree catches this. Its standing cost is a merge plus that run per handoff, which `prepr.sh` does not do today. Recorded here, nothing built.
- `tests / closures` (run 146068002203 at 6ca3a859) and `tests / closures-autofix` (`skip-classifier-disagrees`): introduced by this branch, repaired at this head (d98ffe07). Cause: `UNDER-SCOPED`. 1ec0da15 moved `tools/audit/enumerate.py` off the INERT list. tests/entities.py reads it, but that commit re-derived only tests/doc_claims.py's closure. Repair: `./tests/derive_closures.sh --single tests/entities.py` on Linux, which adds exactly that one file. Cheaper detector: when a file leaves INERT, re-derive every closure that reads it, not only the one whose new arm caused the move. The `closure: files on the INERT list are actually read` refusal named only the doc_claims.py reader.
- `governance / instrument-self-tests` (job 145904348092; at 9ce0619f job 146053188402): introduced by this branch, repaired at this head (a7bd0724, cdeb2e82). Cause: a new integration import in an instrument the governance job runs stdlib-only. d12-installs in `tools/audit/enumerate.py` imports the integration package (`si_production`). The job runs `python3 -I tools/audit/enumerate.py --self-test` on a runner python3 without the integration's requirements, so the import died in `tests/hastub/homeassistant/config_entries.py` (`No module named 'voluptuous'`). Loading const.py by path does not cure it: every registry gate calls `config_flow` (aiohttp, voluptuous), `sensor`, `thermal_model` or `wood_fuel` (numpy). Repair: the bare self-test leaves the d12-installs arms out and says so, and tests/doc_claims.py runs them through `--self-test --production` in the tests job. Cheaper detector: `python3 -I tools/audit/enumerate.py --self-test` in a bare python3 before handoff, which scoped prepr (PREPR_SKIP_CODE/CLOSURES) does not run. At 9ce0619f it exits 1 with that ModuleNotFoundError. At this head it prints `SELF-TEST passed (166 arms)`, rc 0 (`python3.12 -m venv --without-pip` interpreter, no packages).
- `tests / closures` (job 146053188724 at 9ce0619f) and `tests / closures-autofix` (job 146053189566, `AUTOFIX: skip-merge-failed`): introduced by this branch, repaired at this head (1ec0da15). Cause: `INERT READS UNDER-APPROXIMATED`. tests/doc_claims.py's new arm imports `tools/audit/enumerate.py` and reads `dev/audit/config/supported_installs.json`. Both are INERT by prefix, so the autofix's merge refused the INERT-and-read pair and pushed nothing. Repair: both go on `INERT_EXCEPT` and the closure is re-derived on Linux with `--single`. Cheaper detector: `./tests/derive_closures.sh --single tests/doc_claims.py` on Linux before handoff. At 9ce0619f it ends `closure: files on the INERT list are actually read by tests` with those two files, rc 1. The previous code seat ran prepr with `PREPR_SKIP_CLOSURES=1`, which skips it.
- `tests / closures` (job 145785973198 at 29b91f72) and `tests / mutation` (jobs 145785694348 at 29b91f72, 145806575577 at be0a6a61): inherited, not this branch's. Both commits are #4113's (R11-D12-tank-ambient: its delivery row and the bot's `ci: re-record closures`), and they entered this ancestry through the merge of origin/main f6ac703681 (17e87a84). Main repaired both there: the closures red by `closures-autofix`'s `ci: re-record closures` (be0a6a61) and the mutation red by `mutation-autofix`'s `ci: pin killed mutants` (3d2df025), both ahead of #4113's merge. None of this branch's own commits (74d1a04e, 1b269411, 00068cd0, 41b76d6d) carries a red closures or mutation run, and `tools/pr/ci_predict.py` at 41b76d6d predicts no closures, fast, governance or instrument red. Cheaper detector: none is owed here. The autofix jobs are that detector, and they repaired both on #4113's own branch before it merged.

## Forward-carry

- Verdict note 1 (k5 on empty sequences): built here. `build_wood_fuel_view` returns on empty sequences at every evaluated install (the universe evaluates all 640 per row); the k5 adaptor evaluates the view on an empty and a one-step horizon, refuses a disagreement, and refuses a projection reading any view field but its declared `reads` (planted arms "k5 reading a field the empty horizon zeroes is refused", "k5 reading a field it does not declare is refused"). Carry: dismissed: built in this pull request
- Verdict note 2 (the per-step tank-surroundings gate): the row is not in the table, its predicate unmerged. When R11-D12-tank-ambient-entity adds it, its gate is the per-step entity read (true only with the entity configured), with `also_needs` that entity key; a gate true on the yearly-mean fallback is refused by the empty-M branch (e1). A `when=` gate it adds is red under check (i) until a row or a `not_user_facing` entry names it; the repair is the registry row and `python3 -I tools/audit/enumerate.py d12-installs --markdown` into docs/setup.md's block. Carry: R11-D12-tank-ambient-entity
- Verdict note 3 (Cooling's second absent form): built. The cooling axis declares `absent_also` (mode entity set, `CONF_NO_COOLING_CIRCUIT: True`), every row is rendered under both forms, and differing cells are refused (planted arm "a row whose cells differ across an axis's two absent forms is refused"); no row at this head reads the mode entity. Carry: dismissed: built in this pull request
- Verdict note 4 (the 18-install null control): measured, all 18 true (`## Figures`); none failed, so no finding against the null control. Carry: dismissed: measured in this pull request
- Design Carry 3: a group that merges after this one and moves a gate the table renders reddens `check_supported_installs` on docs/setup.md; the repair is `python3 -I tools/audit/enumerate.py d12-installs --markdown` into the block, never a hand edit, and a removed predicate (R11-OWNER-WOOD-COST-SAVING's `saving_includes_wood`, if #4067 removes it) is a registry row removed or re-pointed. Carry: R11-D12-wood-plant
- The same for the standing-loss row: when R11-D12-tank-ambient's option lands, a row "Tank standing loss by surroundings" enters only if it cites a production predicate (expected cells `needs hot-water tank or buffer tank`, the disjunction §2 renders); a `when=` gate it adds is red under check (i). Carry: R11-D12-tank-ambient-entity
- Round-end regeneration (design §8 (4) is the LEVELS group's): the round-end docs pass re-runs `--markdown` after the D12 groups merge, and removes each row's `planned:` mark whose group has merged (registry `planned` marks at this head: R11-D12-idle-floor x2, R11-D12-apply-schedule-dhw, R11-D12-card-buffer-label, R11-D12-wood-plant, R11-OWNER-WOOD-COST-SAVING, R11-D12-no-indoor-house, R11-D12-no-indoor-learners). Carry: R11-SEAM-docs

## Friction

dev/governance/roles/fixer.md: contradiction: the repair brief prescribed a stdlib-only enumerate.py (const.py by file path), which cannot pass the bare self-test, because every d12-installs gate is a production call that needs aiohttp, voluptuous or numpy. A seat earlier on 2026-12-06 stopped on it with a question, and the 10:50Z fire note re-dispatched the repair without answering. This head answers it with option (b) (`## Head`). Carry: dismissed: answered in this pull request by option (b), a reviewer's block re-opens it
tools/audit/seat/failure_logs.sh: stale: it resolves the head with `gh pr view`, which this cloud seat's gh refuses (GraphQL), so it exited 2. The logs were read over REST (`commits/<sha>/check-runs`, `actions/jobs/<id>/logs`). Carry: dismissed: read over REST
dev/governance/roles/fixer.md: unclear: the brief's step ref handoff-wip/r11-docs-supported-installs held the previous seat's BLOCKED.md on a line that does not descend from 9ce0619f, so no fast-forward step push was possible and none was forced. Carry: dismissed: deleted after the return push, as the brief directs
dev/governance/roles/fixer.md: unclear: the 4132 repair2 continuation names the return ref handoff/r11-docs-supported-installs-4132-repair2, while PROMPT.md's step ref handoff-wip/r11-docs-supported-installs again held earlier seats' BLOCKED.md commits (ef8d218e) that this head does not descend from; the step pushes went to handoff-wip/r11-docs-supported-installs-4132-repair2, nothing was forced. Carry: dismissed: deleted after the return push

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





