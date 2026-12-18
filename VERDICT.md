Fix review: blocked 7168fb476b884b896f894af261c9e7ad36d089f6 class-open: axis d12 unenumerated (e.g. emitters: building_preset under menu_heating_building)

bus-nonce: ce6e68ac5f7a538c9ad271ba3bd2cf5a

Round: first (full review, no earlier verdict).

## Block

The `## D12 matrix` states its own enumeration rule: "the axes reached are those whose pages move". Every leaf page in `_MENU_NODES` changed its parent menu, so that rule reaches the axis of every page it names. Its table has no row for these reached axes:
- emitters / house size: `building_preset` (advanced -> `menu_heating_building`)
- control surface (ECL110 MQTT, climate/number/switch): `heat_curve` (advanced -> `menu_heating_building`)
- on/off vs modulating pump, pump telemetry: `entities_pump` (advanced -> `menu_sensors`)
- room sensors / zones: `rooms` (top -> `menu_comfort_hot_water`); the table lists only `thermal_model_zones`

fix-review.md step 6 and the owner order (ROUND-NOTES, tvofi 2026-12-04/05) make an absent row of a reached axis a block, and a paperwork note on `custom_components/` blocks too (C5). The behaviour is tested. Each row's return target is killed by a check that asserts it, as the moved-row mutants in `ev/hand_mutants_index.md` show (m4, m10, m11, m12). The repair is therefore body-only: add the four rows and name these checks:
- `heat_curve`: "the heat curve page saves its MQTT wiring"
- `building_preset`: "enabling the preset derives physics from the answers"
- `entities_pump`: "five fault-text entities are refused with their own error; null control, four save"
- `rooms`: "a submitted list saves as the list"

Also add a row for any other D12 page the rule returns that I have not listed. No code change is owed.

## Findings

- The body's 47 `_MENU_NODES` row LINE_REVERT proofs (`config_flow.py:1474-1523`) are killed by `NameError` on `_ADVANCED` at import, not by placement. Likewise `:3550` (restores the deleted `async_step_advanced`). These are not proof of the placement or return-target claims. I re-proved the behaviour with reason-correct hand mutants (m4-m12; m7, the unconfirmed factory reset returning to `init`, survives `tests/config_flow_steps.py` and is killed only by `tests/features.py`). The body should cite reason-correct kills. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- `vacuous_probe.py` on the body as written prints `rule C 51`, because the `## Mutation proof` block writes `PROOF <file>.py:<line>:LINE_REVERT:` without the `custom_components/heatpump_optimizer/` path. Normalised to the path form, the probe prints `C 1`: `config_flow.py:1479`, the blank line whose revert re-adds the unused `_TOP`. That one is dispositioned as equivalent in prose but not in a form the probe reads. Re-spell the proof lines and add a parseable disposition for `:1479`. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- Back is asserted on two submenus only (`menu_grid`, `menu_sensors`; `tests/config_flow_steps.py:2040`), one per `parent_menu` branch. The logic is generic and my m1 and m6 kill, so this is not a block. A loop over every submenu would pin the class. Carry: R11-OPTIONS-FLOW-CONSOLIDATION

## Evidence

- Head `7168fb476b884b896f894af261c9e7ad36d089f6` = PR head read by REST (`pulls/4324`), author `hpo-author[bot]`. Merge base = `origin/main` `99d5cea938`. `git merge-tree --write-tree origin/main <head>` rc=0 (`ev/merge_tree.txt`).
- CI: `merge_train.py classify` prints `GREEN 7168fb47... pending: none red: none`, rc=0 (`ev/classify.txt`). The cloud CI ref `ciproxy/4324-7168fb47` RESULT.md reads `VERDICT: PASS`, `MODE: SCOPED -- 28 script(s) run, 14 scoped out`. The `## Red checks` section names the earlier owed reds (`tests / coverage-ratchet`, `tests / coverage`, `tests / fast (3.14)`).
- Mutation: all 56 LINE_REVERTs `vacuous_probe.py --spec-out` draws, less the refused blank `config_flow.py:1479`, run with `mutant_run.py --spec` under `config_flow_steps.py && assistant.py`. Result: 55 KILLED, `SURVIVED NULL` (`ev/mutant_sweep_line_reverts.log`). Hand mutants m1-m12 are in `ev/hand_mutants_index.md`: every one killed, m7 by `tests/features.py` only.
- At the head, `PYTHONPATH=tests/hastub`:
  - `tests/config_flow_steps.py`: `ALL 996 checks PASSED`. The body quotes 978 from an earlier head; the merge of main added checks.
  - `tests/assistant.py`: `ALL 164 assistant checks PASSED`.
  - `tests/doc_claims.py`: `ALL 473 checks PASSED`.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - `archscore --diff origin/main`: `dS +0.0000 NULL`.
  - `tests/entities.py` timed out at 600 s locally; CI's proxy run covers it.
- Claims: `GOLDEN_MODE=drift GOLDEN_REF=<base> tests/golden.py` and `env_drift.py --all` print `NO UNCLAIMED DRIFT` (57) and `NO STALE FIXTURE`. `node tests/card_drift.mjs` prints `8 state(s) moved and claimed, 42 identical`. Each claim moved.
- Budgets: `class_excess_loc` 16547->16541 and `module_excess_loc` 21600->21595, both down, from deleting `_menu`, `async_step_advanced` and the two menu views.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched by the three-dot diff.
- No production or user-facing reference to the removed `advanced` step remains in `custom_components/`, `README.md` or `docs/` (subagent sweep, all six languages).
- Finder's harness: none named (a directed owner design, not an audit finding). The hand mutants are this reviewer's instruments, not the finder's.
- Comms: `seat_comms.sh` init, heartbeat and checkpoints ran. No orchestrator command arrived.
