Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-l1-partb-6714408a

Model: opus because it is an independent review that decides a merge into the closing round
Decision: whether L1 part B may join the late repairs (M2) as it stands.

tvofi/heatpump_optimizer, full history. Read dev/governance/roles/fix-review.md first; its verdict form binds. Head 6714408ab1130e389cd39c3db30268efe2f6d3bf (refs/heads/handoff/r12-l1-partb), base a5b4956115a9a399e00bf0a157b2f22779569653. An earlier form, 4bbe6752, was reviewed at probe/pre-t-review-l1-4bbe6752 @ 96925bc1a0: verdict changes needed. This form drops part A (disinfection behind a direct slab, moved to round 13) and claims to cure the rest.
1. Is part A gone without a trace: code, texts in six languages, documentation, tests, mutation ledger? Nothing may describe or call it.
2. Each finding of that review: cured, moved to round 13 with its reason, or open? With the reviewer's own harness.
3. Product lines that remain (coordinator.py, sensor.py, topology.py, services.yaml): what does a user see change? Does topology.py's 72 lines belong to a named finding, and does any known house's picture change wrongly? Card states: run plan_view.py, then card.mjs and card_drift.mjs.
4. tools/audit/seat/closeout.py decides whether round 12 may close: its self-test, and three planted faults of your own that it must refuse.
5. Texts: true against the code, plain, alike in the six languages; no opinion about people, no wording about who wrote it.
6. dev/audit/harnesses/r11_honest_starts_runs_mutants.json changes 624 lines: only formatting, or content? Who reads it?
7. Will it join refs/heads/handoff/r12-late-repairs (fe8fa4f60fc878a3f49cb28bae8e34de30d080ef), refs/heads/handoff/r12-safety-s0 (65093fe1b9a0b1dabfd2a862e85faad79f1d7961) and 897ad68493c99734f24491af63b52992f74ad281? git merge-tree each; name conflicts and silent contradictions.
Run whole with return codes: entities.py on head AND on base (the author calls three reds the box's own; an earlier claim of that kind was false), doc_claims.py, features_actuation.py, features_surface.py, guard_pins.py, structure.py, config_flow_steps.py, node tools/policy/policy_lint.mjs.
Publish early and often to refs/heads/probe/pre-t-review-l1-partb-6714408a: RESULT.md whose first line is `Fix review: approve <sha40>`, `Fix review: changes needed <sha40>` or INCOMPLETE; findings worst first, with number, how to see it, smallest repair, carry. Placeholders for home and temporary paths. No comment on GitHub, no other ref. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t-review-l1-partb-6714408a`