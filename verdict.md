Fix review: merge 3cbd0c234c45e6f795f9429bdac287ff23949f79

bus-nonce: 7c5f23910b896c05c1fdcc4b81083b09

## Findings

none

## Evidence

- Round 3. The scope is the delta over the reviewed head e8d95bd0091e1dfac12be607a0abae77deaabf56. The head 3cbd0c234c45e6f795f9429bdac287ff23949f79 matches the PR's live head (REST `pulls/4118`, `ev/pr.txt`). It is one merge of origin/main 004cfc9296 into 98c9edb0eb, with one conflict in `tests/features_surface.py`.
- The PR's own diff is unchanged apart from that conflict. `git diff <merge-base>...<head>` at e8d95bd0 and at 3cbd0c234c45e6f795f9429bdac287ff23949f79 differ only in hunk offsets and blob ids, plus the resolution in `tests/features_surface.py` (`ev/interdiff.txt`). The resolution keeps this PR's two sections ("apply_schedule on an install with no hot water", "set_thermal_parameters on an install with no hot water") before main's new "R11-SEAM-product-text" section, and keeps a single `sys.exit(R.close(...))` at the end. No production line changes.
- Widening check (fix-review.md step 12). Main's merge rewrote the `dhw_windows` validation in `handle_apply_schedule` and `handle_set_thermal_params` (services.py) into shared refusal helpers. Calls are still validated before `_hot_water_kept` filters them, so "validated as sent" holds. The PR's matrix and main's refusal checks pass together: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 570 FEATURE CHECKS (surface) PASSED` and `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels_surface.log`).
- Fix reverted: with services.py restored to the merge base, `tests/features_surface.py` exits 1. Every absent-hot-water apply_schedule and set_thermal_parameters row fails, and so does the two-entry row (`ev/fix_reverted_surface.log`).
- Vacuous probe at the head against the merge base: `VACUOUS-PROBE: FAIL ... rule A 0, B 0, C 1`. The one line is services.py:1262 LINE_REVERT (`updated[entry.entry_id] = own` -> `dict(updates)`) (`ev/vacuous_probe.txt`). This is the same revert the body measures at :1264; the merge moved the line, so the body's figure did not match. I re-measured it at this head with `mutant_run.py --probe --mutant 'custom_components/heatpump_optimizer/services.py:1262 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`, which prints `PROOF ...:1262 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`ev/mutant_1262.txt`). The mutant is killed, so this is not a mutation-vacuous block.
- Note: stale-figure: the body's services.py line numbers (1260/1264/1266/1293/1295) are 2 above the head's lines after the merge (1258/1262/1264/1291/1293). The ledger pins are anchored by function and hash, so they are unaffected.
- `tests/features.py` was not re-run to completion locally: it hit this seat's 235 s per-call cap (`ev/features_head.log`). CI's `tests / fast` shards ran it green at this head.
- CI: `merge_train.py classify 3cbd0c234c45e6f795f9429bdac287ff23949f79 --pr 4118` prints `GREEN 3cbd0c234c45e6f795f9429bdac287ff23949f79 pending: none red: none`, rc 0 (`ev/classify.txt`). The packet's `head-ready` refusal came from GraphQL being unavailable in this session; classify read the checks over REST.
- `git merge-tree --write-tree origin/main 3cbd0c234c45e6f795f9429bdac287ff23949f79` exits 0 (`ev/merge_tree.txt`).
- D12 matrix (owner order): the delta touches no production line, and the DHW-axis rows from rounds 1–2 run green at this head under every kernel (above).
