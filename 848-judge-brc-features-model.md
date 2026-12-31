Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# judge-brc-features-model

Model: opus because it decides, check by check, whether a new physics engine is wrong or an old test is
Decision: what must be repaired in Batch R + Combi before it can merge.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi, frozen); base: a5b4956115a9a399e00bf0a157b2f22779569653. The batch replaces the two-zone physics by one engine for any number of zones (R12-ONE-ENGINE) and models the combi tank in layers (R12-OWNER-COMBI-LAYERED). Your script: tests/features_model.py, yours alone. PYTHONPATH=tests/hastub, GOLDEN_MODE=drift, GOLDEN_REF=<base>.
About a dozen checks fail that pass on the base, then a crash (coordinator._replay_step is gone, line 15852). Heaviest: 'first-law energy balance closes across 2-day seasonal trajectories' (two zones without a valve, 0.0144), 'a colder room ends every buffer colder' (unvalved houses read 0.0), 'a lone step takes the ceiling's limits once', 'every one of the 144 D12 rows', '120 random houses step as they did, to the bit' (batch_euler), the reference thermostat and the sysid start state, tank_levels, the options-edit census. features_model.py also has a repair waiting for the base: patch.diff on refs/heads/probe/pre-t-features-model-red; apply it first and say what is left.

1. Run the script whole on both trees, keep the complete output. After a crash, cure only the crash and run on, until the end is reached. List every check that fails at the head and passes at the base.
2. For each: PRODUCT (the new engine or the combi model gives a wrong answer), or TEST (the check states something that is no longer true by design, or reads a removed name). Decide from physics and from the approved designs (design/ refs, the batch's commit messages), with one number of your own that shows it. An energy balance that does not close, a zone that does not feel its surroundings, or a changed answer in houses the batch promised to leave alone is PRODUCT until you have shown otherwise. Which real houses feel it, how much?
3. PRODUCT: root cause at file:line, and a repair in product.diff if it is small and general (no special case per house). TEST: tests.diff, only tests/features_model.py; the new check must fail when the behaviour is broken, show the mutant. Never loosen a tolerance to make a check pass; a tolerance may only change with a derivation of the rounding it allows.
4. Run the script whole with your diffs.

Publish early and often to refs/heads/probe/pre-t-judge-brc-features-model: RESULT.md with first line `N product, M test` or INCOMPLETE; findings on the product first, worst first; then the table; product.diff and tests.diff, each applying to the head with `git apply`; every command with return code and last line; what was not run. You will not review this batch. Other seats have tests/features_plan.py, tests/guard_pins.py and the speed of the one-zone batch step. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `judge-brc-features-model`