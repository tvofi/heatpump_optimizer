Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r12-owner-setup-tests

Model: opus because these tests decide from now on whether a feature is safe for every kind of house.
Decision: whether R12-OWNER-SETUP-TESTS merges.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), first review, head 1ade50c94c747bd4c34e27a1158faa7b4cba4deb on refs/heads/handoff-wip/r13-owner-setup-tests. Papers: refs/heads/probe/pre-t-fix-r13-owner-setup-tests-c or -owner-setup-tests (RESULT.md, BODY.md). Base: 4e684befd1, f6e6776b98, main c28f5f7ed9; no production file changes. The owner's ruling of 24 December in dev/programme/RULINGS.md (no feature may hurt any setup) is the measure.
- Does it find what it claims? Plant six faults of your own in production code, each hurting one kind of house (a wrong command, a hold not given back, a zone too cold, a setting that is ignored, a day on the wrong clock, a feature worse than off); which does a night find, and what does it print?
- Does it cry wolf? The same night twice on one tree; another machine; the houses whose plan cannot differ.
- What is not covered: is the printed list true, against the setting list and device list of the tree?
- It stands on the solve record (4e684befd1), which has moved to 393ba9020ca8: can it merge without it, on main alone? Name what would have to go.
- Cost: nothing added to the required gate; a night ends within its job's limit on GitHub's runners.
- entities.py, doc_claims.py, structure.py and the scripts it changes whole at the exact head, exit code 0 and count line.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-r12-owner-setup-tests, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-owner-setup-tests`