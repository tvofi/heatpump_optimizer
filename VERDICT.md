Fix review: merge fb58dfd2a19a87c8cb2edfe32aeb9869031630c5

bus-nonce: ddc443d47f93ca1324d3665a0ac02604

Round: first (no earlier verdict). Full review, against merge base 99d5cea938fce3eb7836ee9f6c272274def7d642. The live head was re-read before this verdict and is still fb58dfd2a19a87c8cb2edfe32aeb9869031630c5.

## Notes

- Note: root-cause-unanswered: `tests / coverage-ratchet` (owed set) is red at this head, and the body's `## Red checks` says `none`. That missing answer is the only reason `pr-contract / pr-contract` is red (policy_lint: "check `tests / coverage-ratchet` is red and `## Red checks` does not name it"), and `gate` is red because of those two. The ratchet's own log ends `Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` was cancelled on the starved runners. That is an infrastructure red, not a code red. The body needs one `## Red checks` line naming it; this is paperwork and not a block (C5). Carry: dismissed: answered by a body edit at merge, per card C5; nothing for a later stage

## Findings

none

## Evidence

- RESULT mutation: I applied the mutants by hand and ran the PR's 18 `_r11ul_` checks, cut from `tests/entities.py` at the head (lines 1-147 plus 17603-17873; `ev/slice_r11ul.py`, driver `ev/mutant_driver.py`, output `ev/mutants.txt`). Every mutant was restored afterwards.
  - Fix reverted (the tuple lambda put back): 3 FAIL, both scenario-savings unload cycles (`TypeError`) and the class barrier. This matches the body.
  - CALL_DEL 713 `bucket.pop`: 3 FAIL.
  - CALL_DEL 714 `_BACKFILL_TASKS.pop`: 1 FAIL (direct backfill-key check).
  - CALL_DEL 716 `on_unload(_drop)`: 5 FAIL.
  - `_drop` made to `return True`: 3 FAIL (the two cycles, plus the barrier's "returns a value").
  - Harness reverted to base, with the fix also reverted: both unload cycles PASS, which reproduces the blind harness the RCA names. The harness-fidelity check FAILs, so the harness change is pinned.
  - Harness without the `FAILED_UNLOAD` assignment: 1 FAIL (fidelity).
  - `@callback` deleted: 0 FAIL. This mutant is equivalent: HA's `_async_process_on_unload` calls the callback the same way with or without the decorator, and `mutant_run` does not draw it.
  - `lambda: _drop()`: 0 FAIL. This is the compliant form the census admits, as designed.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/_slice_r11ul.py`: ran on SkylakeX, Haswell, Sandybridge and Nehalem; red on none (`ev/kernels.txt`).
- RESULT null control (re-taken independently against upstream HA 2026.12.2 `/opt/hpo/venv-ha`, real `ConfigEntry._async_process_on_unload`, `ev/probe_ha.py`, `ev/upstream_null_control.txt`). Each probe registered one earlier callback before the probe's own:
  - tuple return: `TypeError: a coroutine was expected, got (None, None)`, and the earlier callback did not run.
  - None return: ok, and the earlier callback ran.
  - coroutine return: ok, and the earlier callback ran.
  This matches the body. Upstream's `if job := ...(): self.async_create_task(...)` leads to `create_eager_task`, which builds `Task(coro, eager_start=True)`; the new harness `_process_on_unload` reproduces that exactly. Dropping `ensure_future` for awaitable non-coroutines matches upstream, which also raises on those.
- RESULT class enumeration: I independently ran a scout grep for `async_on_unload(` and a bare `on_unload(` in the package. It found 12 sites (8 + 4), which equals the body's census figure, and no `.py` file below the package root, so the census's `glob("*.py")` loses nothing. `coordinator.py:7620` passes `self.entry.async_on_unload` to `early_cutoff.arm`, which the census's precondition B covers. The neighbouring registry is `Entity.async_on_remove` (one site, `sensor.py:987`). HA's `_call_on_remove_callbacks` runs `self._on_remove.pop()()` and discards the return, so that registry cannot raise this class. The class is closed with the 12 sites.
- RESULT D12: the change reaches only the scenario-savings on/off axis. Both rows are tested: on (Part 1 cycles and Part 4 direct checks) and off (Part 4 control, 0 registrations). It reaches no hardware axis.
- RESULT claims/version: `git diff --stat 99d5cea938...fb58dfd2 -- VERSION RELEASE_NOTES.md manifest.json tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` is empty. No solver or plan path moved, so there was no golden drift to compare.
- RESULT merge: `git merge-tree --write-tree origin/main fb58dfd2...` rc=0, no conflict (`ev/merge_tree.txt`).
- RESULT role contract: `git diff 99d5cea938...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- RESULT CI: `merge_train.py classify fb58dfd2... --pr 4338` prints `RED fb58dfd2a19a87c8cb2edfe32aeb9869031630c5 pending: none red: gate` (`ev/classify.txt`). The causes of that red are in the Note above.
  - Per the brief (owner remedy 2026-12-16), the cloud CI ref `ciproxy/4338-fb58dfd2` stands in for the GitHub gate. It reads `VERDICT: PASS` at head=fb58dfd2a19a87c8cb2edfe32aeb9869031630c5, with `run.sh rc=0 MODE: SCOPED -- 35 script(s) run`, selftests rc=0 and structure rc=0 (`ev/ciproxy_RESULT.md`).
  - The GitHub runs of `tests / fast` (4 shards), `tests / mutation`, `tests / typing`, `tests / closures`, `hassfest` and `arch-score` are all success at this head.
- Figures: I re-derived the 12 registration sites, the 3 fail lines of the reverted fix, and the base-violation count of 1 (the lambda flagged by the barrier). I did not re-run the full `entities.py` count (`ALL 3153 ENTITY CHECKS PASSED`, 1120 s); per step 11 I cite CI and ciproxy for it.
- No finder's harness is named: this is a live-release hotfix with no audit finding. The committed reproduction is the `_r11ul_` block in `tests/entities.py`.
