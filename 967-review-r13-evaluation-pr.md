Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-evaluation-pr

Model: opus because the lead entered the owner's answers itself, and every later seat takes them as rulings.
Decision: round 13's start evaluation merges, the first of four conditions for the finders.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fix-review.md at main. Head 33e2da68713ca20c1ddd967d29b511bd2b4ebfea (refs/heads/handoff-wip/r13-evaluation), BODY.md on refs/heads/probe/pre-t-open-ready-evaluation-r13. The evaluation itself was approved at 39df9e3498359090889f76c38d31ca8b4080880b (refs/heads/probe/pre-t-review-evaluation-r13): read only what came after.
1. dev/audit/yardstick/round13/EVALUATION.json against 39df9e3498: only `reviewer`, `review` and each card's `decision`, `ruling`, `gates_finders` differ. Each ruling against the lead's log of the answers, below: the quoted words the same, nothing in quotation marks that the owner did not choose, the lead's own words outside them.
2. tests/closures.json: the three scripts, and nothing else moved. Classified as rounds 11 and 12 did.
3. check_scopes.py --round 13: no gap. 4. The body.
Nothing personal on origin: if you find such a point, write only that there is one for the owner.
RESULT.md on refs/heads/probe/pre-t-review-r13-evaluation-pr, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No attribution lines.

## The lead's log of the answers

## 2026-12-31, the 18 cards of round 13's start evaluation (39df9e3498), asked one by one in the lead's session
- E13-BUNDLE: "Yes, but they should also use all diagnostics files we have from issues as well"
- E13-D16-LEDGER: "Yes (Recommended)" (a prompt paragraph)
- E13-D12-LEDGER: "Yes (Recommended)" (levels only)
- E13-COVERAGE-SHORT: "Yes (Recommended)"
- E13-TOKEN-LEDGER: "Yes (Recommended)" (a prompt line, one trial job first, no refusal of a handoff)
- E13-FINDER-RECORDS: "Yes, with tool change" (part 3 of the card included)
- E13-ESCAPE-FIELDS: skipped, NOT decided (a skip is not a yes)
- E13-PRODUCT-GREEN: "No" (no full run on the merged result required before a production merge; R13-GATE-one-door is not to add it)
- E13-CAUSE-PER-BUG: "Yes (Recommended)"
- E13-OPEN-AT-BASELINE: "Yes (Recommended)" (to R13-ARCHITECT-PLAN; the 7 and the 5 first)
- E13-HELD-OUT-CHECKS: "Yes (Recommended)" (ten, five each side)
- E13-CARD-AFTER: "Yes (Recommended)"
- E13-GATE-RED-CAUSE: "Yes (Recommended)"
- E13-ROUND-METRICS-CLOSED: "Yes (Recommended)"
- E13-T-band_model_gap: "20 % (Recommended)"
- E13-MERGE-GROUP-LINK: "Yes (Recommended)"
- E13-RULE-LINK: "Yes (Recommended)" (CLAUDE.md, AGENTS.md no class; the other two linked)
- E13-ROLE-CLAUSES: "Yes, do it now" (against the evaluator's defer)
- E13-ESCAPE-FIELDS: skipped twice, then "Show me the last cards and show your seven claimed issues as additional cards with more context": asked group by group
- E13-ESCAPE-FIELDS, asked item by item; "Yes, missed bug (Recommended)" for: R12-OWNER-POWER-SWITCH-ON-STOP (D16), R12-OWNER-EMITTER-CONDUCTANCE with P2 and P3 once (D2), R12-OWNER-SLOW-DEVICE-FALLBACK (D9), R12-OUTSIDE-REPORT-LEARN-WHY (D17, outside), R12-OWNER-PLATINUM-STRICT-TYPING (D10), R12-OWNER-DISINFECTION-CYCLE (D17). R12-OWNER-COMBI-LAYERED for issue 4942 (power limit, v11.3.0): "Yes, missed bug" against my "No"; its option read "Choose this if you or an outside user noticed it first". The others on the card's list: new features or process work.
- Cards 17 and 18: "Yes, both are right"
- E13 rulings entered on eval/r13 e5585be6e2; open-ready-evaluation-r13 queued
- HA_TYPING_AUTOMERGE only after PR 3 (N1, N3 of 550f85665e) is on main and the trial run is read


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-evaluation-pr`