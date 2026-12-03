CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-outside-cop-source, at head e8a768e2b0082354bc4576a1c7d11cafcfd680bc. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-outside-cop-source
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch e8a768e2b0082354bc4576a1c7d11cafcfd680bc for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-outside-cop-source before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-outside-cop-source, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). If you must stop on a question, first push `BLOCKED.md` with a `Question:` line to refs/heads/handoff-wip/r11-outside-cop-source, even with no code. Then push the code to refs/heads/handoff/r11-outside-cop-source, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-outside-cop-source <body.md>`, which pushes refs/heads/handoff-body/r11-outside-cop-source; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-outside-cop-source`. When body_push.sh exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-outside-cop-source and stop; the relay folds the carries and re-runs body_push.sh. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-outside-cop-source and refs/heads/handoff-wip/r11-outside-cop-source-body. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
REPAIR fixer for PR #4013. It is an outside contribution with top priority: the hybrid-source and cop-ask-band fixers wait on its merge.
- Branch: fix/r11-outside-cop-source.
- Head: e8a768e2b0 (take the full SHA from `gh pr view 4013 --json headRefOid`).
- Work from that head.
- Push the repair to handoff/r11-outside-cop-source with tools/audit/seat/handoff_push.sh. Never open a PR, and never use push.sh.
- Keep the outside contributor's authorship and the body's thanks.

Required red at this head comes from this diff. gate run 47158457467 prints `FAIL tests / mutation`:
`MUTATION TABLE REFUSED -- 1070 unpinned site(s) against 1050 at the ratchet base 17c0fdfc79, 20 of them added by this diff`. The new sites are in cop_law.py and thermal_model.py.

Repair, following ci-autofix.md and fixer.md:
1. Run `python3 tests/mutation_table.py --pin-killed --base origin/main`.
2. Triage every survivor by hand: write a killing test, or record a reasoned survivor_triage disposition. Never automate survivor triage.

budget-raise-gate is also red. It shows six cap raises in tests/ci_budgets.json and tests/structure_budgets.json, with no decisive tvofi review.
- The orchestrator posts the mandate review (mandate 6893738184, scope all) once a merge verdict lands.
- Your job here: make sure the body's `## Raise justification` records, for each raise, the payments you tried and the `Architecture score: dS` line from tools/audit/archscore/, run before and after.
- If a payment that improves the architecture exists, take it and drop that raise.

Merge origin/main only if `git merge-tree --write-tree origin/main HEAD` shows a conflict.

Run the scoped gate only (GATE_SCOPE=auto). CI is the authority.

If a `not started ... --budget-minutes` mutation refusal appears, it is #4034's per-PR budget fault. A hotfix for it is in flight. Name it in Red checks.

Identity: tvofi <70032254+tvofi@users.noreply.github.com>, with no trailers.
