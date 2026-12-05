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

`bb63f4218f57e26c13414f6b3583c46d8e08bd1e` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`23cefd99192d1eba2b31e1b40de34b0fcf8a4abd`. Base: the reviewed head `b6828434784ff78884502f9398f20e3d417135e8` (round 1 blocked `mutation-vacuous: disposeconflict`, origin/verdict/4099); merge base with main `37086c73d85be71e3f64b801695be40ed9befa92`. origin/main is `0f18cf2491`; `git merge-tree --write-tree origin/main HEAD` rc 0, no conflict, so no merge was made.

Round 2 repair, one commit: `cloud_relay.sh --self-test` gains a row group that runs the CONFLICT (76) stub once, disposes `refs/heads/handoff/topic-a` at its tip, and asserts the key is not owed with main unmoved, then moves main and asserts it is neither rerun (one run in three passes) nor owed. `disposeconflict` (the reviewer's mutant, dropping `"$hf.conflict"` from dispose's `# mut:disposerecord` line) joins `dev/audit/harnesses/r11_relay_update_conflict_mutants.json`. No production line changed.

## Mutation proof

`mutant_run.py --list` draws no mutant from shell lines, so each target is a hand mutant in `dev/audit/harnesses/r11_relay_update_conflict_mutants.json`, killed by the instrument's own self-test:

`python3 tools/audit/seat/mutant_run.py --spec dev/audit/harnesses/r11_relay_update_conflict_mutants.json --cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'`

At head `23cefd9919`: `SURVIVED NULL`, then `KILLED` for each of the 9 entries in one run: conflictexit, conflictmain-hold, conflictmain-never, disposedkey, disposerecord, stalefixer, verdictkind, replayfixer, disposeconflict.

The block's mutant, failing test first. The reviewer's spec (`evidence/reviewer_mutants.json` of origin/verdict/4099: `disposeconflict`, `disposetries`) under the same `--cmd`:
- at the reviewed head `b682843478`: `SURVIVED NULL`, `SURVIVED disposeconflict`, `KILLED disposetries` (the block, reproduced)
- at head `23cefd9919`: `SURVIVED NULL`, `KILLED disposeconflict`, `KILLED disposetries`

`update_pr.sh` and `pr_args.sh` are killed inside `bash tools/audit/seat/update_pr.sh --self-test`, which runs each `# mut:` line deleted against a copy, unchanged by this round:
- `mut:updcodeconflict`: row `mutant mut:updcodeconflict (its line deleted): no 76`.
- `mut:updconflict`: row `mutant mut:updconflict (its line deleted): no 76`.
- `mut:conflictpaths`: row `mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict`.

## Null control

- `SURVIVED NULL` above is the unmutated tree under the same killing command.
- `merge_or_conflict` has two controls. A clean merge returns 0 and merges (row `null control: a clean merge returns 0 and merges`). A failing driver installer, which leaves no conflicting path, keeps its own status and never returns 76.
- The conflict hold: once main moves past the recorded sha, the conflicted key runs again, and a new handoff tip runs (the `conflictmain-never` mutant is the hold removed, and is killed).
- The disposed skip: a refusal after the dispose, or a new body, is rerun and owed.
- The disposed CONFLICT row: the same stub and passes with no dispose run again once main moves (row `  once main moves it runs again`, two runs), so the new row's one run is the dispose's effect; `disposeconflict` removing the `.conflict` arm is KILLED.
- The stale verdict: a stale `merge` verdict is not `fixer-round`, and after its dispose the blocked line leaves the level.
- The 2 flipped `pr_args.sh` rows show the base behaviour by name. Main conflicting with the head was `STOPPED`, rc 1, and is now `CONFLICT (76)`.

## Figures

Measured at head `23cefd9919`, merge base `37086c73d8`, origin/main `0f18cf2491`, `date -u` 2026-12-05T10:29:15Z.
- `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 568 checks, 0 failed`, rc 0 (565 at `b682843478`; the 3 added rows are this round's). Rule: every `chk` row, each FAIL counted.
- `bash tools/audit/seat/update_pr.sh --self-test`: `pr_args self-test: 306 checks, 0 failed`, rc 0, at `b682843478` (origin/verdict/4099 evidence); this round changes no line it reads.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir <d>`: `MODE: SCOPED -- 1 script(s) run, 38 scoped out`. `scope.run` names `tests/doc_claims.py`; with `PYTHONPATH=tests/hastub` it printed `ALL 449 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Dispose's recorded sources. Rule: the files `cut -f1`/`cat` read on the `# mut:disposerecord` line of `cloud_relay.sh`: `cloud-handoff-failed` (pinned by the `ancestry reds` and `unpinned sites` dispose rows), `.tries` (mutant `disposetries` KILLED), `.conflict` (mutant `disposeconflict` KILLED, this round's row).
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

