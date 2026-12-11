head=1e1151ca9095589cb58ba5572690d53e528c9227
target=1e1151ca9095589cb58ba5572690d53e528c9227
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=0ba6f256439eeb17f033e5339635135f44ee30f2
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 41 scoped out.
selftests rc=1 (43 selected steps run in governance.yml order; step 55 'Show the self-tests outside tools/audit/seat/ refusing their own fixtures' rc 1, the other steps rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

NOTE: merge of origin/main was a no-op (head already contains main). owed-reds rc=0 (printed only).
NOTE: the step-55 failure is the tools/audit/worktree_gc.sh self-test, 3 of 160 checks: 'failed evidence move in class C: rc 0 (got 143, want 0)' plus two dependent checks. rc 143 = SIGTERM: the run under test was killed while run.sh, structure and the other self-tests shared 4 cores. Re-run alone on the idle machine: step 55 rc 0, worktree_gc 160 checks, 0 failed. Looks load-induced and not a defect in the PR, but the recorded first run is a FAIL and is reported as one.

--- last 60 lines of step 55 log (first run) ---
ok   unreadable open-file lsof, cwd lsof readable: the on-remote worktree is kept
ok   naming cwd-unread for the open-file listing
ok   nested live worktree under an orphan: rc 0
ok   the nested worktree itself is kept naming open-pr
ok   the nested LIVE worktree is not deleted
ok   and the seat dir holding it is kept
ok   kept naming the nested worktree
ok   never announced as an orphan removal (null control)
ok   the live worktree's file is intact
FAIL failed evidence move in class C: rc 0 (got '143', want '0')
FAIL the move failure is reported (got '0', want '1')
ok   the evidence stays in the seat dir
ok   and the seat dir is kept
FAIL kept naming nondisposable-contents (got '0', want '1')
ok   the carry-0/1 sweep exits 0
ok   carry 0: a seat branch whose fix/<topic> PR merged, clean and pushed: removed
ok   carry 0: and one whose fix/<topic> PR is closed
ok   its branch deleted, leased
ok   null control: one unpushed commit keeps the seat
ok   naming unpushed
ok   null control: a live process cwd in a topic-merged seat keeps it
ok   naming cwd-inside
ok   null control: an uncommitted change keeps a topic-mapped seat
ok   naming dirty-topic-seat
ok   null control: an open fix/<topic> PR keeps the seat
ok   naming open-pr
ok   null control: a seat branch with no topic PR at all stays no-merged-pr
ok   carry 1 (c): class A with a holder keeps
ok   naming cwd-inside
ok   carry 1 (a): class B with a holder keeps
ok   naming cwd-inside
ok   carry 1 (b): class B without a holder removes (null control)
ok   carry 0: a plain mutant copy in a merged-topic seat: removed
ok   and a null copy
ok   null control: a copy with a .git, and a directory not named like a copy, stay
ok   a seat under the second root of the list is collected
ok   null control: copies of an open topic stay
ok   naming copies-unmerged-topic
ok   null control: a process cwd in a copy keeps it
ok   while the other copy of that seat goes
ok   null control: a seat modified within the age guard keeps its copies
ok   --dry-run exits 0
ok   removes no worktree
ok   deletes no branch
ok   leaves the merged seat on disk
ok   moves no evidence
ok   and says what would go
ok   and what is kept, with the reason
ok   unauthenticated gh: rc 0 (fail-soft)
ok   a notice, not a refusal
ok   and nothing removed
ok   the merged worktree survives
ok   --strict with nothing eligible: rc 1
ok   without --strict the same run is rc 0
ok   no repository argument is a usage error
ok   and so is a repo without owner/repo shape
ok   refused before any git or gh call
worktree_gc self-test: 160 checks, 3 failed
leaving out d12-installs: tests/doc_claims.py runs its arms
Terminated
