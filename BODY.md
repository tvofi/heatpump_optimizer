R11-DOCS-SUPPORTED-INSTALLS, stage (b): the supported-installs table the owner asked for (tvofi 2026-12-05), built to the approved design `design.md` at 4ffc77fa507a809f72530babb106591255ceb5b1 (design/r11-docs-supported-installs, revision 3), approved by `Design review: approve 4ffc77fa...` at 803dcaab8886a2bb4bda2252cae69f7c252eb2c5. No production file changes.

`docs/setup.md` gains "Before you start: what works on your install": one static markdown table between the comment markers `begin supported-installs` / `end supported-installs`, a row per user-facing feature, a column per install axis that gates one (hot-water tank, buffer as a store, wood or secondary heat, cooling circuit, indoor sensor or room list, two zones), the control path, and "Also needs". README links it from "Supported heat pumps and controls" and from the head of "Known limitations".

No cell is written by hand. The registry `dev/audit/config/supported_installs.json` names per row a gate of one declared kind (k1 a production config predicate, k2 a const key's non-None presence, k3 a `ThermalParameters` property or a coordinator predicate on a stub carrying only `thermal_params`, k4 the observed null control, k5 a payload projection over its producer's view), its owning module, and `planned: <GROUP>` (registry only) while an open group changes it. `python3 tools/audit/enumerate.py d12-installs` evaluates each gate on every subset of the six axes at each of the five control levels (none, on/off switch, set-point, heat-curve entity, frequency entity), under both absent forms of the cooling axis, and renders per design.md §2 "Cell rule": `yes`, `needs X`, `needs X or Y`, `not with X`, `not supported`, with the empty-M branch (`also_needs`, `unsupported`, else refused) and the two-sided `yes` witness. `--markdown` prints the docs block, `--installs` the 18 installs of the null control. `tests/doc_claims.py`'s new arm `check_supported_installs` compares the page's block with the generator line by line, observes the null-control row on all 18 installs, and refuses an `_OPTION_FIELDS` gate no row or `not_user_facing` entry names (check (i)) and a row gate its owning module no longer references (check (ii)).

Departures from the design, each forced by the tree at this head:

- Rows whose predicate has not merged leave the table, as §3 says ("each row names its production symbol at stage (b) or leaves the table"): "Tank standing loss by surroundings" (R11-D12-tank-ambient, handed off, unmerged), "Tank surroundings read per step" (R11-D12-tank-ambient-entity, not started), and "Cooling planned": R11-D12-cooling-writers merged in #4114 (this base) and added no config predicate, only a run-time hold on the pump's mode reading cooling (`supply_hold`, `_space_let_go`), so the cooling-circuit field's lambda is a `not_user_facing` entry with that reason (design Carry 2's else branch). The Cooling column stays and reads `yes` on every row: no feature row is gated by it. "Also needs" stays and reads `—` on every row until a row declares `also_needs`.
- The README links the section anchor, not a per-row anchor: a row anchor needs inline HTML in a table cell, and the block is kept plain markdown. Known limitations keeps its prose; its head now says the table holds which feature needs which part of an install.
- The control-surface levels include `none` (the install E): a gate true with no actuator is `yes`, one true only on some levels is `needs <levels>`, one false only on some is `not with <levels>`.
- k5 additionally declares the view fields its projection reads (`reads: ["show_whatif"]`), recorded on a read-only mapping (`SiReads`), so verdict note 1's "pin that the projection reads `show_whatif` and nothing that the empty horizon zeroes" is a refusal in the adaptor rather than prose.
- A k1 axis-defining predicate is also run on a recording mapping with the axis absent, and any key it reads outside the axis's key set is refused. Without it, design §6's p3 (drop `CONF_EXTERNAL_HEAT_ENTITY` from the wood key set) could not redden: an absent axis sets none of its keys, so the true-present/false-absent check alone never sees a key missing from the set.

## Setup matrix

The D12 axes the table reaches, every combination evaluated by the universe (64 axis subsets x 5 control levels = 320 installs per row and absent form), plus the invariance probes (`CONF_PRICE_SOURCE: tibber`; emitters radiators/radiators and floor/floor) that every row gate must not move with on E and on F:

| axis / level | rows that need it (computed) | check |
|---|---|---|
| hot-water tank | hot-water planning, legionella | universe cells; `check_supported_installs` block comparison |
| buffer as a store (throttling valve, >= 100 L) | buffer as a store, mixing-valve recommendation | same |
| wood or secondary heat | wood planning, savings counts wood's heat | same; p1, p1b below |
| cooling circuit (two absent forms) | none; the agreement check runs on every row | universe refusal arm "cells differ across an axis's two absent forms" |
| indoor sensor or room list | measured room, house learner, room thermometers | same |
| two zones | two-zone model | same |
| control: on/off switch | switched off in expensive hours, frost hold | same |
| control: set-point (water unit) | flow lift and heating ceiling | same |
| control: heat-curve entity | heat-curve shift | same |
| control: frequency entity | compressor frequency control | same |
| control: none, every axis absent (E) | plan published | null control below |
| emitters, price source | none: a gate moving with them is refused | `si_check_spec` invariance arm |

