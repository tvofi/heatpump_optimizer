Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-loops-end-3

Model: opus because a tool that ends other processes is repaired and two rounds of repairs each left a new fault.
Decision: whether the end-time guard on background loops goes into Round 13 as it is; nothing merges before v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Base: 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00 on refs/heads/handoff-wip/r13-loops-end. No pull request.
The findings: RESULT.md on refs/heads/probe/pre-t-review-r13-loops-end-2 (ce5df1049de44399cea4f3ed370e75f0b3160acc). Read it whole, with its harnesses. Repair N1 to N5 and the note of its section 5:
- N1: the fixture holds what `checkout_fresh` needs, and the check proves the stub child ran.
- N2: a reading that fails while a train runs is logged and read again; only a head read as moved, an end time read as passed, or a stated number of failures in a row ends it.
- N3: refuse `--pinned-head` beside `--lease FILE`, or watch both; take the simpler.
- N4: never signal a number that may belong to another process: compare the parent before each signal, forget a child once it is reaped.
- N5: one check for each refusal named there, each red with the refusal removed. If a refusal has no reason to exist, delete it and say so: fewer conditions beat more checks.
- Section 5's note: the grace after a sleep is long enough for an owner to renew; state the figure and its reason.
Simplify where the repair allows it. macOS bash 3.2; no GNU-only timeout or setsid. Then the reviewer's replays again, all rows at both heads, and the self-tests of the changed files as separate parallel jobs; keep single commands near a minute where they can be split.
Your result refs are exactly refs/heads/handoff-wip/r13-loops-end (commits on the base, or on its tip) and refs/heads/probe/pre-t-fix-r13-loops-end-3 (RESULT.md, first line INCOMPLETE until done). Facts about code and tools only.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-loops-end-3`