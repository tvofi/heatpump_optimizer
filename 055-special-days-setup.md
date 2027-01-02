Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# special-days-setup

Model: sonnet because an existing harness is run on named rows, with a given oracle.
Decision: whether the setup and services clean-up of 26 December (commit 9ecadb1852, on main as 4e4ed9286a through #5026) changed any plan, and so whether v12.0.0 needs a repair of it before its tag.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Measure only: no repair, no changed test, no pull request. Publish on refs/heads/probe/pre-t-special-days-setup, a checkpoint after each part.

The harness is d12_no_worse on refs/heads/probe/job-special-days-120 at 8733f482fea6618b0b366a1ac2b10c40a6af326a; its command and an earlier result are on refs/heads/ciproxy/job-special-days-120-p14 at aeeaa9d01705a5dec43479b83121878e331f3273 (RESULT.md, d12_no_worse/out-p14/compare.txt). Use the harness as it is.

Trees, each its own checkout:
- now = dfbf802919299ce411797f86236c64797bddbb83 (main)
- without = now with the production part of 4e4ed9286a taken back (`git diff 4e4ed9286a~1 4e4ed9286a -- custom_components | git apply -R --3way`). Where a hunk does not reverse because later work changed the same lines, leave that hunk in and name it: its file, and whether it can reach a plan.
- old = v11.3.5

1. Rows: every row the earlier compare.txt marks WORSE, and every row of a combi store with an internal coil. List them with their number.
2. Run those rows on the three trees, in parallel up to the box's cores less one, threads pinned as the harness does. If a row would take the whole run over 90 minutes, publish what is done and go on.
3. For each row: are the plans of now and without equal bit for bit? If not: the difference in cost, in hot water missed and in rooms under their minimum, beside the harness's own null (the same tree twice, prices moved by one part in a million).
4. The same table for now against old. That one is for information; many other changes lie between them.
5. Read the diff of 4e4ed9286a in custom_components once and name each change that could reach a plan at all.

RESULT.md, first line: `equal` when every row of part 3 is equal bit for bit, else `differs` with the number of rows and whether any is worse beyond the null. Then the tables. Say plainly what was not run. Name only what you ran.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12`