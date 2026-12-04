CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-carry-beat-record, at head 6676ba1849a87585226457673b59af22bcda45cf. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=sonnet seat=fixer-r11-carry-beat-record
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 6676ba1849a87585226457673b59af22bcda45cf for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-carry-beat-record before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-carry-beat-record, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). If you must stop on a question, first push `BLOCKED.md` with a `Question:` line to refs/heads/handoff-wip/r11-carry-beat-record, even with no code. Then push the code to refs/heads/handoff/r11-carry-beat-record, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-carry-beat-record <body.md>`, which pushes refs/heads/handoff-body/r11-carry-beat-record; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-carry-beat-record`. When body_push.sh exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-carry-beat-record and stop; the relay folds the carries and re-runs body_push.sh. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-carry-beat-record and refs/heads/handoff-wip/r11-carry-beat-record-body. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
REPAIR fixer for PR #4079 (R11-CARRY-BEAT-RECORD part 1; topic r11-carry-beat-record; PR branch fix/r11-carry-beat-record, head 6676ba1849a87585226457673b59af22bcda45cf). Role: dev/governance/roles/fixer.md. Identity: tvofi <70032254+tvofi@users.noreply.github.com>, no trailers.

Work from that head (it already holds origin/main 4fc133a3e5 and the delivery row; handoff/r11-carry-beat-record 2b6eaeb40e is its ancestor, so your push fast-forwards). Hand off as handoff/r11-carry-beat-record through tools/audit/seat/handoff_push.sh, body via body_push.sh. Never open a PR, never use push.sh.

## The block

Read VERDICT.md on verdict/4079 (commit af9fcdcc88) in full, and its evidence ev/mutants.txt. The verdict is `Fix review: blocked 6676ba1849a87585226457673b59af22bcda45cf mutation-vacuous: record_beat.py post-refusal thread_holds branch; thread_holds sha conjunct; thread_holds pr-number prefix`. Three mutants of the PR's own lines in tools/audit/seat/record_beat.py survive `python3 -I tools/audit/seat/record_beat.py --self-test` (22 checks, 0 failed under each):

1. M2: in record(), the post-refusal `if thread_holds(repo, pr, f["sha"], run):` replaced by `if False:` survives. The existing arm's fake returns the same thread on both reads, so the pre-post check returns early. Add an arm whose thread lacks the record before the post and holds it after a post that exits 1: expect exactly 1 post, "recorded", no Owed.
2. M3: dropping `and sha in (c.get("body") or "")` from thread_holds survives. Add an arm whose thread holds `Merged #<this pr> <another sha>`: expect a post.
3. M4: `.startswith(head)` replaced by `.startswith("Merged #")` survives. Add an arm whose thread holds `Merged #<other pr> <this sha>`: expect a post.

Failing test first: each new arm fails under its mutant and passes at the fixed head. Mutation proof in the body: M2, M3, M4 each KILLED (mutant_run.py, or the reviewer's driver), plus the body's existing M1, M5, M6. Null control for each arm: the arm passes unmutated. Optional (a verdict note, not a block): make the class_wait_s null-control arm read the shipped table rather than a literal.

Update the body: head, mutation proof, the self-test count (it rises above 22), figures.

## Gate

Scoped prepr only: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1. CI is the authority. Do not merge main unless the head is DIRTY or `git merge-tree --write-tree origin/main HEAD` conflicts (it merged cleanly at review). Leave HPO_BUS_STATE unset.

If an instrument fails, apply a local overlay at once and write a proposal line in the body's Friction. If blocked, push BLOCKED.md with the exact refusal and a `Question:` line to handoff-wip/r11-carry-beat-record and stop.

## After

The orchestrator applies the handoff with update_pr.sh, then fires a delta reviewer from reviewed-head 6676ba1849a87585226457673b59af22bcda45cf.

Part 1 of 3: build carries 0-4; the others are later parts dispatched at this part's handoff; answer none of them
