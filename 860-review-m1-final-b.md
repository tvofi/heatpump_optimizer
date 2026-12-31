Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m1-final-b

Model: opus because it is the independent approving review of the head that merges
Decision: whether pull request #5030 merges at its final head.

tvofi/heatpump_optimizer, full history. Read dev/governance/roles/fix-review.md first; its verdict form binds. You review a DIFFERENCE only: e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (refs/heads/fix/r12-main-repair, pull request 5030) against 897ad68493c99734f24491af63b52992f74ad281, which is approved (probe/pre-t-review-m1-delta @ 5aa9abccdd). An earlier seat measured beforehand: probe/pre-t-review-m1-final holds its harness and results; use them, check what you use.
Expected: one commit, test files only: patch.diff of probe/pre-t-m1-whynow-house @ 0091aa9afe to the letter; RUNNER_CONDITIONAL_5030 in tests/env_drift.py for valve_storage_low_target alone; a corrected sentence in tests/golden/claimed_drift.txt; a self-test in tests/entities.py; possibly structure_budgets.json. Anything else is a finding. No production file.
1. Is the house patch identical to the published one? Does the check still turn red under one of that ref's mutants?
2. Exemption: does it reach only this one fixture, do the four MAY_DRIFT_JUDGED_KEYS still fail on it, is every number in its text true (probe/pre-t-m1-skylakex @ 66dc22eb49: 68.604245 to 68.689075, +0.124 %; main across kernels 0.116 %), does it name the mandate, 'pending owner confirmation' and its removal condition? It must not call the move jitter or noise.
3. Run at the head, each with return code: features_surface.py, env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 under OPENBLAS_CORETYPE=SkylakeX (if the box has avx512f; say so) and =Haswell, no shared cache; entities.py, guard_pins.py, structure.py, comment_ratchet.py, closure.py no-copies, tools/audit/seat/tmp_paths.py --check, harness_headers.py.
Publish early and often to refs/heads/probe/pre-t-review-m1-final-b: RESULT.md whose first line is `Fix review: approve <sha40>`, `Fix review: changes needed <sha40>` or INCOMPLETE. No comment on GitHub, no other ref. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t-review-m1-final-b`