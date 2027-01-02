Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-gate-1a

Model: opus because the programs changed decide every merge.
Decision: whether round 13 can start with one way to merge.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Base: main dfbf802919. Preparation for round 13: no pull request, nothing merges before v12.0.0. Follow dev/governance/roles/fixer.md at main.
Approved basis: DESIGN.md at 1e94f8dacc7a22fa4bd5a1ea9a74fde42fad1972 (refs/heads/design/r13-gate-three-v3) and its review df38685aa125e3d61aaf1e17179fdef65dbf2ab6 (refs/heads/probe/pre-t-review-r13-gate-three-v3).
Your result refs are exactly refs/heads/handoff-wip/r13-gate-1a, refs/heads/handoff-wip/r13-gate-trial (each on main, independent of the other) and refs/heads/probe/pre-t-build-r13-gate-1a (RESULT.md, first line INCOMPLETE until done).
1. Step 1a of the review's smallest cut: the old way to merge goes (Appendix C, first part), with its callers, its guide page, its sentence in dev/governance/roles/standing-merge.md and its rows in the instrument lists. Every merge call that is left reads a green gate; the review's question 4 lists them, tools/audit/seat/merge_pr.sh:654 included. List what a lead can still do by hand when GitHub itself is down, as a question for the owner, not as code.
2. Step 2: the smallest trial as approved: the kind "record", two SHADOW lines, nothing decides.
Tests that fail before and pass after; the self-tests of every tool touched; policy_lint, brief_lint, entities.py whole; exact rc and last line. Nothing about step 1b, 4 or keys.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-gate-1a`