# Proposal: remerge_main.sh on a detached worktree refuses at push

Observed 2026-11-19, PR #3806. `remerge_main.sh 3806 <detached worktree> fix/r11-hotfix-main-selftests <body>`
merged origin/main cleanly (26ed0630) but app_push.sh refused: "worktree HEAD (26ed0630) is not the
committed tip of fix/r11-hotfix-main-selftests (dc00fe13); commit or check out first".
The header says "The worktree may be detached: it is reset to origin/<branch> before the merge" --
the reset leaves HEAD detached, so the merge commit never becomes the branch tip app_push.sh demands.

Overlay used: `git checkout -B <branch> origin/<branch>` in the worktree before calling remerge_main.sh.

Proposed fix (round-end triage): have remerge_main.sh run `git checkout -B "$BR" "origin/$BR"` instead
of a detached reset (refusing if the branch is checked out in another worktree), or correct the header
to require a worktree on the branch. Test: a self-test case with a detached worktree that must push.

Second defect, same run: a remerge that REFUSED at push still left its `## Head` notes prefixed in the
caller's body file, so the retry saw "the body file is not the live pull-request body" and ran prepr
(which then refused the body path). Proposed: write the noted body to a temp copy and only replace the
caller's file after the push lands. Overlay: re-read the live body from the API before each retry.
