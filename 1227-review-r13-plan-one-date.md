Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-plan-one-date

Model: opus because the closing date the owner reads is worked out by this code.
Decision: whether R13-PLAN-one-date merges.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main). No fix verdict exists yet, only design reviews: a full review.
- Head 8d7ef269265ebc88de77dc1f2b4eafc6a78b18d5 on refs/heads/handoff-wip/r13-plan-one-date-2 against its merge base with origin/main. Group entry: refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json. Design verdicts: refs/heads/probe/pre-t-review-r13-one-date*, -v2, -v3.
- Is there one closing date, one owner for it in the code, and does every page and tool read that one? Look for a second place that works one out.
- Known gap: the group's list asked that the plan page's two forecast dates be brought into the tree and scored at the tag v12.0.0, the dates staying in round 13 only if they held. The branch computes its own closing date instead. Is that the better answer, does something still need those two, and is the date here scored against rounds 11 and 12 in any way? If not scored: how wrong would it have been at three dates of round 12?
- The builder's papers are on refs/heads/probe/pre-t-fix-r13-plan-one-date (BODY.md, TITLE.txt, RESULT.md).
- Policy and release tools bind every later release: read the code for a stamp that stops half way, a re-run, a release that is no trial, a tag that exists already; a mutant of your own per changed rule; each tool's self-test at both ends.
- entities.py and doc_claims.py whole at the exact head before "merge": the builder's runs count as named in RESULT.md, else run them.
- Result: RESULT.md on refs/heads/probe/pre-t-review-r13-plan-one-date, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`, at most 35 lines; blocking findings first with the command that shows each; a `Docs:` line; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the branch, plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply, never in a pushed file. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-plan-one-date`