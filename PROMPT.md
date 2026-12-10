CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-p797-policy-half, at head 44bcd608243a2333aecde2f6be61460c67f2bc58. Never send push notifications. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-p797-policy-half
Fetch 44bcd608243a2333aecde2f6be61460c67f2bc58 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-p797-policy-half before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-p797-policy-half, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-p797-policy-half, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-p797-policy-half, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-p797-policy-half <body.md>`, which pushes refs/heads/handoff-body/r11-p797-policy-half; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-p797-policy-half`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-p797-policy-half names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-p797-policy-half and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-p797-policy-half and refs/heads/handoff-wip/r11-p797-policy-half-body.

Brief (snapshotted when this payload was rendered):
STANDING TERMS (identical for every repair seat this round; the per-PR task follows the line PER-PR TASK).
- Contract: dev/governance/roles/fixer.md and CLAUDE.md at origin/main bind you; read both first. Mandate 6893738184 (scope all) is in force.
- Identity: git user.name tvofi, user.email 70032254+tvofi@users.noreply.github.com. You push refs only (handoff/<topic>, handoff-wip/<topic>, handoff-body/<topic> via tools/audit/seat/handoff_push.sh / body_push.sh / bus.sh); never open, edit, close or merge a pull request, never post a comment, never touch the merge train, a ruleset or an approval.
- Start from the PR's live head, not from main: fetch it, then merge origin/main with tools/audit/seat/remerge_main.sh when the task names a conflict or a stale tree. A conflict resolution keeps both sides' intent; never delete working functionality to make a merge or a check pass.
- Budgets: never loosen a *_budgets.json cap quietly. If only a raise is sound, record the payments tried and the archscore dS in the body's `## Raise justification` (CLAUDE.md rule 2, mandate scope all).
- Golden fixtures are claimed, not re-recorded (CLAUDE.md rule 3). Never touch VERSION, the manifest version or RELEASE_NOTES headings.
- If tests/closures.json moves, re-derive with ./tests/derive_closures.sh --single <script> only; never a full derive.
- Proof: scoped prepr (GATE_SCOPE=auto) is enough; CI is the authority. Null control for every claim: the PR's own tests and main's tests both pass at the tree you hand off.
- Body: update the PR body so it names every red check under `Red checks` and every finding item has a valid `Carry:`; push it with body_push.sh under the same topic as the code.
- Comms: heartbeat a handoff-wip/<topic> push at least every 45 min while working; if re-fired, resume from the refs a previous seat left under your topic.
- Before handoff (coordinator, 2026-12-09 20:45Z; first-pass yield 0.58 against the 0.6 bar): run `python3 tests/mutation_table.py --pin-killed --base origin/main` and the 40-word sentence check on tests/features_plan.py (tests/doc_claims.py's comment ratchet), and commit what they pin or shorten.
- Hand off: push handoff/<topic> + handoff-body/<topic>, then stop. Report the handoff sha, the files resolved and the checks you ran in your final message.

PER-PR TASK
# Task: P797's policy half, its own pull request (one sentence each in fixer.md and fix-review.md)

Orchestrator decision under mandate 6893738184 (2026-12-10 00:24Z, triage r3 accepted). P797 (the batch file dev/programme/triage/r11-fold-in.md, landing in its own record PR; text below) accepts R11-INSTR-PREHANDOFF-CHECKS and says: "The policy half, one sentence each in fixer.md and fix-review.md, is a separate owner-approved pull request whose author prints the --budgets row for both."

Write that policy half: one sentence in dev/governance/rules-adjacent role contract dev/governance/roles/fixer.md (a fixer reads the scoped prepr's D12 matrix check line and the changed instrument's bare self-test line before handoff, and answers each in the body) and one in dev/governance/roles/fix-review.md (the reviewer checks the body answers both lines). Use the exact step names the group's brief (R11-INSTR-PREHANDOFF-CHECKS, attached JSON) gives; if the steps are not yet on main, word the sentence so it binds once the steps print, without naming a line that does not exist. Print the ratchet --budgets row for both files (tools/policy or tests/structure.py budgets the corpus; ratchet-budgets.md) before and after, and keep every cap: a raise is not allowed here. Regenerate .claude/rules and .cursor/rules if the generators require (node tools/policy/rules_sync.mjs --check). writing-for-agents.md binds every sentence; no opinions. Body per the PR template, policy change stated as policy ("this changes what a seat must do"), the owner's approval is the orchestrator's under the mandate at the verdicted head. Scoped prepr only. Push code to handoff/r11-p797-policy-half and the body through body_push.sh under the same topic. Do not open the PR. Push refs only through bus.sh.

P797 text:
## P797: a fixer's scoped prepr prints the D12 matrix check and runs a changed instrument's bare self-test

Verdict: ACCEPT, as the new group R11-INSTR-PREHANDOFF-CHECKS, size M, low priority, no
after-edge. A root-cause countermeasure on its own route (`defect-root-cause.md`); the bar is
not applied. By instrument: `prepr.sh` has 18 changes this round and its ruling at round end is
simplify; these two steps are the countermeasures, advisory, and change no existing step.

Source: the root-cause record for class-open on the D12 matrix (root-cause seat, 2026-12-06) and
its prototype checker; the D12-AXIS-PRECHECK proposal (2026-12-09); the root-cause entry
SCOPED-PREPR-SKIPS-INSTRUMENT-SELFTEST (2026-12-06).

Instances:
- Fix-review blocks reading class-open, axis d12 unenumerated, by day from the review refs'
  history: 12-05 5 (#4106 #3907 #4067 #4112 #4097), 12-07 1 (#4132), 12-09 4 (#4155 #4192 #4195
  #4201); 10 in five days. Three design-review revises on D12 groups in the same days are not
  counted: a fixer's prepr step cannot catch them. On 2026-12-09 class-open was 12 of 27 blocks.
- The record's cost per block: median 4.3 h to the next verdict; 34.8 h over its 7 blocks.
- The record's cost test: about 0.25 h a day for the check against about 14 h a day.
  Re-priced here at the five-day rate, crediting 2 blocks in 5 as the record does:
  2.0 a day x 0.4 x 4.3 h = 3.4 h a day of production lead time, 24.1 h a week.
- `python3 -I d12_matrix_check.py --self-test` on the prototype, 2026-12-10: passed, 0.11 s.
- The self-test entry: 2 uses, one on a critical-path pull request (#4132).
- `git grep -n "Row rule" origin/main -- dev/governance tools`: nothing; the countermeasure is not on main.

Cost: one M group, opus fixer and reviewer; one non-production merge; one new tracked file, which
the INERT prefix for `tools/audit/` in `tests/closure.py` already classifies, so no file an open
pull request edits is touched. No capped file in this pull request. The policy half, one sentence each in
`fixer.md` and `fix-review.md`, is a separate owner-approved pull request whose author prints the
`--budgets` row for both. 0.22 expected hotfixes; the steps cannot change prepr's exit status,
so a defect costs fixers a wrong line, priced at 2 h; the checker step runs under a hard timeout.

Binding: the group's brief. Until it merges the orchestrator publishes the prototype on a ref and
names it in the round note every fire carries.

Group JSON (R11-INSTR-PREHANDOFF-CHECKS):
{
 "lane": "C",
 "severity": "low",
 "fixes": [],
 "findings": [],
 "hot_files": [],
 "fixture": false,
 "owner_gate": null,
 "rca": [],
 "architect_note": "",
 "effort": "medium",
 "fixerModel": "opus",
 "reviewerModel": "opus",
 "model": {
  "fixer": "opus",
  "reviewer": "opus",
  "rca": null,
  "runner": "haiku",
  "record": "sonnet"
 },
 "after": [],
 "carry": [],
 "wave": 1,
 "group": "R11-INSTR-PREHANDOFF-CHECKS",
 "kind": "instrument",
 "class": "instrument",
 "size": "M",
 "source": "programme",
 "issues": [],
 "files": [
  "tools/pr/prepr.sh"
 ],
 "brief": "Low priority, parallel instrument group folded by the round-11 fold-in triage on the owner's order of 2026-12-09 (the last triage that folds instrument groups into the round; later ones go to round-end triage and round 12). It never delays a product or critical-path group: it takes a seat only when no product, critical-path, outside or hotfix group waits for one, its CI runs only when runners are free, it has no after-edge and no group may name it in after. The merge seat lands it on a train behind every verdicted pull request that counts against nonproduction_merges in tools/audit/machinery_ratchet.py, hotfix and record first, and behind every verdicted production pull request; it never takes a slot a hotfix or a record needs. If the ratchet's target has fallen before it merges, the pull request stops and the orchestrator decides; the fixer never raises a budget or writes an exemption. Ruling: triage: dev/programme/triage/r11-fold-in.md#P797. This is the countermeasure of two root-cause records, on the root-cause route, not a triage patch: the class-open record for the D12 matrix (root-cause seat, 2026-12-06) and the scoped-prepr record for instrument self-tests (standing dispatch, 2026-12-06). Owning seam: the checks a fixer's scoped prepr runs before handoff. Files: tools/pr/prepr.sh and one new seat instrument with its page under tools/audit/seat/instruments. Fault one, re-measured 2026-12-10 from the review refs: 10 fix-review blocks between 2026-12-05 and 2026-12-09 read class-open, axis d12 unenumerated, 4 of them on 2026-12-09, each costing a median 4.3 hours to the next verdict; fixer.md's D12 matrix admits a list of example rows while the reviewer reads the product of the axes. Fault two: under PREPR_SKIP_CODE a changed instrument's self-test does not run before handoff, so an instrument that imports the integration first fails in CI after handoff (two uses, one on a critical-path pull request). Build, each with a failing self-test arm first, a mutation proof and the null control named: (1) port the local prototype (state-directory prototype folder rca-class-open-d12, handed over in the dispatch brief; 14 self-test arms) as a seat instrument, unchanged in its verdict lines: not reached, OK by product, by reach command or by the cell ledger, FAIL no matrix, FAIL rows by example, REFUSE on an unreadable or empty diff. Mutants on its three rule predicates. Null control: a diff with no path under custom_components or www prints not reached. (2) one advisory step in prepr's scoped lane, run under PREPR_SKIP_CODE too, only when the diff reaches custom_components or www: it prints the checker's line under a hard timeout and never changes prepr's exit status. Null control: a checker that crashes, refuses or hangs past the timeout leaves prepr's exit status and every other line as they were; a tooling-only diff prints nothing new. (3) one step in the same lane: for each changed file under tools/audit that has a self-test, run it in a bare interpreter (python3 -I) with a short timeout; a failure is printed as a refusal the body must answer. Null control: main's enumerate.py passes; a fixture instrument importing the integration fails. The new file needs no classification edit: the INERT prefix for tools/audit in tests/closure.py already covers it, so this group does not touch that file or tests/closures.json. Out of scope, each a blocked-stop if needed: tools/audit/enumerate.py (two open pull requests edit it; its missing room-list level goes to round 12), prepr's code lane, any policy file. The policy half, the row-rule sentence for fixer.md and fix-review.md, is the owner's and is not in this pull request; the checker is useful without it because it prints the repair. Acceptance, by the finder's harness at the merge base, commands in the body: the checker fails the seven blocked heads the record lists and passes the two repaired heads; over the last 20 merge-verdict heads the advisory step changes no prepr exit status; the added scoped-prepr time is under five seconds on a production diff. Rollout, the orchestrator's step after the merge: drop the round-note line that carries the prototype once fixers' checkouts hold the tracked one. A finding outside this seam goes to the round-end triage for round 12, never to a new round-11 group.",
 "resume": {
  "stage": "not-started",
  "branch": null,
  "note": "created 2026-12-10 by the round-11 fold-in triage (owner order 2026-12-09: the last fold-in triage); LOW PRIORITY, PARALLEL: never delays a product or critical-path group; seat, CI and train slot only when free; triage: dev/programme/triage/r11-fold-in.md#P797"
 }
}
