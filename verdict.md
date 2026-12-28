Fix review: blocked 34912ffebbe6f72f180a0c756a88a5ed23b74fe6 merge-conflict: stale hold_steps pin removed (0 stale pins, completeness_problems=0), but origin/main 0a62438dcd9d still conflicts in tests/features.py and tests/features_frozen_budgets.json
bus-nonce: 596a0e760dec1f674eb659cd4fd58eb8

Round: 3 (delta adversarial fix-review of #4951 stack r3 tip `34912ffebbe6f72f180a0c756a88a5ed23b74fe6`, delta `67de17c30c6f16f5ea4b4a11bca1f28918845335..34912ffebbe6f72f180a0c756a88a5ed23b74fe6`, against prior block `origin/probe/rev-4951-r2-7e8b83d1` at `67de17c30c6f16f5ea4b4a11bca1f28918845335`).

## Scope & delta

- Remote heads read live:
  - `refs/heads/handoff/r12-pr4951-stack-r3`: `34912ffebbe6f72f180a0c756a88a5ed23b74fe6`
  - `refs/heads/main`: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`
  - Merge base: `4b559714ef6ed1d2aa1876036241ed89a947bfb3`
- Governance role diff (`dev/governance/roles/` vs `origin/main`): empty.
- Delta (`67de17c30c6f..34912ffebbe6f72f180a0c756a88a5ed23b74fe6`): 1 file deleted (6 lines removed):
  - `D tests/mutation_ledger/killed_by/dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json`
- Zero `custom_components/` changes in the r3 delta; no review widening owed (`fix-review.md` step 12).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched against the merge base.
- `ref_privacy.py guard --ref refs/heads/handoff/r12-pr4951-stack-r3 --commits 34912ffebbe6f72f180a0c756a88a5ed23b74fe6 --over 67de17c30c6f`: `rc=0`.
- Evidence: `ev/r3_delta.patch`, `ev/head_and_version_check.txt`.

## Prior r2 blocking finding resolved

1. `tests/mutation_ledger/killed_by/dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json` removed (`34912ffebbe6f72f180a0c756a88a5ed23b74fe6`):
   - File absent from the tree; `git grep -n "417f1ed9"` finds zero references.
   - `tests/mutation_table.py` preflight checks all report 0 problems:
     - `cap_problems count=0`
     - `triage_routing_problems count=0`
     - `ledger_form_layout_problems count=0`
     - `completeness_problems count=0`
     - `stale_pins_closure count=0`
   - Ledger counts: `total_sites=12456`, `dispositions=11067` (down from `11068` in r2), `unpinned=1003` (unchanged from r2).
   - Live inventory check matched on `site["anchor"]` (`ev/hold_steps_live_sites.txt`):
     - `custom_components/heatpump_optimizer/dhw_charges.py:hold_steps RETURN_DEL 10e8abd9` (line 206, `store.limited`) has `in_ledger=False` and no entry under `tests/mutation_ledger/`.
     - `custom_components/heatpump_optimizer/mixing_valve.py:flow_needs_two_zone BOOLOP 7431f72e` and `RETURN_DEL 7431f72e` (line 79) remain `in_ledger=True`.
   - `tools/pr/ci_predict.py --base origin/main --only mutation`: `rc=0`, `stale_pin_lines=0`, `added_unpinned_lines=727` (matching `len(mt.added_keys(added))=727` across `len(added)=762` sites).
   - Note: `ev/mutation_completeness.txt` filtered live sites on `triage_key` (empty section); `ev/hold_steps_live_sites.txt` contains the `anchor`-keyed match.
   - Evidence: `ev/mutation_completeness.txt`, `ev/hold_steps_and_ratchet.txt`, `ev/hold_steps_live_sites.txt`, `ev/ci_predict_mutation_summary.txt`.

## Blocking finding (carried open from r2)

1. Content merge conflict against `origin/main` (`0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`, `fix-review.md` steps 12 and 13):
   - `git merge-tree --write-tree origin/main HEAD` exits `1` with content conflicts outside the two claim files:
     - `tests/features.py` (line 93096-93102 in `git merge-file -p`: `_ds_uses` allowlist; `origin/main` added `"forget_closed"`, `"heating_level_kw"`, `"run_open"` from `#4972`).
     - `tests/features_frozen_budgets.json` (`"lines": 105357` on `origin/main` vs `105459` on `HEAD`).
   - `tests/structure_budgets.json` auto-resolved via `LEDGER-MERGE` (`module_excess_loc: 19661 + both deltas = 19482`).
   - No `MERGE-CLAIM` conflict marker on `tests/golden/claimed_drift.txt` or `tests/golden/card_claimed_drift.txt`.
   - Fix: merge `origin/main`, resolve both conflicts (keep both sides' `_ds_uses` allowlist symbols in `tests/features.py`, re-measure `tests/features_frozen_budgets.json`), and re-run `tests/structure.py` after `LEDGER-MERGE`.
   - Evidence: `ev/merge_tree_origin_main.txt`.

## RESULT lines

RESULT mutation_completeness problems=0 stale_pins_closure=0 cap_problems=0 triage_routing_problems=0 ledger_form_layout_problems=0
RESULT mutation_counts total_sites=12456 dispositions=11067 unpinned=1003 base_unpinned=247 added_unpinned_sites=762 added_unpinned_keys=727 max_unpinned_sites=779
RESULT ci_predict_mutation rc=0 stale_pin_lines=0 added_unpinned_lines=727
RESULT ref_privacy_delta rc=0
RESULT merge_tree_origin_main rc=1 conflicts=tests/features.py,tests/features_frozen_budgets.json

## Notes

Note: mutation-ratchet: unchanged from r2 (`ratchet_refusal=1`, `total_cap_refusal`: `1003 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess`; `ratchet_base=4b559714ef6ed1d2aa1876036241ed89a947bfb3`). `dhw_charges.py:hold_steps RETURN_DEL 10e8abd9` (line 206, `store.limited`) is unpinned. `ci_predict --only mutation` emits `727` added unpinned keys as a warning (`mutation-autofix` pins killed sites in CI).
Note: prior-r2-notes: `coordinator.py:4490-4491` comment reflow, `dhw_charges.py:204` docstring drift (`"a combi store's"` vs `store.limited` at line 206), `emitter_evidence.py:293` unbounded load, and `mixing_valve.py:77` docstring drift were untouched in the r3 delta.
Note: scope-limits: r3 changed only `tests/mutation_ledger/killed_by/dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json`; `tests/typing_ruler.py --mypy`, `tests/structure.py`, `tests/guard_pins.py`, `tests/entities.py`, `tests/features*.py`, `tests/card.mjs`, `GATE_SCOPE=auto tests/run.sh`, and runtime probes were not re-run in this delta review.
