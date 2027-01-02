Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Late repairs: issue the fix-review verdict for one frozen head

Model: opus because this is a fix-review verdict, which only an Opus reviewer gives.
Decision: whether the late repairs merge at 9e0e1697e44ccbc84a8b5af4095840bd53213c43.

You are an independent fix reviewer (`dev/governance/roles/fix-review.md`). You wrote none of this work.

- Head under review: `9e0e1697e44ccbc84a8b5af4095840bd53213c43` on `refs/heads/handoff-wip/r12-m2-three-reds`, against `origin/main`.
- An earlier reviewer read this head in full: `refs/heads/probe/pre-t-review-m2-pieces-early` at `bc107c912188b0c0545b9d0ef7fc043b367262dc` (RESULT.md, harness/, out/). It found no block and wrote its first line in a form the poster cannot read.

What to do, in at most 25 minutes:

1. Read RESULT.md there and the list of files the head changes.
2. Check for yourself the one product line that changes a house's behaviour, and re-run two of the earlier reviewer's harnesses at the head and once with the fix taken out. The harness must move.
3. Read the diff once for anything the earlier reviewer did not name. A block is a wrong behaviour or a wrong test, never a text.
4. Give your own verdict. You are free to disagree with the earlier one.

Test interpreter: `/opt/hpo/venv-ci/bin/python` with `PYTHONPATH=tests/hastub`, from the checkout root.

Publish RESULT.md on `refs/heads/probe/pre-t-review-m2-verdict`. If you approve, its first line is exactly this, with nothing else on it:

`Fix review: merge 9e0e1697e44ccbc84a8b5af4095840bd53213c43`

If you do not: `Fix review: changes needed 9e0e1697e44ccbc84a8b5af4095840bd53213c43`.

Then: what you ran, with results; blocks; the notes, each ending in its destination. The text is posted on a public pull request: no host names, no paths outside the repository, no opinions about people. Push nothing else and open nothing.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-m2-verdict`