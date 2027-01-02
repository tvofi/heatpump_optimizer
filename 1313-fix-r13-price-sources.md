Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-price-sources

Model: opus because prework; both bases are approved or one small repair from it.
Decision: R13-PRICE-SOURCES: Home Assistant's own Nord Pool and a price sensor without a unit.

Role: fixer (dev/governance/roles/fixer.md at origin/main). The group's row in the roster (handoff/audit-r13-roster) with its three carries; the prework with scripts: refs/heads/probe/pre-t-poc-r13-price-sources (its answers 1 to 5 settle how). Base: 3964a994e2f81138dda558ebde94f7f15356d5df (handoff-wip/r13-seam-feeds-2) merged with 94c26a12f483601548fd569f0e57822ca9e401bb (handoff-wip/r13-settings-table); another seat repairs one point of the feeds (a made-up forecast that outlives its reading): do not touch that.
- Ask in the cycle, only for a delivery day not held, tomorrow from 12:45 Oslo time; the raw answers are kept, not the rows; what is known is never replaced by less.
- The attribute names of other integrations are one table read by one reader, and apply to the chosen price sensor only, in the plan and in every download.
- A price sensor without a unit: setup asks once and never guesses from the size. An already set-up home keeps working unchanged: prove it by a stored entry from v12.0.0.
- Carries: MXN, TRY and ZAR bounds not below their level, with a test for every currency; the two defaults sized for kronor (45 per kW, flat price 1.0) said and shown in the home's own currency.
- Each of: service down, half a day known, change to and from summer time, quarter and hour prices, negative prices, currency and VAT changed while running.
- Push code to refs/heads/handoff-wip/r13-price-sources with BODY.md. Scoped gate once at the final head.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-price-sources`