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

`9477cbbb85388410c6e36e6f966c564c20568095`. Base: the reviewed head `bb63f4218f57e26c13414f6b3583c46d8e08bd1e` (round 2 blocked `mutation-vacuous: disposeanykey, conflictclear`, origin/verdict/4099); merge base with main `37086c73d85be71e3f64b801695be40ed9befa92`. origin/main is `004f30d3f5`; `git merge-tree --write-tree origin/main HEAD` rc 0, no conflict, so no merge was made.

Round 3 repair, one commit, no production line changed:
- `disposeanykey`: `cloud_relay.sh --self-test` gains a row that records an `unpinned sites` refusal at `handoff/topic-a`'s tip `$HS2`, moves the tip to `$HS3` with a body naming it, records the same refusal there, then disposes `refs/heads/handoff/topic-a $HS2`. It asserts the `$HS3` refusal is still owed on the level, and that `cloud-handoff-failed.disposed` holds only `$HS2`'s key. The tip and body are restored to `$HS2` after it.
- `conflictclear`: after the existing row `  once main moves it runs again`, a row asserts `cloud-handoff-failed.conflict` holds the key once, naming the new main `$HS2` (the drop removes the `M0` entry before the rerun appends the new one).
- Both mutants join `dev/audit/harnesses/r11_relay_update_conflict_mutants.json`.

## Mutation proof

`mutant_run.py --list` draws no mutant from shell lines, so each target is a hand mutant in `dev/audit/harnesses/r11_relay_update_conflict_mutants.json`, killed by the instrument's own self-test:

`python3 tools/audit/seat/mutant_run.py --spec dev/audit/harnesses/r11_relay_update_conflict_mutants.json --cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'`

At head `23cefd9919` (round 2): `SURVIVED NULL`, then `KILLED` for each of the 9 entries in one run: conflictexit, conflictmain-hold, conflictmain-never, disposedkey, disposerecord, stalefixer, verdictkind, replayfixer, disposeconflict.

The round-3 block's mutants, failing test first. Spec: the two new entries of `dev/audit/harnesses/r11_relay_update_conflict_mutants.json` (`disposeanykey`, `conflictclear`), same `--cmd`:
- at the reviewed head `bb63f4218f`: `SURVIVED NULL`, `SURVIVED disposeanykey`, `SURVIVED conflictclear` (origin/verdict/4099 `evidence/mutants_reviewer.txt`, the block)
- at head `9477cbbb85`: `SURVIVED NULL`, `KILLED disposeanykey`, `KILLED conflictclear`, rc 0 (the spec filtered to those two entries by name, `jq`-equivalent, into a scratch file)
- Each mutant applied by hand to a `git archive HEAD` copy, the self-test's FAIL lines: `disposeanykey`: 2 failed, `a dispose at one tip leaves another tip's refusal owed (mut:disposeanykey)` and `  and records only the disposed tip's key`; `conflictclear`: 1 failed, `  and .conflict holds that key once, at the new main: the stale entry is dropped (mut:conflictclear)`; the unmutated head: 571 checks, 0 failed.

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
- The dispose scope row: the same dispose with no second tip disposes every key (the earlier rows), so the `$HS3` line staying owed is the filter's effect; `awk 1` in its place records `$HS3`'s key too and the row fails.
- The conflict drop row: `  once main moves it runs again` (two runs) holds with or without the drop, since readers take the last line; the new row reads the file itself, which holds two lines without the drop.
- The 2 flipped `pr_args.sh` rows show the base behaviour by name. Main conflicting with the head was `STOPPED`, rc 1, and is now `CONFLICT (76)`.

## Figures

Measured at head `9477cbbb85`, merge base `37086c73d8`, origin/main `004f30d3f5`, `date -u` 2026-12-05T19:08:09Z.
- `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 571 checks, 0 failed`, rc 0 (568 at `bb63f4218f`; the 3 added rows are this round's). Rule: every `chk` row, each FAIL counted.
- `bash tools/audit/seat/update_pr.sh --self-test`: `pr_args self-test: 306 checks, 0 failed`, rc 0, at `b682843478` (origin/verdict/4099 evidence); this round changes no line it reads.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir <d>`: `MODE: SCOPED -- 1 script(s) run, 38 scoped out`. `scope.run` names `tests/doc_claims.py`; with `PYTHONPATH=tests/hastub` it printed `ALL 449 checks PASSED` at this head.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` at `9477cbbb85`: every code step ok (`ci predict` included); its one refusal was this body's `## Friction` grammar. The body-only rerun with `PREPR_SKIP_CODE=1` printed `PRE-PR: 9477cbbb85388410c6e36e6f966c564c20568095 ... rc=0`.
- Dispose's recorded sources. Rule: the files `cut -f1`/`cat` read on the `# mut:disposerecord` line of `cloud_relay.sh`: `cloud-handoff-failed` (pinned by the `ancestry reds` and `unpinned sites` dispose rows), `.tries` (mutant `disposetries` KILLED), `.conflict` (mutant `disposeconflict` KILLED, round 2's row); the prefix filter scoping them to the disposed tip: mutant `disposeanykey` KILLED, this round's row.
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

fixer-step-5: cost: the first `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` run at `9477cbbb85` refused `ci predict` on one arm, `SELFTEST SCOPE PARTIAL trace bg-update-pr.trace (step update-pr): its first process never exited`, the traced update-pr self-test cut short on this host; `python3 -I tools/ci/selftest_scope.py precheck --base 37086c73d85be71e3f64b801695be40ed9befa92` run alone printed `3 step(s) traced ['cloud-relay', 'pr-args', 'update-pr'], 0 refusal(s)`, rc 0, and the second prepr run passed `ci predict`, about 40 minutes spent. Carry: dismissed: a host timing artefact of the traced recording, no tracked line involved

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

