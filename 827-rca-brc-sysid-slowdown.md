Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-brc-sysid-slowdown

Model: opus because an engine replacement made a learner 15 times slower and the cause decides the repair
Decision: whether Batch R + Combi's one engine is fast enough on a slow device, and whether the author's repair is the right one.

tvofi/heatpump_optimizer. Head 85255cf1e33cd19cdf69dc060c69cabedecd3052 on refs/heads/handoff/r12-batch-r-combi, base 1e387fe8b43698ca7b421966c7eeb04cf19b835d. Under the one engine, dev/audit/rounds/round4/D7/sysid_estimator_frontier.py runs about 15 times slower: the author counts 61,236 `simulate_nzone` calls per draw in `sysid._simulate_slab_path` and is replacing them by `simulate_trajectory_batch()`. Do not write that repair again.

1. Confirm the count and the factor, head against base.
2. Is the harness alone slow, or does the product call the same path while it runs? List every caller in custom_components of the engine that became slower (system identification, the learners, what-if, the solver), with calls per plan and per day, and the time head against base. The target is a small computer, see dev/governance/dimensions/D9.md.
3. Is the slowness one call's overhead, the number of calls, or repeated work? Profile one draw.
4. Would the batched path give the same numbers? Compare both on the harness's cases and on slab, radiator, several zones, combi and no tank. Name where they differ and by how much; null: the same path twice.
5. Name any other path the batch slows by more than 1.2 times that tests/stress.py and tests/cycle.py do not see.

No pull request, no comment, no push to any branch but your result ref. Setup: full history (`git fetch --unshallow --tags origin`), Python and modules as .github/workflows/tests.yml sets them, PYTHONPATH=tests/hastub. Measure alone on the box; count solver evaluations as well as seconds, since counts do not depend on the machine. Read dev/programme/RULINGS.md on optimizations first: simple, general, no special case, no size threshold, no budget raise, no check bent. Keep every run to what the question needs; run independent short ones side by side only when nothing is being timed. Publish after each step, INCOMPLETE until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.
Result ref: refs/heads/probe/pre-t-brc-sysid-slowdown, an orphan commit: RESULT.md (first line `harness-only`, `product-too` or `inconclusive`, then the cause, the tables, the limits, and what the author's repair must cover) and the harnesses.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-brc-sysid-slowdown`