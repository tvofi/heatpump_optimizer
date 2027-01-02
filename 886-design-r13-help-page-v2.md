Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-help-page-v2

Model: opus because each row tells an owner whether something is right, and a wrong "fine" is worse than no page.
Decision: the second version of the design for the troubleshooting page.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation, nothing merges before v12.0.0. Follow dev/governance/roles/designer.md at main. Never production code, no pull request.
Start from c5546f3d506 on refs/heads/design/r13-help-page (design.md, spike/) and its review, d3515810e8 on refs/heads/probe/pre-t-review-r13-help-page (RESULT.md, read all of it). Ground: d3371c25c8. Your result ref is exactly refs/heads/design/r13-help-page-v2; RESULT.md first line INCOMPLETE until done.
Answer all ten revise points, one line each: what changed and where, or why not, with a measurement.
Decided by the dispatcher:
- 28 rows, the review's set, unless a complaint of section 1 then loses its cause.
- "Fine" only with proof: each row names the key that shows its reading was read. The spike gets a test that takes this proof away from every row that can be Fine and must find no Fine, and one that runs every row on the six goldens and on a solved house of each kind in the review's section 3.
- Reading is open to every signed-in member, without entity ids and without fault text. The report, those fields and the buttons that open settings are for administrators. The owner has been told and may still change it: keep it in one place.
- Add a symptom for a restart ("nothing happens after a restart"), and `starts` under G.
- The report: whatever can name a home or a person is left out by a list of allowed fields, not by a list of forbidden ones.
- The review's six complaints again: at least the four that are not faults of the program must reach their cause; for the other two the page must not say Fine.
- Order of building: each step reaches an owner by itself; say how it stands to the per-room design (design/r13-per-room-r5), which also touches coordinator.py.
- No threshold of its own: a verdict exists only where the program has one.
Two pages for the design, the table after it.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-help-page-v2`