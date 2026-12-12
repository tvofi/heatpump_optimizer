head=68cdfe15f52d6bcbe191ea4a000871c368b300a2
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=e39407ac3b3f00eca2157f75c981a59ea505f524
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out. (38 test script(s) passed; 4 scoped out and not run)
selftests rc=0 selftest_scope select: MODE: SCOPED -- 82 step(s) run; first pass 78 of 83 ran rc=0, 5 waiter steps (prepr, beatd, open-pr, pr-args, update-pr) rc=1 from an emulation seeding fault, retried with selftest-scope.txt seeded and launch re-run: all 5 rc=0 (scripts: the 82 selected ids plus the launch step)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- pinned PR head fc29bbbbe50aa442a29de639793ae4a773e8658d; live head 68cdfe15 is one github-actions[bot] "ci: merge main" commit on top of it, so TESTED=LIVE (ref ciproxy/4179-68cdfe15).
- Worktree merge with origin/main (34f1196f) was already up to date; merged tree = tested head tree.
- run.sh: log contains FAIL-tagged lines from tests/harness_headers.py (a3:*, a4:* fixture checks); run.sh exit status 0 governs.
- selftests were run by an approximation of governance.yml's instrument-self-tests job (run: text of each selected step under the job's default shell; ${{ }} expressions blanked; if: conditions not evaluated; no strace trace; no final bg_unread step). Treat as approximate.
- merge_train owed-reds (print only) rc=0; names: governance policy-docs, wave-script; hassfest; pr-contract; tests arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing; validate validate-hacs.

METER started=2026-12-12T19:11:44Z finished=2026-12-12T20:05:13Z wall_s=3209 logs_bytes=2897426 model=withheld
