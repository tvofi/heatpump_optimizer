Fix review: blocked a7cb46718445811653e2df7201429b69b8e66339 ci-red-inherited: instrument-self-tests steps 25 and 57 red at this head and at its merge base 44bcd60824, green at main d30c3c1c4c; merge origin/main, the code delta passes

bus-nonce: 409bbd99c72f955010f0e8b7a5b857e6

## Block

- `merge_train.py classify a7cb46718445811653e2df7201429b69b8e66339 --pr 4218` exits 1: `RED ... introduced: 2`. Its INTRODUCED steps are `governance / instrument-self-tests` step 25 (`dev/audit/harnesses/owner_only_channel.py`, `FAIL SCOPES null ... RESULT arms=48 failed=1`) and step 57 (`tools/audit/check_scopes.py --self-test`, `SELF-TEST FAILED`). The two job runs at this head (148881142098 and 148886699211) and the run at the reviewed head 69dce95ccd (148827792856) all fail these steps. A head that is still red takes no merge verdict (C8), so I am returning blocked. I attach no code finding to it.
- These reds are not this PR's. I reproduced both locally (`ev/ist_local.txt`). Both fail the same way at the merge base 44bcd608243a2333aecde2f6be61460c67f2bc58, and both pass at the current origin/main d30c3c1c4c02b9b1fd23f88ea2d16907d6d38cfb (`RESULT arms=48 failed=0`; `SELF-TEST passed (every perturbed scope refused)`). The delta touches neither instrument nor `dev/audit/config/`.
- Remedy: merge origin/main into the branch. `git merge-tree --write-tree origin/main a7cb467184` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`). That merge leaves the PR's own diff unchanged, so the review of the delta below stands. Only the live checks at the new head remain to be read: a red never carries, so a carry needs them green.

## Findings

- Residual: `tests/entities.py`'s new `_PYC_SEAT` wiring check passes for a `verify_eight.py` worker that opens `mt.source_swapped(...)` with `pass` as its body and runs `tests/features.py` after the `with` exits. In that case the mutant is restored before the run, and every site reads SURVIVES (mutant V5b, `ev/mutants.txt`). The check pins the context and the absence of a bare write, not that the run happens inside the context. The reviewed `drive` check (`_PYC_WIRING`) has the same shape. This is a wiring-shape survivor of the instrument check, not of the bytecode mechanism the PR fixes, and the fix-line mutants (V1 to V4) are killed. Carry: dismissed: a hand-built shape no edit of this code plausibly produces; the mechanism's own mutants are killed
- Out of scope: `verify_eight.py`'s `DEFAULT_TARGETS` (round-4 line numbers) no longer match `early_cutoff.py`'s inventory at this head. A bare run, and one given `201 GUARD_OFF`, prints `no matching inventory sites` and rc 2 (`ev/verify_eight_run.txt`, first run). The cause predates this PR and sits outside the delta. Carry: dismissed: pre-existing, and the tool refuses by name and drives any explicit 'LINE KIND' site, as the run below shows

## Evidence

- Head reviewed: a7cb46718445811653e2df7201429b69b8e66339 (`ev/HEAD.txt`). The live PR head (REST `pulls/4218`) equals it. Round 2: a delta review over 69dce95ccd5a17a235f34540ba74b48666cd1e88 (fix-review.md step 12). `dev/governance/roles/` on main is unchanged since the merge base.
- The previous block, `class-open: tools/audit/seat/verify_eight.py`, is resolved. The worker's bare `ec.write_text` and its `git checkout -- EC` restore are replaced by `with mt.source_swapped(ec, ...)` around the `tests/features.py` run. That context drops `early_cutoff`'s `.pyc` at the mutant write and again at the restore of the text it read (`tests/mutation_table.py:2401-2425`, a `contextlib.contextmanager`). The restore writes the text read just before the swap, which is the baseline the prior `checkout` restored.
- Mutation proof (`ev/mutants.txt`): my driver execs the head's own `_pyc_wiring` and `_pyc_fns` source from `tests/entities.py` against planted variants of `verify_eight.py`.
  - Null (head): `seat=[(True, [])]`, so the check passes.
  - V1 (file reverted to 69dce95ccd): `[(False, ['ec.write_text'])]`, killed.
  - V2 (bare write added before the `with`): `[(True, ['ec.write_text'])]`, killed.
  - V3 (`contextlib.nullcontext` in place of `source_swapped`): `[(False, [])]`, killed.
  - V4 (`worker` renamed): `[]`, killed; the empty list is not read as a pass.
  - V5b: survives (see Findings).
  - With the fix reverted (V1), the pinned check fails.
- Full `tests/entities.py` at head in a worktree: `ALL 2934 ENTITY CHECKS PASSED`, rc 0, 15m15s (`ev/entities_null.time`). Line 3055 is the extended check, `ok`.
- End-to-end run of the changed tool at head: `verify_eight.py HEAD "128 RETURN_DEL"` gave `total 1 killed 1 survivors 0` (`ev/verify_eight_run.txt`). The mutant ran inside `source_swapped`, and `tests/features.py` killed it with 3 new FAILs.
- `tests/closures.json` delta: `tools/audit/seat/verify_eight.py` is added to `inert_reads/tests/entities.py`. That is earned, because entities now reads the file.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- No `custom_components/**` or `www/**` in the delta, so no D12 axis is reached and the review does not widen. `VERSION`, the manifest, the notes heading and the claim files are untouched by the delta.
- CI at head: `classify` RED (`ev/classify.log`), introduced 2, as stated under the Block. `owed-reds` lists `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`. `gate` (an early run) and `tests / nightly-status` are red, and neither is in that set. Main's own instrument-self-tests run at d30c3c1c4c (148885254350) was still in progress when I read it. The local runs above stand in for it.
- The finder's harness was not re-run, as in round 1: the committed entities check is the fixer's instrument, as the body discloses.
