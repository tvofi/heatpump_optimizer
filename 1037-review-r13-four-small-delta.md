Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-four-small-delta
Model: opus because a fix review is adversarial judgement.
Decision: whether the merge verdict on the four small faults carries to the pinned head.

Delta review by dev/governance/roles/fix-review.md. Reviewed before with verdict merge: `19c40b7126bc0add9fa9bcfa375561e59991ea34`. New head: `d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0` on `refs/heads/handoff-wip/r13-four-small-faults-pins`. Judge only `git diff 19c40b7126 d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0` and whether the earlier review's findings stay settled: production is said to be unchanged; two boundary checks in tests/features_inputs.py; mutation ledger rows removed, moved and added.
1. custom_components byte-identical between the two commits.
2. The new checks go red on the one-line boundary mutant they name (both functions), and on no unrelated one; plausible_kw and read_flow_kg_s.
3. Each removed ledger row names a site that no longer exists; each added row's killer really kills it (run a sample of at least 6, drawn by a stated rule); `mutation_table.py --scope changed --max 0` accepts.
4. The body on `probe/pre-t-repair-r13-four-small-ledger` is true at the new head.
`RESULT.md` on `refs/heads/probe/pre-t-review-r13-four-small-delta`: first line INCOMPLETE until done, then `Fix review: merge d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0` or `Fix review: request_changes d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0`, then the findings with their commands. Run long scripts in the background; batch them. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-four-small-delta`