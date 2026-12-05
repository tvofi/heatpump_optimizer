R11-RELAY-UPDATE-CONFLICT: part 2 of the approved design of R11-CARRY-RELAY-P12 (`design/r11-carry-relay-p12` cbadbd983a, approved by design-verdict e39757f7a7; part 1 merged as #4078). It covers the relay's update residue in `tools/audit/seat/cloud_relay.sh` and `tools/audit/seat/update_pr.sh`.

- **Carry 0, design section 3c (the conflict exit).** `pr_args.sh` gains `merge_or_conflict`. It wraps `merge_main_with_drivers`. When a merge stops on conflicting paths (`git diff --name-only --diff-filter=U` non-empty), it prints `<PR_NAME>: CONFLICT main=<origin/main sha> merging <what>: <paths>` and exits `PR_CONFLICT_RC` (76). Any other failure keeps its own status. `update_pr.sh`'s two merges, of the code head and of origin/main, call it. Before this, either merge stopped under errexit with `STOPPED` rc 1, and the relay retried that as any refusal. `cloud_relay.sh` `job_tail` reads rc 76 together with the CONFLICT line. It keeps the key with main's sha in `cloud-handoff-failed.conflict`, spends no try, and owes `handoff-update ... CONFLICT main=<sha12>: fixer reconcile, merging <what>: <paths>`. `handoff_arm` does not run that key again while `git ls-remote origin refs/heads/main` reads the recorded sha, or reads nothing (an unread main is not a moved main). A new handoff tip or body is a new key, so it runs.
- **Carry 1, the disposed skip.** `dispose refs/heads/handoff/<topic> <sha>` appends to `cloud-handoff-failed.disposed` every refused key that tip holds in `cloud-handoff-failed`, `.tries` and `.conflict`. `handoff_arm` skips a disposed key, so a disposed body-only refusal is neither rerun nor owed again. A later refusal, or a new body, is a new key.
- **Carry 1, the stale blocked verdict reaches the fixer queue.** A handoff-time verdict held stale now names its kind, `stale-verdict <merge|blocked|unread> verdict at handoff head ...`, read from the first line of the verdict ref's `verdict.md`. `stale_fixer` puts a blocked one on the level as `fixer-round <ref> <sha> blocked ...`, both on the first HELD-STALE and on each probe-arm replay, until it is disposed.
- **Carry 2's watch-mode half.** No tracked code runs a second relay. The tracked `watch` subcommand stays, as design section 5 keeps it. The detached watch-mode run was a host-local workaround, which this group's carries 0 and 1 retire (see `## Carries`).

Alternatives not taken:
- Retrying a conflicted update with a back-off. It still spends a heavy prepr per attempt against a main that has not moved, and the design (3c) rules the conflict a fixer reconcile.
- Classifying the conflict from `STOPPED`'s text in the relay. That gives two owners of the merge outcome, and the errexit line does not name the paths.
- A separate stale-blocked queue file. The level already carries the fixer's queue (`fixer-round`), so a second file would be a parallel mechanism.

## Head

`987059beb6cb4850df2ac00925a24fcbfbf49b97`. Its base is `659e9bd5d7f2812025ada5b60d014bd4dc65d0ce`. Main moved by one stamp commit since then: origin/main is `d0f1058f4fecaafce4090025eaaf76dec26daf62`, and `git merge-tree --write-tree origin/main HEAD` gives rc 0 with no conflict, so no merge was made. The head is the predecessor's evidence commits `fc1f90789f` and `cb71a841a0`, plus the removal of `BLOCKED.md`, which changes no code.

## Mutation proof

`mutant_run.py --list` draws no mutant from shell lines. So each target is a hand mutant in `dev/audit/harnesses/r11_relay_update_conflict_mutants.json`, which this PR lands so a later seat can rerun it. Each mutant is killed by the instrument's own self-test:

`python3 tools/audit/seat/mutant_run.py --spec dev/audit/harnesses/r11_relay_update_conflict_mutants.json --cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'`

At the head, the run printed `SURVIVED NULL`, `KILLED conflictexit`, `KILLED conflictmain-hold`, `KILLED conflictmain-never`, `KILLED disposedkey` and `KILLED disposerecord`. The other three entries (`stalefixer`, `verdictkind`, `replayfixer`) were rerun as the spec's tail, because the first run hit this session's background time limit after `disposerecord`. The rerun took the spec's last three entries as its `--spec`, under the same `--cmd`, and printed `SURVIVED NULL`, `KILLED stalefixer`, `KILLED verdictkind` and `KILLED replayfixer`, rc 0. Together that is 8 of 8 KILLED at this head. The predecessor's run of the whole spec at `cb71a841a0`, the same code tree, printed `SURVIVED NULL` and 8 of 8 `KILLED`.

`update_pr.sh` and `pr_args.sh` are killed inside `bash tools/audit/seat/update_pr.sh --self-test`, which runs each `# mut:` line deleted against a copy:
- `mut:updcodeconflict`: row `mutant mut:updcodeconflict (its line deleted): no 76`.
- `mut:updconflict`: row `mutant mut:updconflict (its line deleted): no 76`.
- `mut:conflictpaths`: row `mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict`.

## Null control

- `SURVIVED NULL` above is the unmutated tree under the same killing command.
- `merge_or_conflict` has two controls. A clean merge returns 0 and merges (row `null control: a clean merge returns 0 and merges`). A failing driver installer, which leaves no conflicting path, keeps its own status and never returns 76.
- The conflict hold: once main moves past the recorded sha, the conflicted key runs again, and a new handoff tip runs (the `conflictmain-never` mutant is the hold removed, and is killed).
- The disposed skip: a refusal after the dispose, or a new body, is rerun and owed.
- The stale verdict: a stale `merge` verdict is not `fixer-round`, and after its dispose the blocked line leaves the level.
- The 2 flipped `pr_args.sh` rows show the base behaviour by name. Main conflicting with the head was `STOPPED`, rc 1, and is now `CONFLICT (76)`.

## Figures

Measured at head `987059beb6`, base `659e9bd5d7`, origin/main `d0f1058f4f`, `date -u` 2026-12-05T01:05:56Z.
- `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 565 checks, 0 failed`, rc 0. Rule: every `chk` row, each FAIL counted.
- `bash tools/audit/seat/update_pr.sh --self-test`: `pr_args self-test: 306 checks, 0 failed`, rc 0. Rule: every `ck` row, each FAIL counted.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir <d>`: `MODE: SCOPED -- 1 script(s) run, 37 scoped out`. `scope.run` names `tests/doc_claims.py`; run with `PYTHONPATH=tests/hastub` it printed `ALL 449 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Merge seams. Rule: `git grep -n 'merge_main_with_drivers \|merge_or_conflict ' -- tools`, less comments and self-test rows.
  - Closed here: `update_pr.sh:92` and `update_pr.sh:101`, the relay's one launched instrument (#4078's census: `cloud_relay.sh` launches `update_pr.sh` alone).
  - Hand-run, outside the relay's retry class (design section 5): `handoff_push.sh:201` and `:218`, `open_pr.sh:150` and `remerge_main.sh:52`. Each already stops naming its merge, and no relay arm reruns any of them.

