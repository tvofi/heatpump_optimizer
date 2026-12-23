Fix review: blocked e7631e9abd6111489b7ffb28b6cbf780dff93cce class-open: class_ratchet_select returns no class for dev/audit/config/class_ratchet.json and misses N-staleness for tests/hastub/**; the arm also runs on the default predict call

bus-nonce: a36794a3648e2417448b98d884f61f27

First verdict found for this PR (`git ls-remote` shows no earlier `probe/rev-4830-*`). Reviewed from a detached worktree at the head. No finder's harness exists for this group (no roster entry, no issue), so the probes below are the reviewer's own.

## Block

1. **Selection has two unguarded inputs, each a green prediction over a red gate.** `class_ratchet_select` (`tools/pr/ci_predict.py`) reads the enumerators' source scopes. It does not read the file that holds the recorded counts, nor the stub package one enumerator imports.
   - `dev/audit/config/class_ratchet.json`: a commit changing only `N-finally-return` `count` from 1 to 0 gives `ci_predict.py --base HEAD~1 --only class-ratchet` rc 0, "no ... red predicted". `tests/class_ratchet.py N-finally-return` on the same tree gives rc 1, `seams=1 above its recorded 0`. This is the edit the arm's own DROP note asks for, so a wrong re-record passes unseen. (`ev/cfgonly_predict.log`, `ev/cfgonly_gate.log`)
   - `tests/hastub/**`: `N-staleness` imports it (15 modules, `ev/pyc_reads.log`), but its `CLASS_READS` entry is `("pkg_py",)`. A commit breaking only `tests/hastub/homeassistant/util/dt.py` is predicted rc 0, while `tests/class_ratchet.py N-staleness` gives rc 1, `printed no flagged= line`. (`ev/hastubonly.log`)
   - Repair: select the changed entries (or every class) when the config is in the diff, add the stub prefix to `N-staleness`, and pin both with a select check.
2. **The arm breaks the default-call contract stated beside it.** The comment above `GATED_ARMS` says arms that run a gate's programs run "never on a default call, so body_push.sh's seconds-budget run leaves them to prepr". `class-ratchet` runs up to 14 enumerators and is not in `GATED_ARMS`; the self-test pins that. `body_push.sh` makes exactly that default call.
   - Cost: with a one-comment edit to `coordinator.py`, the default call takes 5 s with the base predictor and 55 s with this head's, on a 4-core host. (`ev/default_call_cost.log`)
   - False refusal: under a `python3` without `voluptuous`, the same harmless edit gives rc 1, `N-staleness: enumerator printed no flagged= line`. `body_push.sh` refuses the push on that rc. The PR met this in its own CI and removed the config from the `prepr.sh` fixture; the arm still behaves this way. (`ev/novoluptuous.log`)
   - Repair: gate the arm (prepr 6d passes `--record-self-tests`, so it still runs before a handoff), or keep it on the default path with the budget comment corrected, a stated bound, and a missing dependency reported as unavailable instead of as a new seam.
3. **Unpinned behaviour in the added lines.** Of 28 targeted mutants, 17 are killed and 11 survive (`ev/mutants.log`, `mut.py` in `ev/`). The `ci_predict.py` mutants ran against `class_ratchet_self_test`, the `review_packet.py` ones against its full `--self-test`. Eight survivors change behaviour the PR relies on:
   - C5: the seam-count mismatch refusal can be deleted.
   - C9: a timed-out enumerator can report `open=0 seams=0` and pass.
   - C11, C12, C13: `N-swallowed-failure`'s round read, its `tools/audit/enumerate.py` read, and the top-level-only bound of `pkg_py`.
   - R7, R8: `gather()` can put an empty class-ratchet summary, or an empty digest, in every rendered packet. The check only greps the source for the two calls, so the feature's output is unpinned.
   - C6: the missing-enumerator branch can be deleted. The missing file still refuses as silent, so only the message changes.

   The other three, R11, R12 and R14, are the redundant final byte cap, the budget `break` and the `__init__.py` exclusion. A pin or a stated equivalence answers them.

## Findings

- `N-swallowed-failure` reads 54 on this tree against a recorded 56, so every diff that selects it prints a DROP note. The slack predates this PR and lets two new seams in unseen. Carry: dismissed: pre-existing on main and printed by this PR's own advisory; the next re-record of class_ratchet.json closes it

## Evidence

- RESULT merge with main: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict.
- RESULT CI: unread. `merge_train.py classify` exited 2 on every attempt, `REFUSE ci: the check runs at e7631e9abd61 could not be read` (API rate limit), and `review_packet.py render --pr` was UNAVAILABLE for the same reason. No CI state is claimed here, and the review used no rendered packet.
- RESULT body mutants: `review_packet.py:871 CONST_SWAP` and `:856 RETURN_DEL` both re-run as PROOF. `predict()` diff_all->changed and `got>rec+1` are killed, as is the dead drop branch. The body's `ci_predict.py:1627 LINE_REVERT` is drawn at line 1635 at this head.
- RESULT positive and null controls: both self-tests' plants, nulls, drop and archive controls pass; removing the arm, the handoff refusal or the archive path fails them.
- RESULT read sets: each of the 14 enumerators was run under an audit hook. The only file read and not selected is the `tests/hastub` set in Block 1. Worktree and `git archive` counts agree for all 14. The hook sees file opens, not directory listings. (`ev/readset_archive_probe.log`)
- RESULT figures re-derived: `review_packet.py --self-test` 161 checks, 0 failed; `ci_predict.py --self-test` 0 failed; `roster_lib.py --self-test` 135, 0 failed; `selftest_wiring.py --check` 0 index gaps; `ref_privacy.py --check` 0 refused; `structure.py` PASSED; `ci_predict.py --base origin/main` rc 0; `tests/class_ratchet.py` failed=0; archscore `d7de0b05fb22..e7631e9abd61` dS +0.0000 NULL.
- Not re-derived: `prepr.sh --self-test` (the body's 608 passed). The reviewer stopped the run after about six minutes, at 83 lines with 0 FAIL lines, because it could not change this verdict. (`ev/prepr_selftest_partial.log`)
- Not re-derived: the body's macOS results, and its archscore run over `a8912b46825f..58336d48e50b` (re-run over this head's own range instead).
- `VERSION`, the release notes, `custom_components/`, `tests/` and the claim files are untouched by the diff, so no drift, D12 or visual check applies.
