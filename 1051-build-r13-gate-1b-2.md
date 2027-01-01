Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-gate-1b-2
Model: opus because it changes how every commit and verdict names its author.
Decision: whether the first pull request of step 1b of R13-GATE-writer-reviewer is ready for its fix review.

You are the fixer (`dev/governance/roles/fixer.md`). The approved design is `DESIGN.md` at `099ac6131426e10b9c76e8e4b10d0e54195f29ae` on `refs/heads/handoff-wip/r13-gate-1b-design-2`, with its spike; the approval and its ten notes are `RESULT.md` on `refs/heads/probe/pre-t-review-r13-gate-1b-design-2`. Base: origin/main.

Build the first pull request only: names and the count, nothing that refuses. Notes 1 to 4 of the approval belong in it; take the others where they cost little, else carry them to the second pull request with one line each. Failing test first, mutation proof, `tests/structure.py`, the scoped gate and `node tools/policy/policy_lint.mjs --budgets` green; no budget raise. A text a seat must follow is policy: put it in and name it under `## Approval`, it is approved under mandate 7995383668 after the review. Whether a helper's review counts is the owner's, later: build no answer to it.

On `refs/heads/probe/pre-t-build-r13-gate-1b-2`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`, `TITLE.txt`. The commit on `refs/heads/handoff-wip/r13-gate-1b`. Save and push after each step. No pull request, no comment, no attribution lines.

## You take over from a seat that went silent
Its box ended at 2027-01-01T01:02Z. Its work: `refs/heads/handoff-wip/r13-gate-1b` at 0b329d6c1fa8 (one commit) and its last snapshot, commit 7d8243b82b021708397c943ac3902db8ccc588b5 on `refs/heads/handoff-wip/r12-gate-1b-build-comms` (PROGRESS.log says where it was; the snapshot may hold uncommitted work that the code ref lacks). Read both, keep what is right, and continue on `refs/heads/handoff-wip/r13-gate-1b`. Push your code there after every finished step, not only at the end. Merge origin/main in once at the start.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-build-2`