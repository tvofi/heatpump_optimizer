Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc-physics-85255cf1

Model: opus because an adversarial review of tank physics and heat balances needs judgement
Decision: whether Batch R + Combi may merge, or goes back with code changes.

You are one of two independent reviewers of Batch R + Combi, tvofi/heatpump_optimizer. Yours is the physics; the other takes the solver. You did not write any of it. Follow dev/governance/roles/fix-review.md from main and CLAUDE.md; block on code, tests and harness, paperwork is a note. Do not push to the head, open no pull request, post no comment.

Head: 85255cf1e33cd19cdf69dc060c69cabedecd3052 on refs/heads/handoff/r12-batch-r-combi. Base: 1e387fe8b43698ca7b421966c7eeb04cf19b835d. Review `git diff 1e387fe8b4...85255cf1e3`: 49 production files, about 1,850 lines in and 3,335 out. It exceeds the size limit with tvofi's permission, on two terms: it goes alone, and it has two reviewers. So anything in it that belongs to neither the layered combi tank nor the one engine is a finding.

Read first:
- the design and its verdict: refs/heads/design/r12-owner-combi-layered at dad7d929e6, refs/heads/design-verdict/r12-owner-combi-layered at ce4fcc1881; refs/heads/design/r12-one-engine at 819eae91eb; dev/audit/rca/R12-combi-plan-faults.md;
- what it must deliver: the carries of R12-OWNER-COMBI-LAYERED, R12-SEAM-solver-tank-credit, R12-ONE-ENGINE, -P1, -P3, and of R12-CLASS-CLOSE-PRODUCT rows 4, 8, 27, 55 and 56, in dev/programme/rosters/wave-r12-groups.json on refs/heads/handoff/audit-r12-roster;
- dev/programme/RULINGS.md on combi tanks, simplicity and generality; dev/governance/dimensions/D2.md and D12.md.

Answer with numbers of your own, from your own harnesses, not the author's:
1. Energy: is heat conserved over the layered store, the coil, the valve and the zones, per step and over a day, also with a draw, a charge and a standing loss at once? Null: a store with no layers, no draw.
2. Does an installation WITHOUT a combi tank get the same plan as at the base? Any difference is a finding until explained. The batch changes shared files, so test separate tanks, no tank, floor heating, radiators, one and several zones.
3. Each carry above: built, partly or not, with file:line and the test that would turn red without it. Name carries the batch claims but does not hold. Rows 4 and 8 are about disinfection on a combi store: does a due cycle reach its target, or is the user told?
4. Hot water with a small group fed straight from the store in winter; rooms with two zones on a layered store; the pump's own start hysteresis.
5. Removed code: is anything deleted that another installation still needs? 3,335 lines go.
6. Special cases: every new threshold or branch owes a general physical reason.
7. An existing installation upgraded from v11.3.5 with stored combi settings: does it start, and does its plan change?

Known and being repaired by the author, not findings: sysid_estimator_frontier.py runs about 15 times slower through `_simulate_slab_path`; the comparison with the one live combi installation is still to be made, so your verdict cannot be a final approval at this head; the #5026 slowdown comes from the base. Cloud boxes run features_model, backtest and entities at this head: refs/heads/ciproxy/ciproxy-brc-*-85255cf1. Read them if they are there; do not repeat them.

Use only data in the repository and what is public in its issues. Name no household.

Publish to refs/heads/probe/pre-batch-r-combi-85255cf1-physics an orphan commit with verdict.md and your harnesses. verdict.md begins with one line, `approve-pending <head>` or `revise <head>`, then blocking findings (file:line, claim, measured number, how it fails, how to see it), then notes, then the carry table. Publish what you have after each of the seven, marked INCOMPLETE until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc-physics-85255cf1`