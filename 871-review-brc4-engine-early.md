Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc4-engine-early

Model: opus because it judges physics, control and the tests that pin them.
Decision: what the big batch's builder must still change before the frozen head's review, found while the last parts are being joined.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fetch the refs named below. No pull request, no push to any branch but your own result ref. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. The tree is a PREVIEW of the big batch (Batch R + Combi): d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc on refs/heads/probe/pre-t-brc-preview-1925, the four finished parts d49e6ad3a5, 42fc1106bf, ba0c4087f6 and 2508095016 joined on f24cf262ab. The frozen head comes later tonight and adds repairs of tests that stop part-way and the hot-water patch 905afe72cb; your result carries to it wherever the code is the same, so give file, function and commit with everything you state. You did not write any of it. Review only. Read dev/governance/roles/fix-review.md at main and follow it, except that this is an early reading: the verdict is given later on the frozen head.

Read 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc..d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc except ba0c4087f6 (another seat has the speed commit).
1. The reviews before you: probe/pre-t-review-brc3-engine-22fe976d (1beb83b3f7), 29615903d9, 16660ed448, 34dcc0f86c, 202aa470a2. For every finding that is not finding 1 (the missed hot water): cured, not cured, cured in one case only, with the finder's own harness at both ends.
2. Tests: which checks have gone or become weaker since 820242c65b, and is each gone for a stated and true reason? tests/guard_pins.py whole.
3. The lower-probe commit 42fc1106bf: houses with one probe, two probes, a combi store of each kind, a restart.
4. Lives of several days: a uniform store and a tank in tank, at -10, 2 and 7 C, against main: cost, hours under 45 C at the tap, rooms, warmest store, starts.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc4-engine-early`