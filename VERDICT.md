Fix review: pass 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7 Batch P r4 clears options-clear-lost
bus-nonce: 32e80cc5297d67cd19fecc96158dcb01

Round: 4 (`r12-batch-p-r4`)
Head: `5a5f6dc28df219bb0f54747f84b64c0a28dbbda7`
Prior head: `54167a93f4977945ae89e250b489321e26cfee7f` (`origin/probe/rev-batch-p-r3-3718b9bd`)
Delta commits (first-parent):
- `b86e96c32b` fix(config_flow): preserve cleared conditional `_STORED` slot on refusal when switch stays off
- `b0bf23c92f` Merge commit `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` into `r12-batch-p-r4`
- `5a5f6dc28d` test(mutation): pin 3 killed `_store_emptied` sites in `tests/config_flow_steps.py`

## Verification summary

1. **`config_flow._store_emptied` switch-off refusal fix (`PASS`)**
   - `custom_components/heatpump_optimizer/config_flow.py` now computes:
     - `page_slots = {row.key for row in _OPTION_FIELDS if row.step == step and row.default is _STORED}`
     - `slots = {k: None if k in held else rendered.get(k) for k in page_slots & (held ^ shown_keys)}`
     - `cleared = {k: None for k in page_slots - held - shown_keys if rendered.get(k, False) is None and stored.get(k)}`
     - `return {**cleared, **slots, **emptied, **flat}`
   - When a conditional `_STORED` entity slot is absent from both `held` and `shown_keys`, it is kept as `None` iff `rendered` explicitly recorded `None` (using sentinel default `False`) and `stored.get(k)` is truthy. Unrelated untouched slots stay preserved.

2. **6 regression tests in `tests/config_flow_steps.py` (`PASS`)**
   - Added 3 switch-stays-off cleared tests and 3 untouched null-control tests covering `wood`, `hybrid`, and `room_source_a`.
   - `PYTHONPATH=tests:tests/hastub:custom_components python3 tests/config_flow_steps.py` exited 0 with `ALL 1337 checks PASSED` (up from 1331 in r3).
   - Full tail recorded in `evidence/config_flow_steps.txt`.

3. **3 pinned mutants (`PASS`)**
   - Verified all 3 ledger entries exist under `tests/mutation_ledger/killed_by/config_flow.py/` and match unique source lines (`old_count_in_src=1`):
     - `_store_emptied.BOOLOP.765a7802.json` (`tests/config_flow_steps.py`)
     - `_store_emptied.BOOLOP.f9430a10.json` (`tests/config_flow_steps.py`)
     - `_store_emptied.RETURN_DEL.795d4d40.json` (`tests/config_flow_steps.py`)
   - Recorded in `evidence/mutants.txt`.

4. **Clean `origin/main` merge & protected files (`PASS`)**
   - `git merge-tree --write-tree origin/main 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exited 0 (tree `dc06dfe835da50959afaca39727a8de9bce83fa2`).
   - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are unchanged against `origin/main`.
   - Recorded in `evidence/merge_and_delta.txt`.

RESULT verdict=pass
RESULT head=5a5f6dc28df219bb0f54747f84b64c0a28dbbda7
RESULT prior_head=54167a93f4977945ae89e250b489321e26cfee7f
RESULT nonce=32e80cc5297d67cd19fecc96158dcb01
RESULT blocking_findings=0
RESULT config_flow_steps=1337/1337
RESULT pinned_mutants=3/3
RESULT merge_tree_rc=0
