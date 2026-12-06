Fix review: merge dd646e6ca284219374b08615dde742eb1282248c

bus-nonce: 21c800104dece20d05bf6a9265fcfe78

## Scope

This is a later round over the reviewed head 3015b840ef. The packet scopes it `## Review scope: delta`. The first-parent delta is two `ci: merge main` merges and `8e42955d7d`, which merges `35d743ccd5`: the repair, plus `79f51041e9`'s structure re-record. Against each head's own merge base, the branch's own `custom_components/` diff is line-identical at 3015b840ef and at this head. The only differences in the branch's own changes are the added checks in `tests/features_surface.py`. The delta adds no production line, so nothing widens the scope.

## Previous verdict's block: resolved

The repair adds one driven check per reachable `manual_plan_<reason>` rule through `apply_manual_plan`. Each check asserts the key and the placeholder values against the call's own input. It also adds a `simulate_plan` no-prices check. I applied each previously surviving mutant by itself in a detached worktree at this head and ran `tests/features_surface.py` (`ev/drive.sh`, `ev/mutants.txt`). Each mutant now fails on the check for its own rule and value:

- `mp_overlap_next_start` (`manual_plan.py:158`): KILLED. The check got `next_start` `10:00` and wanted `11:00`.
- `mp_beyond_window_first_slot` (`manual_plan.py:345`): KILLED. The check got the first slot's start, not the out-of-window one.
- `mp_nonstr_value_blank` (`manual_plan.py:104`): KILLED. The check got `{'value': ''}` and wanted `'1030'`.
- `svc_no_prices_as_no_plan` (`services.py:483`): KILLED by "simulate_plan with a plan but no prices is refused as simulate_plan_no_prices". The check got `simulate_plan_no_plan`.
- Null control `null_comment`: SURVIVED, as a control should.

`slots_not_a_list` has no check, and it needs none. It fills no placeholder, and `services.py:307-308` validates `dhw_slots`/`space_slots` with `_MANUAL_SLOT_LIST` before `manual_plan` sees them, so the service cannot reach that rule with a non-list.

## Findings

none

## Evidence

- RESULT head: `dd646e6ca284219374b08615dde742eb1282248c` (`ev/HEAD.txt`). The live PR head read through REST matches.
- RESULT classify: `GREEN dd646e6ca284219374b08615dde742eb1282248c pending: none red: none`, rc 0 (`ev/classify.txt`). `tests / replay` is red in the packet digest but is not in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so no `## Red checks` answer is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main dd646e6ca2` rc=0 (`ev/merge-tree.txt`).
- RESULT unmutated head: `ALL 533 FEATURE CHECKS (surface) PASSED` (`ev/surface-head.txt`).
- RESULT kernels: `cloud-setup.sh --kernels ... tests/features_surface.py` read `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels-surface.txt`).
- RESULT fix reverted: with `custom_components/` at merge base f6ac703681 under this head's tests, `tests/features_surface.py` exits 1 with `ImportError: cannot import name 'WOOD_SLOT_ERRORS'` (`ev/fix-reverted-surface.txt`).
- RESULT vacuous_probe (proto/vacuous-probe), base f6ac703681: rule A 0, B 0, C 1 (`ev/vp.txt`).
  - The one C line is `coordinator.py:10959` (`return {"error": str(err), "rate_limited": False, **err.detail}`). The body measures that same line as `:10960`, and a main merge has since moved it up one line, so the probe cannot match it.
  - I re-ran the line revert at `:10959`. `tests/features_surface.py` failed on "simulate_plan refuses dhw_windows '25-99' as windows_invalid_hour ...", the check the body names, with `KeyError 'error_reason'` (`ev/line-revert-10959.txt`).
  - It is measured and killed, so it is not a mutation-vacuous block.
- RESULT figures at this head (`ev/figures-head.txt`):
  - `tests/structure.py` passes at `class_excess_loc 16989 <= 16989` and `module_excess_loc 21667 <= 21667`.
  - `m3_text.py`, `dead_placeholder.py`, `exc_translations.py` and `services_icons.py` print the body's figures.
  - `ledger.py` reads `true=1137`, `false=0`, `stale=0`. The body states `true=1135` at `bed802ccc5`, and the two extra rows arrive with the later main merges. `false_plus_stale=0` agrees.
  - The body says `module_excess_loc` is "unmoved by this delta". The three-dot diff against f6ac703681 shows `21670 -> 21667`, because main's table at that base reads 21670. Both moves are downward, and the ratchet passes. This is paperwork only.
- RESULT step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and the golden claim files are not in the three-dot diff against f6ac703681. They appear only in the two-dot delta, through the merges of main.
- RESULT D12: the delta adds no production line, so the matrix reviewed at 3015b840ef stands: hot water, secondary heat (wood) and quiet windows, each a check that passes at this head. No reachable row is missing.
