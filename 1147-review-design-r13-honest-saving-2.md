Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Design review, second round: R13-HONEST-SAVING
Model: opus because it judges what a household is told about its money
Role: design reviewer (dev/governance/roles/design-review.md at origin/main). Note and prototype: refs/heads/design/r13-honest-saving at 891bd3afc2ad720b8c82818fc37aad4ab9b4fe07. First review, which returned it with one point: refs/heads/probe/pre-t-review-design-r13-honest-saving at 25fa82a8288d2549ab94554c6059b86923eeb3f5.
Delta only: git diff 25fa82a8288d2549ab94554c6059b86923eeb3f5 891bd3afc2ad720b8c82818fc37aad4ab9b4fe07, and whether the one point is settled: the cap on cooler rooms is min(comfort_sek, max(fewer_kwh + stored_sek, 0.0)), the reason fits both kinds of house, a failing test has stored heat above zero. Run your own hand.py again at both ends. Look hard at the designer's weakest point: on a small pump cooler rooms can show again when the house has cooled down; say whether a person is misled by it and whether the sum still adds up. Ruled by the lead: the fourth line, "Less electricity", may be shown; do not reopen it.
Result: RESULT.md on refs/heads/probe/pre-t-review-design-r13-honest-saving-2, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`, at most 30 lines, each note with a Carry. Push INCOMPLETE within ten minutes. No comment on GitHub, no pull request, no machine path, no opinion on anything but code and text.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-design-r13-honest-saving-2`