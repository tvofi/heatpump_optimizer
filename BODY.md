Part 1 of R12-OWNER-LEARNED-EDITS: an edit of "Tank heat loss (learned)" on the options page now counts from the next start, and learning starts again from the new value. The profile store records the configured value the cooling rate started from (`cooling_configured`, declared in `store_schema.py` under `DOMAINS["dhw_profile"]`); `StandbyCooling.superseded` drops the learned rate and its sample count when that differs from the setting in force, on load and on weekly-snapshot restore. The help text states this in `strings.json` and all six locales (`da`, `de`, `en`, `fi`, `nb`, `sv`), and `docs/configuration.md` states it in the tank-heat-loss table row.

Part of #4926

Parts for #4927 and #4928 wait on `R12-MOVE-M8-LEARNER-STATE` and `R12-OWNER-EMITTER-CONDUCTANCE`, neither of which is in `origin/main` at `5058e9d108`.

Ported onto `origin/main` (`5058e9d108`) from the reviewed Part 1 commit `05f751bbf42a536aced67f2193b6bb03af4b8e53`, placing `cooling_configured` in `store_schema.py` (moved out of `store.py` on `main`) and dropping the stale triage pin `tests/mutation_ledger/survivor_triage/dhw_learning.py/StandbyCooling.load.GUARD_OFF.8cdfedb0.json` alongside `tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.apply_payload.GUARD_OFF.9baa6f6b.json`.

| install / path | result | test |
|---|---|---|
| option edited, 0, 1 and 300 samples stored | new value, 0 samples | `tests/features_model.py`, #4926 section |
| option unchanged, with and without a tank sensor | learned rate and count kept | same |
| edit, learn, restart; then old value put back | learned rate kept; putting old value back counts as an edit | same |
| `set_thermal_parameters`, then reload | what is learned afterwards survives | same |
| store from an earlier release, nothing learned | the setting wins | same |
| store from an earlier release, samples learned | learned rate kept; a later edit counts with no sample between | same |
| weekly snapshot taken by this release before an edit, or of the same setting | new setting kept, or rate restored | same |
| start with the setting unchanged; first start with an empty store | the store is not written | same |
| combi boiler, swapped tank sensor | no row: the comparison reads one number, never install type; another tank's record is not read | n/a |

Design choice: comparing `cooling_configured` inside `StandbyCooling.superseded` keeps the cooling owner authoritative for both startup load and snapshot restore without adding store writes to `config_flow.py` or `coordinator.py`.

Limits:
- An edit made on an earlier release, with samples already learned, stays ignored until the next edit: that store does not record which setting it started from.
- A weekly snapshot taken by an earlier release has no `cooling_configured` key, so restoring it with learned samples still brings the old rate back after an edit (as before this change; snapshots taken by this release carry `cooling_configured` and keep the new setting).
- An edited tank volume still keeps the rate learned on the previous tank (as before this change).
- A release that changed the default would count as an edit for an install that left the field unset.
- The options page does not yet show the learned value in use (needs `config_flow.py`, outside this part's files); it states beforehand that an edit restarts learning.
- Other settings a learner keeps a value of (including solar settings) are not covered in this part.
- Remaining items above (`#4926` display/class test/pre-upgrade snapshot/tank volume, plus `#4927` and `#4928` waiting on `R12-MOVE-M8-LEARNER-STATE` and `R12-OWNER-EMITTER-CONDUCTANCE`) remain open under `R12-OWNER-LEARNED-EDITS` on `handoff/audit-r12-roster` (not yet on `origin/handoff/audit-r11-roster`, so `## Forward-carry` reads `none` for `carry_audit.py`).

## Head

c933d1ed11af7d19d9fa02c03f1c772567c0d284

## Mutation proof

Executed via `tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD` driving the header plus `#4926` section of `tests/features_model.py` (running the full file three times exceeds the 600 s command limit on this shared 4-CPU host; one full unmutated baseline run of `tests/features_model.py` at `b69f884548`, whose production and test files match `c933d1ed11`, completed in 525.3 s with exit 0):

- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:274 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:274 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:293 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:301 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:563 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:320 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/dhw_learning.py:302 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF dhw_learning.py:293 BOOLOP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`and` -> `or`: 2 of 17 checks failed: "a start with the setting unchanged leaves the stored document as it was" and "a first start with an empty store writes nothing")
- `PROOF dhw_learning.py:563 BOOLOP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`and` -> `or`: 1 of 17 checks failed: "restoring a snapshot from before an edit keeps the new setting")

## Null control

With the `#4926` checks added to `tests/features_model.py` on unmodified `origin/main` (`5058e9d108`), 8 checks failed (the 0, 1, and 300 sample edit rows all returned `(0.3, n)`, the edit-write control reported `0 saves`, putting the old value back returned `(0.7, 4)`, the older-store zero-sample row returned `(0.3, 0)`, the edit-after-older-store row returned `(0.3, 300)`, and restoring a pre-edit snapshot returned `(0.3, 300)`), followed by `AttributeError: 'StandbyCooling' object has no attribute 'superseded'`; the unchanged-option rows passed.

At HEAD (`c933d1ed11`), the unchanged-option rows keep `(0.3, 300)` with `0 saves` and an identical stored document; a first start with an empty store writes nothing.

## Unpinned sites

Each site is killed by `tests/features_model.py` (proofs above); pinning is left to `mutation-autofix`:

- `custom_components/heatpump_optimizer/dhw_learning.py:274 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:293 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:293 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:301 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:563 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:563 GUARD_OFF`: pinned by mutation-autofix

## Figures

- `Architecture score: dS +0.0000 NULL` — `python3 -I tools/audit/archscore/score.py --diff origin/main HEAD`
- Unpinned sites: 260 against 254 at `5058e9d108` (6 added by this diff, all killed above) — `python3 tests/mutation_table.py --scope changed --base origin/main --jobs 2 --budget-minutes 10`
- Structure ratchet: passed — `python3 tests/structure.py`
- `#4926` checks: 17 of 17 passed at head — block run of `tests/features_model.py`
- DHW seam checks: 104 of 104 passed — `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`
- Markdown tables: 0 defects — `node tests/md_tables.mjs docs/configuration.md`
- Privacy check: exit 0 — `python3 -I tools/audit/seat/ref_privacy.py --check`
- Predictor: 0 closures/fast/governance/instrument reds; 6 added unpinned sites — `python3 -I tools/pr/ci_predict.py --base origin/main`
- Class ratchet: 27 classes, 25 controls run, 0 failed — `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`
- Guard pins: 658 passed — `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- Arch score head checks: 18 passed — `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`

## Red checks

- `tests / mutation` at c933d1ed11af: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
