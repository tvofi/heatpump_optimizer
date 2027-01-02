Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-three

Model: opus because a wrong refusal or a wrong pass in this gate reaches every merge of round 13.
Decision: whether the design may be handed to builders (`Design review: approve <sha>` or `revise`).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on the note DESIGN.md at 0ac72c6c018 (refs/heads/design/r13-gate-three) with its spike/ folder. No production code, no pull request. Your result ref is exactly refs/heads/probe/pre-t-review-r13-gate-three; RESULT.md at its root, first line INCOMPLETE until done, then the verdict line.
Look hardest at:
1. The rule per required name: "the newest attempt that ended by itself decides". Find a sequence of real check runs (re-run, cancelled after a red step, two runs at one head, a job skipped by scope) where it says green and should not, or red for a healthy merge. Re-run spike/replay.py yourself and try your own perturbations.
2. `gate` waiting for other runs while a gate-only run is asked for: is the answer shown to work on GitHub, or only argued? The note itself says re-running a cancelled run's gate is not proven. What is the smallest trial that proves it, and who may run it?
3. Writer is not reviewer: no writer is recorded for past pull requests, so the ten replays could not be run. What must be recorded from now on, by which tool, and is a missing row a refusal without blocking every merge on the first day?
4. A record for a cloud seat: is one drawn script enough against the 26 records without logs of 28 to 30 December?
5. The order test-box, writer-reviewer, one-door, with the old way deleted last: is there a day on which both ways are open, or neither?
6. Simplicity: which program, field or rule could go without letting a replay through?
Anything about keys, tokens, admin rights or ways round the present gate: write only "one point for the owner" and stop there.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-three`