Null control (D12): no production file changes, so every golden is byte-identical; the null-control row ("Price-optimised 24-hour plan, published on sensors") is observed on E, F, each F minus one axis, each E plus one axis and each E plus one control level (18 installs).

## Head

Head delta for re-review from `9ce0619f9e7e13c439eec018dfe37e37c2618e32`: none. The repair seat pushed no code, because the prescribed repair cannot pass the bare self-test (see `## Red checks`).

`9ce0619f9e7e13c439eec018dfe37e37c2618e32` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`9ce0619f9e7e13c439eec018dfe37e37c2618e32` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4132.md`. The authored code head is `41b76d6de445b16306dcba7a98a8436aae692fe2`.

`17e87a84ffdbcfc9dee8068fc549a99c84a94476` merges origin/main `f6ac703681` into the authored code head `41b76d6de445b16306dcba7a98a8436aae692fe2` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`41b76d6de445b16306dcba7a98a8436aae692fe2`, merge base 3f27f27d600a4427b574d282377658979ecb700f (origin/main, Merge #4114), measured 2026-12-05T23:00Z to 2026-12-06T01:00Z.

## Mutation proof

The fix adds lines and reverts none, so there is no LINE_REVERT. The cell rule's and the adaptors' predicates, probed with `python3 tools/audit/seat/mutant_run.py --probe --diff 3f27f27d60...HEAD --cmd 'python3 -I tools/audit/enumerate.py --self-test' --mutant 'tools/audit/enumerate.py:<line> <OP>'`:

- `PROOF tools/audit/enumerate.py:612 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (`si_mapping`: the adaptor's refusal of a non-mapping (None))
- `PROOF tools/audit/enumerate.py:660 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (k5: an empty/one-step disagreement or an undeclared read refused)
- `PROOF tools/audit/enumerate.py:703 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (monotonicity refusal)
- `PROOF tools/audit/enumerate.py:707 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (separability refusal)
- `PROOF tools/audit/enumerate.py:710 CMP_BOUND: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the minimal-set computation)
- `PROOF tools/audit/enumerate.py:711 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the unreadable-requirement refusal (|M| > 2, or a disjunction of non-singletons))
- `PROOF tools/audit/enumerate.py:715 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `not with` branch)
- `PROOF tools/audit/enumerate.py:717 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `yes` branch)
- `PROOF tools/audit/enumerate.py:719 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the `needs X` branch)
- `PROOF tools/audit/enumerate.py:725 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the two-sided `yes` witness)
- `PROOF tools/audit/enumerate.py:740 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the non-empty-M branch (also_needs or unsupported on a gate true somewhere refused))
- `PROOF tools/audit/enumerate.py:744 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the e1 `also_needs` branch)
- `PROOF tools/audit/enumerate.py:751 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the two-absent-form agreement)
- `PROOF tools/audit/enumerate.py:768 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (the one-observed-row refusal)
- `PROOF tools/audit/enumerate.py:786 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (an axis's defining predicate true present, false absent)
- `PROOF tools/audit/enumerate.py:788 GUARD_OFF: killed by tools/audit/enumerate.py, which the diff changed; green on the head and on an inert edit` (an axis predicate reading outside its key set)

The doc_claims arm, mutated by hand in a `git archive HEAD` copy, each run of `check_supported_installs` alone (`tests/doc_claims.py` is outside prepr's draw):

- `si_block_drift` returning `[]`: KILLED by "one flipped cell is red (null control)" and "a production gate flipped moves the generated block (null control)"
- `si_plan_published` returning `True`: KILLED by "the observable reads false when the solve raises (its null control)"
- `si_unnamed_gates` dropping the unnamed set: KILLED by "a new gated field no row names is red (null control)"
- `si_unreferenced` guard to `False`: KILLED by "a gate its module no longer references is red (null control)"

Red first: `check_supported_installs` alone, the arm and the generator in the worktree, docs/setup.md as at the merge base (no block): `FAIL docs/setup.md's block is the generator's output, line by line [the page carries no supported-installs block with a feature row]`, 1 of 10 checks failed; with the generated block, 10 of 10 pass.

## Unpinned sites

`python3 tools/audit/seat/mutant_run.py --diff 3f27f27d60...HEAD --path tools/audit/enumerate.py --cmd 'python3 -I <scratch>/si_only.py' --report-only` (every diff mutant of enumerate.py, the killing command running `si_self_test`, the planted d12-installs universe arm and the docs-block comparison), at 7fbf6b2a, before the last guard removal: 50 SURVIVED. Each, by site:

- `SI_STEP` CONST_SWAP (a one-step price 2.0 for 1.0), `sys.path.insert(1, p)` for 0, `range(len(ids) + 2)` for `+ 1` (a combination longer than the set is empty), `return got[1]` and `return out[1]` past the guard that the two are equal: equivalent mutants, no killing check exists.
- `SiReads.__iter__` RETURN_DEL: no gate iterates an install (each reads keys by `get`, `in` or `[]`); `__iter__` is the Mapping ABC's required method. Equivalent for every gate in the registry.
- The `if not reg.get("axes")` guard (GUARD_OFF, STMT_DEL): deleted in the next commit, a row false on every install already refusing a registry with no axis; its arm stays.
- 37 sites inside `si_self_test` and `_si_refused` (CONST_SWAP of planted values 1 to 2, CALL_DEL / STMT_DEL of an `arm(...)` call or a planted edit) and `self_test`'s call of `si_self_test`: the self-test's own arms and their driver; deleting one removes an arm rather than reddening one.

## Null control

At the merge base the universe does not exist (`python3 -I tools/audit/enumerate.py d12-installs`: `invalid choice: 'd12-installs'`, rc 2) and docs/setup.md carries no block. Perturbations at the head, each in a `git archive HEAD` copy:

- p1 (design §6): `wood_furnace_on` returning True: `FAIL the registry renders (enumerate.py d12-installs --markdown) [axis wood: its defining predicate is not true with it present and false with it absent]`.
- p1b: `saving_includes_wood` returning True: `FAIL docs/setup.md's block is the generator's output, line by line [line 15: page "| Savings figure counts wood's heat [6] | yes | yes | needs wood or secondary heat | ...", code "| Savings figure counts wood's heat [6] | yes | yes | yes | ..."]`.
- p2: the arm's own "the observable reads false when the solve raises (its null control)" makes `coord._solve_record` raise on F - wood and reads `False`; green on the 18 unperturbed installs.
- p3: `CONF_EXTERNAL_HEAT_ENTITY` dropped from the wood axis's key set: `REFUSE: axis wood: its defining predicate reads ['external_heat_entity'], outside its key set`, rc 2.
- A k5 projection made to read `cheaper` too (`saving_includes_wood` patched in-process): `Refuse: wood_fuel.saving_includes_wood must read only ['show_whatif'] of the view, ...: read ['cheaper', 'show_whatif']`.

## Figures

- 128 cells (16 rows x 8 columns): `python3 -I tools/audit/enumerate.py d12-installs | wc -l`; its per-column cells: `python3 -I tools/audit/enumerate.py d12-installs | cut -f2 | sort | uniq -c` (cooling=yes 16, also=— 16).
- 18 null-control installs, each a published plan of 96 steps, status `optimal` (0.53-3.56 s each in a scratch prototype of the same observable): `python3 -I tools/audit/enumerate.py d12-installs --installs` then `si_plan_published` per install (the arm's own loop); the arm's check reads them all true.
- 7 distinct `_OPTION_FIELDS` gates, 3 named by rows and 4 `not_user_facing`: `PYTHONPATH=tests/hastub:custom_components python3 -c "from heatpump_optimizer import config_flow as c; print(sorted({f.when.__name__ for f in c._OPTION_FIELDS if f.when}))"`.
- enumerate.py self-test: 220 arms at the head, 166 at the merge base: `python3 -I tools/audit/enumerate.py --self-test`, 35 s on this host.
- doc_claims: 459 checks pass, 1 min 21 s on this host against the 56.1 s `tests/closures.json` records (the arm's 19 setups): `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`. Its closure and seconds are re-recorded by closures-autofix (prepr ran with `PREPR_SKIP_CLOSURES=1`, owner ruling).
- Scoped gate: `MODE: SCOPED -- 4 script(s) run, 36 scoped out` (`tests/closure.py select --diff 3f27f27d60`); doc_claims, entities (2896 pass), harness_headers (112 pass), md_tables (0 swallowed, orphaned or misrendered lines) green. `dev/audit/rounds/round4/D6/claims.{md,json}` are that harness's re-run output: C108 counts 106 relative links, 103 before, the three this diff adds.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no budget moved.

## Red checks

- `governance / instrument-self-tests` (job 145904348092 at 9ce0619f): introduced by this branch, **not repaired at this head**. Cause: d12-installs in `tools/audit/enumerate.py` imports the integration package (`si_production`), and the governance job runs `python3 -I tools/audit/enumerate.py --self-test` on a python3 without the integration's requirements, so the import fails at `tests/hastub/homeassistant/config_entries.py` (`No module named 'voluptuous'`). Loading const.py by file path is not enough. The registry's gates call `config_flow` (aiohttp, voluptuous), `sensor` (the HA stub) and `thermal_model` (numpy), and with the package `__init__` bypassed the same run refuses at `config_flow._power_switch: No module named 'aiohttp'`. The repair is held on a design question, recorded in BLOCKED.md on handoff-wip/r11-docs-supported-installs. Cheaper detector: `python3 -I tools/audit/enumerate.py --self-test` in a bare python3 before handoff, which scoped prepr (PREPR_SKIP_CODE/CLOSURES) does not run.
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

dev/governance/roles/fixer.md: contradiction: the repair brief prescribes a stdlib-only enumerate.py (const.py by file path, no requirement added to the job), yet the d12-installs registry gates are production calls into config_flow, sensor and thermal_model that need aiohttp, voluptuous and numpy, so the bare self-test cannot pass under it; the seat stopped with a question in BLOCKED.md and ran no prepr. Carry: dismissed: held as the question in BLOCKED.md on handoff-wip/r11-docs-supported-installs, for the dispatcher

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


