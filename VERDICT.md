Fix review: blocked 58c20e89d3a6e3977105df097120fab3e88efa63 metric-gamed: features_freeze copy rule: 22 of the previous round's 50 refusals cleared by renaming identical, unused copies of features.py's _dsp_*/_DSP_*/_spread_prices bindings to _sf_*; deleting them is the payment

bus-nonce: b2defe220ebd887986a8984998712647

## Block

Round 3: a delta review over the reviewed head `6c4a0c703bdce78f7d121c1e11b3b1c91a749a5b`. The delta (`372985a3f0`, `58c20e89d3`) touches only `tests/features_surface.py` and `tests/closures.json`. No production delta, so the scope does not widen.

The previous verdict blocked on 50 `features_freeze.py --check` `copy:` refusals in `tests/features_surface.py`. Its repair said: import each binding from `tests/plants.py` and delete the local copy, keeping a copy under its own name only where its text differs on purpose. The delta clears the refusals in two different ways:

- **Earned: 28 refusals.** The `_CP_*`/`_cp_*`, `_FB_*`/`_fb_*`/`_FbCoord` and `_MR_*`/`_mr_*` copies are now imported from `tests/plants.py`. Every one of the 28 imported names is AST-identical to the local copy it replaces. Each free name in those definitions (`_CpEntry`, `FakeHass`, `with_config`, `_cp_cmod`, `_PA_AUTO`, `_pa_entry`, `EntryConfig`, `_fb_pa`, `_mr_dr` and the rest) binds the same object in `plants.py` as it did locally. `plants.py` has no import-time side effects. I found no defect here.
- **Not earned: 22 refusals.** The `_dsp_*`/`_DSP_*` block and `_spread_prices` were renamed to `_sf_dsp_*`/`_SF_DSP_*`/`_sf_spread_prices`. All 29 renamed bindings are AST-identical to the `tests/features.py` bindings they copy (ev/sf_renames_vs_features.txt). This is the case the previous repair ruled out, because the text does not differ on purpose. No check uses them, either:
  - I deleted every `_sf_`/`_SF_` binding (head lines 682-684 and 701-847). `tests/features_surface.py` still prints `ALL 125 FEATURE CHECKS (surface) PASSED`, and `features_freeze.py --check` prints `HOLDS (0 refusal(s))` (ev/features_surface_dsp_block_deleted.out).
  - The block that remains is about 150 lines of dead fixture. At import it runs a full `optimize`, and it monkeypatches `optimizer._dhw_build`, `_relaxed_plans`, `_multi_start_minimize` and `_commit_runs` for the rest of the script.
- **Step 14: removing the mechanism undoes the movement.** The diff names renaming as its mechanism. Undo the rename and the 22 refusals return (the reviewed head's list is in ev/freeze_reviewed_head_copies.txt). I also planted the same move at the head with nothing improved: I appended `_SF_CP_T0` and `_sf_cp_cfg`, renamed copies of `plants.py`'s `_CP_T0` and `_cp_cfg`. That drew no `copy:` refusal, while appending `_CP_T0` under its own name drew one. The copy rule matches by name only, and the diff's change has exactly that shape.

Repair: delete the unused `_sf_dsp_*`/`_SF_DSP_*`/`_sf_spread_prices` block, together with any `_Dsp*`/`_dsp_dl`/`_dsp_pa` import that is left unused. Then re-run `features_freeze.py --check`, `tests/features_surface.py` and `tests/entities.py`, and re-measure `tests/closures.json`'s `seconds` for `tests/features_surface.py`. A binding a check really needs is imported from `tests/plants.py`, moved there if only `tests/features.py` holds it.

## Findings

- Instrument: `dev/audit/harnesses/features_freeze.py`'s copy rule matches copies by binding name. An AST-identical rebinding under a new name passes it. Control: the plant above, where `_SF_CP_T0` and `_sf_cp_cfg` draw no refusal and `_CP_T0` draws one. Precondition for whoever owns the freeze: a content-keyed copy rule must show both the renamed plant refused and a deliberately differing copy passing. Carry: dismissed: this PR's repair removes the only instance; the instrument change belongs to the freeze's owner, and this verdict hands it to the orchestrator, who routes it
- Note: figure-stale: the body's `## Figures` says `ALL 101 FEATURE CHECKS (surface) PASSED` at this head, but I measured `ALL 125 FEATURE CHECKS (surface) PASSED` at both `6c4a0c70` and `58c20e89`. Carry: dismissed: paperwork, corrected in the body by the fixer at the next head
- Note: carry-misrouted (carried over from the previous verdict, still unresolved): body item 45aacf7d still says the `_sw_*` plant is "held in roster R11-SEAM-learners at handoff/audit-r11-roster f33b9bd46e". The previous verdict found it held there as R11-ARBITER-PLANT's carry 2, so the dismissal should name R11-ARBITER-PLANT. Carry: dismissed: paperwork, the fixer corrects the dismissal text in the body

## Evidence

- Head measured: `58c20e89d3a6e3977105df097120fab3e88efa63` (ev/HEAD.txt). `review_carry.py 6c4a0c70 58c20e89` printed `FRESH-REVIEW`, so this is the delta round.
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- `features_freeze.py --check`: `REFUSED (50 refusal(s))` at `6c4a0c70` and `HOLDS (0 refusal(s))` at `58c20e89`.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 125 FEATURE CHECKS (surface) PASSED` at both ends, in 16.5 s wall time locally.
- `git merge-tree --write-tree origin/main 58c20e89` (origin/main `37004716ad`): exit 0, `LEDGER-MERGE: resolved tests/closures.json`, so there is no conflict (ev/merge_tree.*).
- `VERSION`, the manifest version and `RELEASE_NOTES.md`: untouched three-dot.
- `tests/closures.json` delta: `tests/plants.py` was added to `tests/features_surface.py`'s closure, which is correct for the new import. The `seconds` value moves 13.1 -> 35.0; I did not re-derive the recording, and CI's `tests / closures` grades it.
- CI: `merge_train.py classify ... --pr 3933` printed `WAIT 58c20e89d3a6e3977105df097120fab3e88efa63 pending: gate red: none` on four runs from 14:13 to 14:16 UTC (ev/classify.log). I stopped polling there because the block rests on code and the measurements above, not on CI. The review packet's refusal `introduced-red: unreadable: ... instrument-self-tests ... in_progress` came from checks still running when the packet was rendered.
- No owed red is answered here: no required check had concluded red when I read them.
