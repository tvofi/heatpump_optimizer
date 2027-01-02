Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# judge-brc-surface-optimality

Model: opus because it decides whether worse plans or old tests make these scripts red
Decision: what must be repaired in Batch R + Combi before it can merge.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi, frozen); base for both scripts: 897ad68493c99734f24491af63b52992f74ad281. The batch replaces the physics by one engine for any number of zones (R12-ONE-ENGINE) and models the combi tank in layers (R12-OWNER-COMBI-LAYERED). Logs of the head: refs/heads/ciproxy/ciproxy-brc-820242c6-gate1 (002 features_surface, 011 optimality). PYTHONPATH=tests/hastub, GOLDEN_MODE=drift, GOLDEN_REF=<base>.

1. tests/optimality.py, first and most important: it states how far a shipped plan may be from the best one found. For every red row: is the plan worse than the base's in the same house and prices, judged by BOTH models (score each plan with the old and the new engine), in kronor and in comfort? Or is a better plan now reachable that neither finds? Say which start or stop rule misses it. A new entry in _CERT_CLAIMS is allowed only for a gap that existed before under another name or costs less than the bar in closed loop; say the number.
2. tests/features_surface.py: per red check PRODUCT or TEST, with one number or sentence of your own. Cases: _unvalved_flows needs `dt`; the measured heat in a house of groups; the plant's weights; the set-up picture's diverter in combi houses; the exchanger answer. The approved combi design: refs/heads/design/r12-owner-combi-layered.
3. PRODUCT: root cause at file:line and a small general repair in product.diff. TEST: tests.diff, only these two files; each new check fails when the behaviour is broken, show the mutant; no tolerance loosened.
4. Both scripts whole with your diffs.

Publish early and often to refs/heads/probe/pre-t-judge-brc-surface-optimality: RESULT.md, first line `N product, M test` or INCOMPLETE; product findings first, worst first; the diffs, applying to the head with `git apply`; every command with return code and last line; what was not run. You will not review this batch. Other seats have features.py, features_model.py, features_dhw.py, features_plan.py, guard_pins.py, the settings pages and texts, and the speed. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `judge-brc-surface-optimality`