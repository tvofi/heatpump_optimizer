Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-help-page

Model: opus because the page decides what an owner is told when the heating misbehaves, in every kind of house.
Decision: whether the design may be handed to builders (`Design review: approve <sha>` or `revise`).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on design.md at c5546f3d506 (refs/heads/design/r13-help-page) with spike/. Ground: d3371c25c8. No production code, no pull request. Your result ref is exactly refs/heads/probe/pre-t-review-r13-help-page; RESULT.md at its root, first line INCOMPLETE until done, then the verdict line.
1. Take six real complaints from the closed issues of this repository (house too cold, no hot water, pump runs at a high price, pump does not start, bill higher than expected, nothing happens after a restart) and walk each through the page as written: does it reach the cause that the issue turned out to have? No reporter's name or address in your result.
2. 50 checks: which never change what the owner does next, or say the same as another? Propose the smallest set.
3. For each kind of house in dev/governance/dimensions/D12.md: no check may raise a false alarm, and one that does not apply must say so. Try at least radiators without a tank, a separate tank, layered, uniform and tank-in-tank combi, two zones, wood boiler.
4. "Could not be told": is a missing reading ever shown as fine?
5. The copied report: read what is in it. Anything that identifies a home or a person is a finding; write only the field's name.
6. Administrators only: what does an ordinary member of the household see instead? Is the restriction needed, or could reading be open and only the report restricted?
7. Languages: the tree has five besides English; the note is right and the order was wrong.
8. The seven steps: does each stand alone in a release, and do they collide with the removal of the assistant or the zone work?


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-help-page`