## Carries

- Carry 0 (design 3c, the conflict exit): built, as described above.
- Carry 1: built for the stale blocked verdict's fixer-queue routing and the disposed skip, which are the remainder its roster text names. Its other sweep candidates are dispositioned against the base:
  - Concurrent updates and posting that does not wait on updates: built by #4078.
  - "update_pr checks merge-tree against main BEFORE the heavy steps": answered at the base. The `git merge-tree --write-tree origin/main HEAD` reading and both merges (`update_pr.sh:92-101`) run before `app_push.sh`'s prepr, and they now exit 76 there.
  - open_driver missing handoffs because the level was rewritten only before serial updates: answered by #4078's section 3a, under which a pass no longer waits on an update, so the level is rewritten every pass.
- Carry 2, the check-script half: **not built**. The relay check-script prototype (the dispatch-s15-* STATE-HANDOFF files) does not exist in any state directory or tracked file (the orchestrator's answer to this seat's BLOCKED question, under mandate 6893738184). So there is nothing to track or self-test in this group. Carry: dismissed: no prototype exists to track (orchestrator's answer under mandate 6893738184), routed to the round-end instrument triage
- Carry 2, the watch-mode half: kept as written. No tracked code runs a second relay, and the tracked `watch` subcommand stays (design section 5).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
