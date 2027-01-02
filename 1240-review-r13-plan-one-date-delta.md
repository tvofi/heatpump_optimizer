Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-plan-one-date-delta

Model: opus because every fix review runs on opus.
Decision: whether R13-PLAN-one-date can merge.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), delta only: `git diff 8d7ef269265ebc88de77dc1f2b4eafc6a78b18d5 74f122bce75c41f5c5979000f3792a7c88b48a62` on refs/heads/handoff-wip/r13-plan-one-date-d, and the findings of refs/heads/probe/pre-t-review-r13-plan-one-date RESULT.md. The builder's account: refs/heads/probe/pre-t-fix-r13-plan-one-date-d.
- Is each of the four blocking points closed by what runs, not by text? Plant each old fault again and see a check go red.
- The builder names what was not run (scoped gate, prepr, the rest of r10_plan_page_mutants.py): run the scoped gate and the mutants.
- entities.py, doc_claims.py and structure.py (and features.py where tests/features.py or product code changed) whole at the exact head, each with exit code 0 and its count line, before the word merge.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-r13-plan-one-date-delta, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Send each blocking point to the result the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the branch under review, plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-plan-one-date`