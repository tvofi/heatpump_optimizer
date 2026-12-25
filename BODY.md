The governance scanners did not cover the scope they name: a directory stayed out of the temp-path scan, two self-tests passed with the refusal removed, and mutant drivers left a mutant behind or reported success on a name that matched nothing. This is part p1 of two of R12-GOV-scan-coverage (design 93919064ff, sections 1 and 2): the instruments themselves. Part p2, the graders that run them (`fold_ledger.py`, `harness_headers.py`, `check_scopes.py`, `governance.yml`), follows so that no pull request is graded by a rule it brings in. Base: 99585f95dd, the tools-and-tests batch; R12-GOV-selftest-seat merges first and wires `mutant_guard.py --self-test`, so no step for it is added here.

- `tmp_paths.py`: `scope()` alone decides what `--check` reads, so `dev/audit/harnesses` is scanned. Closes #4598
- `tmp_paths.py`, `ref_privacy.py`: each self-test drives `--check` in a throwaway repository and pins its exit code. Closes #4615
- `mutant_guard.py`: one selector that exits 2 on a name that matches nothing, and `--check`, which refuses an unguarded in-place writer or an unselected driver under `dev/audit/harnesses` and `tools/audit/seat`. Every such driver is armed. #4635 and #4636 close with p2, which runs the rule in CI.
- Four audit detectors have an offline `--self-test` that drives their own detection code; `pulse_replay.py` moves out of the `detector` field. #4633 closes with p2.
- `bugclasses.json`: three statuses agree with their fields (#4560, closed by p2), the `N-staleness` command has the path it needs (D14-s2-81), and the `N-solve-recompute` sentence names the runs the check is in (D14-s2-06).
- Five class scripts and `prepare_baseline.sh --strip` refuse an unreadable file by name; it used to lower the count, which the ratchet reads as a pass.
- `dev/audit/rca/R11-RCA-CLASS-I2.md`: the class record owed for round 11. With it nothing holds #3761 open; the orchestrator closes it by hand, because the round-11 roster lists the issue without a fix and the preflight refuses a closing keyword.

What `--check` does not see: a shell harness, a writer with no `finally`, and a wrong path list handed to `arm`, since exemptions and arming are judged per file. An append is not counted as a write. Two finished wave records outside the corpus write tracked files; they are left as they are, like the rounds. A killed `r10_mandate_guard_mutants.py` restores its file, but the self-test it had started runs on to its own end.

## Head

fedb7f04fae3213cbeea0944badaad4ff467c5d8

## Approval

n/a: this change edits no policy file. The lint sees the policy files of the unmerged batch this branch is stacked on (99585f95dd); they are approved where that batch merges.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 99585f95...HEAD --mutant '<below> LINE_REVERT' --cmd 'python3 -I <file> --self-test'`:

```
PROOF tools/audit/seat/ref_privacy.py:1966 LINE_REVERT: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/tmp_paths.py:445 LINE_REVERT: killed by tools/audit/seat/tmp_paths.py, which the diff changed; green on the head and on an inert edit
```

By hand, each restored afterwards:

| mutation | red |
|---|---|
| the pathspec back in `tmp_paths.py` | the plant under `dev/audit/harnesses` |
| `return 0` at a refusing exit of `tmp_paths.py` or `ref_privacy.py` | the `--check` cases of that file |
| `check(); return 0` in `mutant_guard.py` | every refusing `--check` case |
| a corpus root, the call test, the helper step, the exemption test or a refusal removed from `mutant_guard.py` | the case planted for it |
| the selector's empty test removed | an unknown name exits 2 |
| the silent skip back in a class script | that script's `--broken` row in `class_ratchet.json` |
| the detection function of a detector gutted | its own `--self-test`, planted=0 |

Sweep of the whole diff, `python3 tools/audit/seat/mutant_run.py --diff 99585f95...HEAD --path <file> --cmd <that file's own check>`: every survivor is a line of a self-test or of a `--broken` control, except one equivalent. That is the insert position of the harness directory in `sys.path`, in the five drivers that have it, since `mutant_guard.py` exists only there. The arm and select lines of `r10_deeplink_mutants.py` and `r10_roster_sync_mutants.py` are killed only by `mutant_guard.py --check` and an unknown name, run by hand until p2 puts the check in CI. The `--broken` controls of I2 and N-instrument-locator match on the file name, so an unrelated failure that names the same file would also satisfy them.

## Null control

At 99585f95dd both self-tests stay green with their refusal exits set to `return 0`, an unknown mutant name gives `0 mutant(s), 0 not as required` and rc 0, and `timeout 20` on `r11_comments_ratchet_mutants.py` leaves `tests/comment_ratchet.py` modified. At the head: a wave record is not refused by `tmp_paths.py`; the same unguarded writer under `dev/audit/rounds/round9` is not refused by `--check`; a known name selects one mutant and no name selects all; every recorded class count is unchanged.

## Figures

- `python3 dev/audit/harnesses/mutant_guard.py --check`: 0 defects at the head. The same command at the commit that adds the rule, before any driver was armed: 35 defects, 20 unguarded writers and 15 unselected drivers, with 6 more writers exempt because they write only a temporary copy. 20 and 6 are the design's 26.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: 0 refused at the head. With `dev/audit/harnesses` read at the base: 13.
- `python3 -I tools/audit/seat/tmp_paths.py --self-test` and `python3 -I tools/audit/seat/ref_privacy.py --self-test`: 0 failed.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/ratchet.py --controls P2` (also I2, N-silent-zero, N-finally-return, N-instrument-locator): failed=0 each.
- `python3 -I tools/audit/fold_ledger.py check`: 0 violations.
- `python3 tests/structure.py`: ratchet passed.
- `python3 -I tools/ci/selftest_scope.py record --step ledger-mutation-harness` (and the other five steps that read a changed driver or `tmp_paths.py`): the four driver steps gain `mutant_guard.py`, the temp-path step gains `throwaway_git.py`, no file leaves. The rest of that diff is directory probes of a `git grep` without a pathspec.

The finders' harnesses, at 99585f95dd and at the head (D11-k1-5, D11-k3-20 and D14-k2-1 were read at 42ef05d1da; later commits only add checks around that code):

| finding | base | head |
|---|---|---|
| D11-k1-5, `G3_1.sh` (r12pre/find/D11-k1, sha1 e18b2983efb79b299f5509e32d5135a10e635888), `MODE=mutant` | both self-tests green | both red |
| D11-k3-20, a planted path in `dev/audit/harnesses` | not read | refused |
| D11-k3-24, `timeout 20` on the comments driver | tracked file left modified | restored, clean tree |
| D11-k3-25, `ZZ_NO_SUCH_MUTANT` | rc 0 | rc 2, named |
| D14-k2-1, `m1_ledger.py` (from the finding's record, sha1 d4d6dc597182fc097ec0a51fe8ae7f3ef12d5136) | open_with_detector=3 | 0 |

Each armed driver was run under `timeout 20`: `git status` was clean after every one. In that time a mutant was seen in the tree for 13 of them; longer runs saw one for two more. None was seen for `learner_freeze_mutants.py`, `start_counter_edges_mutants.py` and the fast-shards readers driver, so for these the clean tree does not prove the restore; the guard's own self-test does.

## Red checks

Both are red at the base 99585f95dd without this diff:

- `python3 tools/pr/ci_predict.py --self-test`, 1 failed: `N-finally-return` reads workflow scripts its `reads` field does not list.
- `python3 tools/audit/check_scopes.py --repo .`: D5 s8 holds 4510 units, the cap is 4500. It is not the s2 case with an agreed repair, so `scopes.json` is untouched.

## Forward-carry

- dev/audit/config/class_ratchet.json: the `reads` field of `N-finally-return` above is for the batch that taught the script to read JavaScript. Carry: dismissed: sent to the orchestrator for the tools-and-tests batch, because the carry audit still reads the round-11 roster
- dev/audit/harnesses/r10_hotfix_train_policy_mandate_mutants.py: with no name given, 1 of its 8 mutants is not as required, at the base and at the head. Carry: dismissed: sent to R12-GOV-selftest-seat through the orchestrator, because the carry audit still reads the round-11 roster
- tools/audit/prepare_baseline.sh: no CI step runs its `--strip-self-test`. Carry: dismissed: sent to R12-GOV-selftest-seat through the orchestrator, because the carry audit still reads the round-11 roster

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
