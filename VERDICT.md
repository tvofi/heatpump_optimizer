Fix review: merge db44b7f9c80eab3c0c1c93b4de55362137fad541

bus-nonce: 63774b4017a1747ef0358c0e438b1054
pending-ci: gate

Note: stale-figure: the body's "The stable arm passes" holds only for `contract:probes_agree`. At this head, `tests / nightly-ha (stable)` fails `a5:pages_ok` (`raised=['grid:InvalidData']`) and `run:exit_status`, while its probe compare prints `ALL 22 probe comparisons PASSED` (`ev/nightly_stable_tail.txt`). The same a5 line is red on main's own Nightly 46208530028, so this test-only diff did not introduce it, and `nightly-ha` is not in the owed-reds set. Carry: dismissed: evidence, not a finding; the a5 defect is the Findings bullet below

## Findings

- Follow-up: `a5:pages_ok` is red on main's Nightly `nightly-ha (stable)`. The options flow's `grid` page raises `InvalidData` under the current Home Assistant image (main run 46208530028; this PR's stable arm, job 141407364461). Issue search returns no open issue naming `pages_ok` or `grid:InvalidData`; the closed #1151 is a different page. It is outside this PR's diff (`tests/ha_contract.py` only), so it is owed to the round's cleanup group, which already holds the Nightly carries. Control: `tests/nightly_ha.py --image` stable, check `a5:pages_ok`; re-measure at that group's merge base. Carry: R11-CLOSEOUT-CLEANUP
- Residual: mutant M8 survives: `_excuse_since` ignores the probe half of the `(probe, member)` key (`if name != probe or member` changed to `if member`). This is behaviour-equivalent on the current record: no emitted probe other than the two recorded ones carries a member named `TEMPERATURE_DELTA` or `temperature_delta` (`ev/null_control.txt` run). A future same-named member on another probe would be excused unseen. Carry: dismissed: equivalent at this head, with no second probe sharing a recorded name; a test owed only when a STUB_SINCE entry adds one
- Residual: mutant M11 survives: dropping `continue` after the stale-record failure also deletes the member. The run fails either way, on the stale check, and the subset compare passes because the member is present upstream. Carry: dismissed: equivalent mutant, the verdict is unchanged

## Evidence

- Round: first (review scope full; no earlier verdict on this PR). The role contracts are current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Head reviewed: db44b7f9c80eab3c0c1c93b4de55362137fad541 (`ev/HEAD.txt`). The body's head line matches it. Commit chain: b376e6b98b (the code), c7ba778397 (a clean merge of main 456613c0cf), db44b7f9c8 (the delivery row only).
- Merges with main: `git merge-tree --write-tree origin/main db44b7f9` returned rc 0, tree 6f5182b4ac, no conflict.
- Diff: `tests/ha_contract.py` and `dev/programme/delivery/3967.md` only. `VERSION`, the manifest version, `RELEASE_NOTES.md`, both claim files, every `*_budgets.json` and `tests/closures.json` are untouched.
- RESULT figures re-derived at the head, from a detached worktree:
  - `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` prints `ALL 107 contracts PASSED`, with all 8 checks of the new STUB_SINCE section ok (`ev/ha_contract_head.txt`).
  - `closure.py select --files tests/ha_contract.py` prints `MODE: SCOPED -- 3 script(s) run, 32 scoped out`.
  - `tests/doc_claims.py` prints `ALL 445 checks PASSED`.
  - `tests/structure.py` returns rc 0 with `STRUCTURE RATCHET PASSED` (`ev/cheap_checks.txt`).
  - `tests/entities.py` was not re-run; it is CI's.
- Mutation proof (step 1), re-run by my own driver (`ev/mutants.txt`):
  - All six of the body's mutants were killed, each by the check the body names: M1 (`>=` to `>`), M2 (`del` to `pass`), M3 (`not version` dropped), M4 (stale check forced to pass), M5 (`_compare` skips the excusal), M6 (`version` dropped from `_run_probes`).
  - Three more mutants of mine were killed:
    - M7, the stale branch never taken.
    - M9, `_release` reading only the year.
    - M10, the excusal also applied to `equal` probes, which crashes the run.
  - Two survived, both listed under Findings: M8 (probe key ignored) and M11 (no `continue` after a stale record).
- Null control (step 3), my own build, not the finder's. No real Home Assistant package was available here, so I re-derived the floor shape from this head's emitted stub report with the two members removed (`ev/null_control.txt`):
  - At `version` 2025.2.0, origin/main's `ha_contract.py --compare` prints `2 of 22 probe comparisons FAILED`. Those are the nightly's two `contract:probes_agree` lines from the body, verbatim. This head prints `ALL 22 probe comparisons PASSED`.
  - At `version` 2025.11.0 with the members still absent, both main and this head fail 2 of 22: past the release nothing is excused.
  - At the floor with the members present (a stale record), this head fails 2 of 24 with the stale-record lines; main passes.
  - The body's comparison against real Home Assistant 2026.9.3 was not re-run: no package here. The 2025.11.0 synthetic arm covers the same decision.
- Finder's harness (step 2): the finder is Nightly `nightly-ha (2025.2.0)` `contract:probes_agree`. It needs the 2025.2.0 image, which this seat cannot run. Because the diff touches `tests/ha_contract.py`, `closure-scope` turns `nightly_ha=true` for this pull request (`tests.yml`), so the floor arm runs end-to-end on the PR. That check is not in the owed-reds set. Its state at this head is recorded below.
- Class (step 6): the enumerator is the floor compare itself. At origin/main on the floor shape it returns exactly the two seams in `STUB_SINCE`, and no other emitted probe carries a member under either recorded name. The class is closed at two seams.
- Release parsing (`_release`): `2025.11.0b3` reads as (2025, 11, 0), at the release. A `.devN` suffix stops at the first part with no leading digits. Both are acceptable.
- Step 14: no budget, ledger, closure or claim number moves. Step 16 does not apply: there is no actuator path.
- Root cause: the body answers the nightly red. The cheaper detector is the synthetic floor arm `_check_since_records`, which runs in `tests/run.sh` (line 636). It is shown detecting: at origin/main's `_compare` it fails, per the body and my M5.
- Carry (step 10): the body states `Forward-carry: none` and `Friction: none`. `carry_audit` at the head finds 0 items.
- CI at this head: `merge_train.py classify` printed `WAIT db44b7f9… pending: gate red: none` for every poll from 16:03 to 16:32 UTC (`ev/classify_polls.txt`); the poller was stopped at its limit. At the last read, `tests / fast (3.14, 1/3)` and `(2/3)`, `tests / closures`, `tests / coverage` and `tests / nightly-ha (2025.2.0)` were still in progress (`ev/check_runs.txt`). Every completed owed check is success, `tests / mutation` included. The red `gate` contexts are the aggregate waiting on those jobs.
- `tests / nightly-ha (2025.2.0)`, the finder's end-to-end arm, had not completed when this verdict was written. Its floor compare is covered by my synthetic re-derivation above, not by that run.

## Red checks

- `tests / nightly-ha (stable)` and `tests / nightly-status` are red at this head. Neither is in the `merge_train.py owed-reds` set, so neither is owed an answer here. The stable red is the pre-existing a5 line carried above.
