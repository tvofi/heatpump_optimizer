Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m1-delta

Model: opus because it reviews the last unreviewed parts of a merge that repairs a red main
Decision: whether pull request #5029 merges at head 897ad68493c99734f24491af63b52992f74ad281.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Role: dev/governance/roles/fix-review.md. You wrote none of this. Head: refs/heads/handoff/r12-g2-g1-joined. Main: 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.
Already reviewed, do not repeat: the taking back of #5026's search in custom_components/ (refs/heads/probe/pre-t-review-g1-9a5c29e5, RESULT.md: sound, two claims and two drift claims owed).

Review what is left:
1. The join: `git diff 5f85c2f174 897ad68493` against the G1 head 9a5c29e58e and the G2 head 7444da3276. Is every hunk in one of the two or in the four commits a5b4956115..897ad68493? Did the merge drop, double or bring back anything (it did so twice before in this round)?
2. G2's own part: the closures, the pump lockouts in OFF and external control, and whatever else its commits claim. True and tested?
3. tests/features_model.py, the repair of #5026's damage: does each rewritten check state what the check stated before #5026, and does it fail when the behaviour is broken? One mutant per changed check. Run the script whole.
4. tests/golden/claimed_drift.txt: `python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1`. Are the two numbers and the stated reason true, is the claim that they move identically against 2ac50c3b08 true, and is nothing else unclaimed? Was it right to drop the claim `config_flow`?
5. tests/optimality.py, structure.py, harness_headers.py, closure.py no-copies, whole.

Publish early and often to refs/heads/probe/pre-t-review-m1-delta, RESULT.md, first line exactly `Fix review: approve 897ad68493c99734f24491af63b52992f74ad281` or `Fix review: changes needed <same>` or INCOMPLETE. Then findings, worst first, each with file:line, how to see it and `Carry: #<number>` or `Carry: dismissed: <reason>`; every command with return code; what was not covered. No push elsewhere, no comment on GitHub. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m1-delta`