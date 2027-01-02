Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-thermostat

Model: opus because it turns a person's word at the thermostat into what the pump does, for the next release.
Decision: whether R13-THERMOSTAT is built as approved, ready for its final review.

Role: fixer (dev/governance/roles/fixer.md at origin/main). Base: refs/heads/handoff-wip/r13-timed-wish-2 at 398e8a0072990a190b066073cb9b76f2d8335a6f (the review allows this group to start on it; two small repairs follow on refs/heads/handoff-wip/r13-timed-wish-3: merge that head in before your last runs). Push to refs/heads/handoff-wip/r13-thermostat.
- Design approved: e98edfe96291 on refs/heads/design/r13-thermostat* (find the exact ref with ls-remote), its review and notes on refs/heads/probe/pre-t-review-design-r13-thermostat* (the newest). Build that, in its order.
- Decided by the owner (answer A): a turn of the thermostat without an end lasts the rest of the day or of the night, as the card's buttons do, and the card offers Always.
- Failing tests first, one per promise of the design; null control: no house where nobody turns the thermostat moves, over the golden scenarios and your own sweep.
- One source of truth: limits, steps and modes of the climate entity are read from their owner; the card reads what the integration publishes and types no number of its own.
- Text a user reads says what the code does, in strings.json and every language file. The card work of R13-CARD-HOUSE runs on refs/heads/handoff-wip/r13-card-house-wip: keep your change in the card small and name the places.
- Whole: what your change reaches, by tests/closures.json. BODY.md, TITLE.txt, RESULT.md (at most 25 lines, first line `Fix done: <40-hex>` or INCOMPLETE) on refs/heads/probe/pre-t-fix-r13-thermostat.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-thermostat`