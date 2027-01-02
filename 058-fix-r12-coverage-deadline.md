Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-coverage-deadline

Model: sonnet because the cause is measured and the change is small, with a check.
Decision: whether the coverage lane can finish in the final full run of round 12; its result goes into the records merge (M4) before the tag v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fixer contract dev/governance/roles/fixer.md at main. Build on refs/heads/handoff-wip/r12-coverage-deadline, from origin/main. No pull request. First line of RESULT.md is INCOMPLETE until done; checkpoint after each part.

Measured on main, job `tests / coverage`, step "Measure the tree": 84f71d78 passed after 61.9 minutes; 1e387fe8 (70.0) and dfbf8029 (66.0, job 163460047107) ended with exit code 124, the step's own deadline; 8d240c4f was cancelled at 92.5. `tests / coverage-ratchet` then has no measurement and is red as a consequence. The deadline is `tests/host_probe.py --deadline-minutes --base 60 --ceiling 130 --fallback 90`, in .github/workflows/tests.yml; the job's outer limit is 135.
1. How long does a whole measurement take now, script by script, and what was still missing at the deadline? Use the jobs' logs and the artifacts ci-metrics-coverage (`gh` read-only, or the public API), and one run of `tools/coverage/coverage_tree.sh fast` in the cloud at refs/heads/probe/pre-t-brc-preview-1925 (d3371c25c8), which carries the coming code; report the machine's probe time beside it.
2. Did the two runs measure every script because the base's stored data was not trusted, though the diff could have reused it? If a stored entry should have been used and was not, name the reason and repair that first: it is the better cure.
3. If the whole measurement honestly needs more than the base allows, set base (and if needed ceiling and the outer limit) from the measured time with the margin the existing comment uses, and correct that comment. Nothing is left out of the measurement, no script is skipped, no coverage floor moves.
4. The checks that read this workflow (tests/entities.py, the workflow linters under tools/ci and tools/policy) with return code and last line.
RESULT.md: the table of times, the cause, the diff, and the expected time of the final run on a slow runner.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-coverage-deadline`