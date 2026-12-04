CLOUD FIXER seat for PR #0 of tvofi/heatpump_optimizer, at head 6c36d87a3be3ebd37adc3af82e7c1e16a27f87e8. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-carry-relay-p12
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 6c36d87a3be3ebd37adc3af82e7c1e16a27f87e8 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-carry-relay-p12 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-carry-relay-p12, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). If you must stop on a question, first push `BLOCKED.md` with a `Question:` line to refs/heads/handoff-wip/r11-carry-relay-p12, even with no code. Then push the code to refs/heads/handoff/r11-carry-relay-p12, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-carry-relay-p12 <body.md>`, which pushes refs/heads/handoff-body/r11-carry-relay-p12; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-carry-relay-p12`. When body_push.sh exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-carry-relay-p12 and stop; the relay folds the carries and re-runs body_push.sh. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-carry-relay-p12 and refs/heads/handoff-wip/r11-carry-relay-p12-body. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
RE-DISPATCH of R11-CARRY-RELAY-P12, part 1 (carries 0-4), round 2. This continues the previous seat's work and supersedes its stop.

## Resume point and return topic

- Resume from refs/heads/handoff-wip/r11-carry-relay-p12 at 8a9f9ef5c953c3ff62116e6082973d0a4e7a4e84 (`git fetch origin 8a9f9ef5c953c3ff62116e6082973d0a4e7a4e84`). It holds only BLOCKED.md. Nothing is built yet, and no code ref or body was pushed. Read that BLOCKED.md first. The answers below replace its Question. Delete BLOCKED.md in your first step commit.
- Your group brief, After line and carries 0-7 are in the first dispatch's PROMPT.md, verbatim: `git fetch origin 99a7b1819b90ecb4f15978410780c0bc89a985cf && git show 99a7b1819b90ecb4f15978410780c0bc89a985cf:PROMPT.md`. Read the text from "Brief (snapshotted" to the end, and treat it as part of this brief.
- Part 1 of 2: build carries 0-4. The others are later parts, dispatched at this part's handoff. Answer none of them.
- Approved design (decision 0014): design.md at cbadbd983ac15a85e5d8ffc3296e292664a687f5, the design/r11-carry-relay-p12 tip (`git fetch origin cbadbd983ac15a85e5d8ffc3296e292664a687f5 && git show cbadbd983ac15a85e5d8ffc3296e292664a687f5:design.md`). It was approved by design-verdict/r11-carry-relay-p12 e39757f7a707533fa69067fec4bc9c08e87e6642 ("Design review: approve cbadbd983a..."). The design's parts are cut by seam and the part line above is cut by carry index. Build what the part line names, in the shape the design gives it. Also answer the verdict's two notes for the fixer: dr-bound-censor and dr-stuck-name.
- **Return topic is `r11-carry-relay-p12`**, the same as this dispatch's topic. Step pushes continue fast-forward on top of 8a9f9ef5:
  - step pushes go to refs/heads/handoff-wip/r11-carry-relay-p12;
  - code goes to refs/heads/handoff/r11-carry-relay-p12;
  - the body goes through `bash tools/audit/seat/body_push.sh r11-carry-relay-p12 <body.md>`, which pushes refs/heads/handoff-body/r11-carry-relay-p12. That push is the return signal.
  You may write only these refs and refs/heads/handoff-wip/r11-carry-relay-p12-body.
