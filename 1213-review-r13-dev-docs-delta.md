Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-dev-docs-delta

Model: opus because every later seat follows these pages as written.
Decision: whether the developer docs merge today; they wait for nothing else.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), second round, the delta only.
- Reviewed head 763eb053d8c3 (request-changes, RESULT.md on refs/heads/probe/pre-t-review-r12-text-dev-docs-13, nine findings and notes). New head 1e6cf57f7fbf8eee350e545ae11f445fd44c98ff on refs/heads/handoff-wip/r13-text-dev-docs. Builder's RESULT.md, BODY.md, TITLE.txt: refs/heads/probe/pre-t-fix-r12-text-dev-docs-13 at f088f646a4ab.
- Each of the nine findings: read the page as it stands now against the code, tool or rule it speaks of, and say repaired or not. Where a sentence was shortened to fit a file's cap, name each duty it carried and where it stands now.
- Sentences new in the delta: each true at main 4a56951fdb79 (pull requests 5798 and 5800 merged since the first round)? Does anything main changed make an untouched sentence of these pages false?
- The points the builder names as not corrected (a ruling in HANDOVER, units in the architecture score's ABOUT page, two pages that differ from their tool): is the destination in the body right for each, and does any of them mislead a seat today, so that it blocks?
- RESULT.md on refs/heads/probe/pre-t-review-r13-dev-docs-delta, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`, at most 35 lines, blocking findings first with page, line, the sentence and what is true; notes each with `Carry: <live group>` or `Carry: dismissed: <reason>`; the contract's `Docs:` line.
- Normal effort, no helpers, no long runs: policy_lint (with --budgets), rules_sync --check, brief_lint and tests/doc_claims.py once. Push INCOMPLETE within ten minutes, with STATE.md; PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the branch, plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but text, code and measurements. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-dev-docs-delta`