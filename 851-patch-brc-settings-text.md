Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# patch-brc-settings-text

Model: opus because it decides how the options page must treat upgraded combi houses
Decision: the settings and text repair of Batch R + Combi, taken over as a patch by its builder.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi, frozen); base a5b4956115a9a399e00bf0a157b2f22779569653. The review is refs/heads/probe/pre-t-review-brc2-rest-820242c6, RESULT.md, with its harnesses.
Repair, with a test each that fails without the repair (show the mutant):
1. Finding 2: a combi answer that cannot work is refused again on the building page, all four rows of its table, and the reason is shown in every language; the house that later removes its valve too.
2. Finding 3: the maximum check must not lock the page of an upgraded house. Refuse only what this save makes worse; the text says what is true and names the temperature the tank needs. The outlet limit and the hot-water tank page: the same fault must be seen from there, as a refusal or as a note, whichever the approved design (R12-OWNER-COMBI-LAYERED) says; one rule in one place.
3. Finding 5 and every later finding on documents, help texts and translations: make each sentence true at this head. All six languages.
You own: config_flow*.py, strings.json, translations/, docs/, README.md, tests/config_flow.py, tests/generality_matrix.py, tests/doc_claims.py and the option tests. Not yours: the physics (zone_*.py, thermal_model.py, valve_store.py, optimizer.py, dhw_*.py), features*.py, guard_pins.py, golden claims. If a repair needs one of these, write it as a finding.
Run whole at the end: the tests you own, tests/validate.py, tests/entities.py, tests/layout.py, tests/setup_qa_render.mjs, tests/md_tables.mjs. PYTHONPATH=tests/hastub.

Publish early and often to refs/heads/probe/pre-t-patch-brc-settings-text: patch.diff (applies to the head with `git apply`), RESULT.md (first line `patch ready` or INCOMPLETE; per finding: repair, test, mutant; every command with return code and last line; what was not run). You will not review this batch. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `patch-brc-settings-text`