- Handoff: hand off through `tools/audit/seat/handoff_push.sh` with handoff topic r11-carry-relay-p12: `bash tools/audit/seat/handoff_push.sh r11-carry-relay-p12 <code-sha-full> "R11-CARRY-RELAY-P12 (part 1): <title>"`. It opens the PR as the hpo-author App through app_push. If app_push's credentials are absent in your environment, it refuses. In that case, do not work around the refusal. Stop after body_push.sh has succeeded, and say in the body that handoff_push.sh is owed by the orchestrator at that code SHA.
- Base: origin/main 6c36d87a3be3ebd37adc3af82e7c1e16a27f87e8 (merge of #4061). Cut your worktree from it, then merge or carry 8a9f9ef5's history onto it, so that handoff-wip stays fast-forward.

## Identity and environment

- Every commit you make has the author `tvofi <70032254+tvofi@users.noreply.github.com>` and carries no trailers. Keep the generated setup line's `git config` as it is, and set the author on each commit: `git commit --author="tvofi <70032254+tvofi@users.noreply.github.com>" ...`. Check with `git log --format='%an <%ae>%n%B'` before every push.
- Add no trailers of any kind: no Co-Authored-By, no Claude-Session, no Signed-off-by, and no footer or session link. Check with `git log --format=%B` before every push.
- Leave HPO_BUS_STATE unset. Never export or set it, including in a subshell, a test or a wrapper.
- Prepr is scoped only: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh ...`. Never run a full prepr; CI is the authority (tvofi 2026-11-15, 2026-11-09).

## Answers to BLOCKED.md's three questions

### (1) The root-cause seat's result for R10-RCA-FIXER-NOBODY-STALL

It exists only out of tree, as line 295 of the orchestrator's triage queue for round 10, session s7. The queue file is not on origin. These are its words, verbatim (no host path or session id appears in it):

> 2026-11-11T12:06:50Z RCA RESULT (root-cause seat, R10-RCA-FIXER-NOBODY-STALL; analysis s14/seat/rca-nobody/RCA.md): about 96 real fixer stalls a week, each silent a median 125-196 min. C1 (state d, 3-12 of 33 sampled): cloud_dispatch.py:363 and :236 tell a cloud seat to report a refusal 'in your result', a channel nothing reads, so it leaves no BLOCKED.md; countermeasure: the cloud render routes every stop to BLOCKED.md on handoff-wip (demo: render self-test red at main's two sites, green after). C2 (state c, 8 of 33): the relay regex-parses free-form BLOCKED.md for CARRY-LANDED (56 topics owed carry-fold, 40 'names no refusal line', 6 FOLDED); countermeasure: body_push keep_refused writes REFUSAL.txt (output + exit code) into the kept-body commit and the fold arm reads that; this SUPERSEDES P611 arm (a)'s regex widening. C3: ENV refusals repeat R10-RCA-CLOUD-ENTITIES-ENV shape B (re-open). Rule: fold C1 and C2 into R10-RELAY-NOBODY-STALL's brief as carries (and drop arm (a) if C2 replaces it), re-size the group, and land dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md with it; also rule the P-line already queued on the PREPR_SKIP_CLOSURES ruling missing from the fixer prompt together with C1.

Line 296, the addendum, is paraphrased here with its session id dropped. It was written at 2026-11-11T12:07:14Z and goes with line 295. It reads one fire's orchestrator log. In that fire the frugal PreToolUse guard refused an inline Bash call and a `sleep 60` wait. The seat then ended its turn while waiting on a background scout. This is candidate C4 for the 9 SILENT stalls: a turn ended on a background job that never reports. The same fire had in fact pushed BLOCKED.md with a Question 3 min after it started, yet the RCA sample classed it as silent. The addendum asks for that class to be re-checked. It also asks for a ruling on whether to tell cloud fixers "never end a turn on a background job; a wait is a Monitor until-loop", after 3 more silent sessions are measured.

These things are absent, measured on 2026-12-04:
- The full analysis the line names (s14/seat/rca-nobody/RCA.md under the orchestrator's state dir) no longer exists. The whole s14/seat/ directory was removed in the 2026-11-15 cleanup, and no rca-nobody directory remains anywhere in the orchestrator's state.
- `ls dev/audit/rca | grep -i nobody` at 6c36d87a prints nothing.
- `git grep -l FIXER-NOBODY-STALL 6c36d87a` names only the two rosters and dev/programme/triage/s6-batch194.md and s6-batch209.md.

There is one prior draft of the file. It is on origin at refs/heads/fix/r11-pre-relay-rebuild-p2, commit e40cd48f814f393c9a85817b3b63cda5b1e4d82b, path dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md, 97 lines. Its PR, #3687, was closed unmerged. That draft assembles the analysis from the tree's triage records: s6-batch189.md P611, s6-batch194.md P616/P617 and s6-batch209.md. It drops host paths.

The sibling R11-CARRY-TOOLCHAIN has not written the file. Its open PR #4075 is part 1 (cloud_dispatch.py only). None of its nine origin refs carries the file, measured by `git ls-tree -r` on each.

What to do, following design section 7: this group is the first of the two to merge that lands the file, so you write it. Write dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md from:
- the result above (line 295 verbatim, plus the addendum as paraphrased);
- triage P611, P616 and P617 and batch 209;
- the e40cd48f81 draft as a starting point, re-checked line by line against the tree at your base.
The file must say that its source queue line is out of tree. It must say that the full RCA.md no longer exists, so it is a summary RCA of the recorded result, not a re-derivation. It must pass `python3 tools/audit/seat/ref_privacy.py guard`. Give it a closure or INERT entry so that tests/entities.py passes. Do not invent any figure that the result line, the addendum or the triage text does not carry.

### (2) Carry 1's two holder paths

Both holders sit inside $HPO_STATE_DIR, the orchestrator's state dir. Both sit outside $P = $PR_STATE/pr, which is the only prefix that today's loop greps (update_pr.sh:65 at 6c36d87a, `grep "^$P/"`). No holder lies outside $HPO_STATE_DIR, so the scope does not widen past the state dir. The body states this, with the evidence below.

- **Holder A (the #3479 instance, 2026-11-12 02:54-03:26Z): `$HPO_STATE_DIR/s14/seat/dispatch/s14-40/wt3479`**, a dispatch or repair seat's per-PR worktree, at 433536b65f on fix/r10-prepr-residue. Evidence: the orchestrator's tick-loop.log, lines 24920 and 24950, printed `update_pr: BUSY: branch fix/r10-prepr-residue checked out elsewhere: <state dir>/s14/seat/dispatch/s14-40/wt3479  433536b65f [fix/r10-prepr-residue]`. Its sweep log records the hand detach at 03:14Z ("detached a clean, pushed, unused ... worktree (s14-40/wt3479 at 433536b6)").
- **Holder B (the merge seat's remerge scratch): `$HPO_STATE_DIR/train/wt/<pr>`**, the merge train's per-PR worktree. The train runs with `--state-dir $HPO_STATE_DIR/train`. merge_train.py:3318 at 6c36d87a sets `wt = Path(item.get("worktree") or self.state / "wt" / str(pr))`, and it hands that worktree to remerge_main.sh (registered at :359). No log line names the 11-12 instance's exact path, so this is the class path. The closest recorded instance is `$HPO_STATE_DIR/s14/seat/merge/s14-7/wt3355`, a retired merge seat's worktree that the orchestrator detached at 2026-11-11T23:42:15Z "so remerge_main can push #3355". That path is under the same state dir and outside $P too. A queue entry `item["worktree"]` can override the default path. The widened loop covers either form, because it reads every worktree on $BR under $PR_STATE.

Existence, measured on 2026-12-04:
- `$HPO_STATE_DIR/train/wt` exists, and is empty while no train entry is live.
- `$HPO_STATE_DIR/s14/seat/` no longer exists, removed in the 2026-11-15 cleanup, so neither holder A nor the s14-7 path is live.
- Neither is a tracked path. The tracked code that creates holder B is tools/audit/seat/merge_train.py:3318.
Build the update_pr.sh self-test fixtures as both shapes under a scratch state dir:
- `<state>/s14/seat/dispatch/<seat>/wt<pr>`;
- `<state>/train/wt/<pr>`.
Each must be clean, at the origin head and with no live cwd, so it detaches. The null controls are a live cwd inside it and a commit that origin lacks; both stay BUSY. That is design section 3e and section 6.

Out of scope, and the body states why: worktrees outside $HPO_STATE_DIR. The seats' own checkouts under the seats root and .claude/worktrees are each a live seat's cwd, or a hand-run checkout that worktree_gc.sh owns. They are not instrument holders, and carry 1 names none there.

### (3) Serial order after R11-INSTR-prepr-once

This is met. PR #4061 (R11-INSTR-prepr-once) merged at 2026-12-04T02:06:47Z as 6c36d87a3be3ebd37adc3af82e7c1e16a27f87e8.
- `git merge-base --is-ancestor 2350098680 origin/main` now succeeds.
- Since e648b60aae, `git diff --stat e648b60aae 6c36d87a -- tools/audit/seat/update_pr.sh tools/audit/seat/pr_args.sh` shows these changes: update_pr.sh 14 lines and pr_args.sh 125 lines.
- At 6c36d87a, the holder loop is at update_pr.sh:65 and the checked-out-elsewhere BUSY is at :70 (pr_busy is pr_args.sh:109).
Re-pin every design and carry line number against 6c36d87a before building, as the design's header says.

The design review's routed decision, the roster stage, is settled. Roster handoff/audit-r11-roster reads `resume.stage: not-started`, with the note "un-deferred 2026-12-03 under the owner ruling of 2026-12-02 (nothing is deferred to round 12)". The owner's ruling, verbatim: "Nothing is to be deferred to round 12" (tvofi, 2026-12-02). The design's last note says the stage is `deferred`, and that is stale. Build.

## Carry 4

Carry 4 is already re-measured. Your predecessor ran `bash tools/audit/seat/tick_loop.sh --self-test` once in a detached worktree at 60bf20fb40: rc=0, 48 checks, 0 failed, HEAD unmoved in 0 of 1 runs. The null control is the base's rows tick_loop.sh:505 and :507. Re-run the detached case once at your own base and paste `git diff --stat e648b60aae HEAD -- tools/audit/seat/tick_loop.sh` beside it. Dismiss it with that number, citing both rows by text beside the run.

## fixer.md obligations (dev/governance/roles/fixer.md, read in full from main; repeated here because they bind)

1. Never touch VERSION, the manifest version or the RELEASE_NOTES.md heading.
2. Write the failing test first, driving the production code rather than re-implementing it. `## Mutation proof` is the fix's own revert, through `mutant_run.py --probe --diff <base>...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd '<killing check>'`. Paste the PROOF line; VACUOUS is no proof. Mutate the predicate, not the tail. Every mutation target in design section 6 needs a `mut:` tag that a self-test kills: reap-before-launch, slot bound, conflict key's main sha, no-body `win` fall-off, third holder guard, disposed skip, job bound. The diff's survivors are yours before the handoff.
3. Run the finder's harness, or the carry's own reproduction, at both ends, with the head SHA. Every quantified claim (count, percentage, "every", "none") carries its command and a null control. Never print a conclusion beside a command. Carried figures with no in-tree enumerator are cited as the RCA does and never restated as measured.
4. Claim goldens only where you measured drift. Here none move, so leave both claim files byte-identical.
5. Derive the gate scope with `tests/closure.py select --diff $(git merge-base origin/main HEAD)`. Key on the mode line, never the count. Run what scope.run names with PYTHONPATH=tests/hastub. Repair every red that prepr predicts before the handoff. Prepr is scoped only (above). Run `python3 tests/structure.py` before every push. Classify every new tracked file, or tests/entities.py fails.
6. The handoff freezes the branch. Merge origin/main, never rebase, and only when `git merge-tree --write-tree origin/main HEAD` conflicts or the PR reads DIRTY. After any merge, re-execute steps 2-8, the body included. Code goes to handoff/r11-carry-relay-p12 and the body goes through body_push.sh, as above.
7-8. The body names the head SHA measured. Every executed number goes in `## Figures` with its command and the rule that produced it, and with origin/main's tip and `date -u` where the number depends on main.
10. If generated text is wrong, fix the generator first, then run it.
17. Take the architecturally sound fix: one owner per concern, the existing mechanism rather than a parallel one, and no metric moved without improving the code. The body names the alternatives and why each lost, and follows the design. Raise any departure from the design rather than making it.
18. Anything a later seat reruns lands in this PR: the self-test rows and the instruments pages tools/audit/seat/instruments/cloud_relay.sh.md and update_pr.sh.md.

Also binding:
- Budgets: pay by improving code first. A raise needs the owner's confirmation before the push. Never quietly loosen a budget.
- Carry findings forward into the brief of the stage that owns them (finding-propagation.md). A finding in this group's own seam is built here, not carried. Valid `Carry:` targets: R11-CARRY-TICK-OWED, R11-CARRY-TOOLCHAIN, R11-INSTR-head-readiness. R11-INSTR-prepr-once has merged.
- Design section 3a inverts self-test rows: cloud_relay.sh "a relay TERMed mid-update TERMs the update alone first", "with no stub, the relay runs update_pr.sh beside it as the lead", and the #2549 group-signal rows. Rewrite each one; never delete it. The body names each with its finding.
- Carry 6b's fixer-queue routing stays owed, because the design keeps it so.
- If you must stop on a question, push BLOCKED.md with a `Question:` line to handoff-wip/r11-carry-relay-p12 first, then stop. Never invent the RCA file's content or a holder path.
- Run long jobs in the background under Monitor. Never wait in one tool call longer than 240 s, and never end a turn waiting on a background job.
- Nothing pushed states an opinion of any person. Describe a decision by what it does.

Part 1 of 2: build carries 0-4; the others are later parts dispatched at this part's handoff; answer none of them
