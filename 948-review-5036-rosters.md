Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-5036-rosters

Model: opus because every review runs on it; the change is two data files.
Decision: pull request 5036 merges, and the tools that read the roster on main follow round 13.

tvofi/heatpump_optimizer, full history, every head and tag; read dev/governance/roles/fix-review.md and dev/governance/rules/finding-propagation.md at main. Pull request 5036, head 47e660a4e134600764692d72d812a4c1d22dceee, base main at d04c3bef186f3f4df0bc8d4eead12773a32b869c.
1. The diff is the two roster files; wave-r12-groups.json equals 4600f0adf5, wave-r13-groups.json equals e2c301b2585396294012c663edca99249f59fd44 (branch handoff/audit-r13-roster).
2. No open work is lost between them: every carry, issue and finding of a group open in round 12's roster stands in round 13's, once, with its text. Compare by script, print what differs. A carry marked done in round 12 may be absent.
3. The edges: no cycle, no edge to a group in neither roster; product groups wait for R13-ARCHITECT-PLAN; the order between moved groups is not lost where it still matters (505 edges to finished groups were dropped: prove those groups are finished).
4. The tools that will now read round 13 from main (roster_lib.py's choice of the newest roster, brief_lint.mjs, plan_audit.py, prepr.sh, stamp.py, carry_audit.py, pr-contract): run their read-only entry points on the joined tree; name one that breaks.
5. The body's claims, by its own commands. No personal data and no opinion in the files.
RESULT.md on refs/heads/probe/pre-t-review-5036-rosters, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`; each note ends with a Carry line. No comment on the pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-5036-rosters`