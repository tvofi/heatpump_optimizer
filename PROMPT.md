CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-triage-fold-in-record, at head 44bcd608243a2333aecde2f6be61460c67f2bc58. Never send push notifications. Seat key: group=- role=fixer dimension=- model=sonnet seat=fixer-r11-triage-fold-in-record
Fetch 44bcd608243a2333aecde2f6be61460c67f2bc58 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-triage-fold-in-record before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-triage-fold-in-record, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-triage-fold-in-record, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-triage-fold-in-record, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-triage-fold-in-record <body.md>`, which pushes refs/heads/handoff-body/r11-triage-fold-in-record; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-triage-fold-in-record`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-triage-fold-in-record names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-triage-fold-in-record and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-triage-fold-in-record and refs/heads/handoff-wip/r11-triage-fold-in-record-body.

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
# Task: record pull request landing the round-11 fold-in triage batch file (P796-P800)

Orchestrator decision under mandate 6893738184 (2026-12-10 00:24Z, owner silent 5 min): triage r3 is accepted with recommendations 1-3. This seat lands the cite-able batch file on main.

1. From origin/main, add `dev/programme/triage/r11-fold-in.md` with exactly the content of the file attached below (the triage seat's `triage-final-r3/r11-fold-in.md`, verbatim; it is the text section 4 of TRIAGE-R11-FINAL-r3.md quotes). Change nothing else. If `tests/entities.py` asks for a classification, the file is under the INERT prefix for `dev/programme/triage/`; if that prefix is absent, add the path to `tests/closure.py`'s `INERT` list and say so in the body. Do not touch VERSION, the manifest or RELEASE_NOTES.md.
2. Run the scoped gate only (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1); `tests/entities.py` and `tools/policy/brief_lint.mjs` on the file if the gate selects them. Check `writing-for-agents.md` compliance; no opinions in the text.
3. Body: the PR template headings; summary "records the round-11 fold-in triage (P796 to P800) at dev/programme/triage/r11-fold-in.md, the file the two fold-in group briefs and the P798 carries cite"; no production change.
4. Push the code to handoff/r11-triage-fold-in-record and the body through body_push.sh under the same topic. Do not open the PR. Push refs only through bus.sh.

The file content follows between the markers.
<<<BEGIN r11-fold-in.md>>>
# Proposal triage, round 11, the fold-in batch (P796 to P800)

Ordered by tvofi on 2026-12-09: a triage before round end over the local overlays, the held
instrument groups and the filed proposals, folding the best combination into round 11 as
low-priority parallel work that delays no product or critical-path group. It is the last triage
that folds groups into round 11.

Sources:
- Roster `handoff/audit-r11-roster` at a9e2a4f415, 2026-12-09T23:30Z.
- origin/main 44bcd60824.
- The orchestrator's seat ledger, its WORKAROUND lines from 2026-12-03 on: 123 uses, 1451 recorded
  minutes (one line's "4 holds" read as 4 minutes, not 4 hours).
- The review refs' history: `git log --since=2026-12-03 --glob='refs/remotes/origin/review/*'`.
- The proposals of the orchestrator's state folder: 435 ids, 204 not ruled on 2026-12-02 by exact id.
- `python3 tools/audit/machinery_ratchet.py --measure` at 44bcd60824: nonproduction_merges 450,
  target 454, band 5, 163 merges past the anchor, the target falling 48 at 290.
- `git log --first-parent --merges origin/main`, 2026-12-03 to 2026-12-09: 158 merges, 17 to 23 a day.

## P796: the roster write gate lints what a write changed, and the drain keeps no dead state

Verdict: ACCEPT, as the new group R11-INSTR-ROSTER-GATE, size M, low priority, no after-edge.
By instrument (card L5): simplify, for `roster_edit.py` (6 changes this round) and
`roster_queue.py` (3).

Source: the orchestrator's proposals LINT-CHANGED-GROUPS, DRAIN-LINT-CLONE, DRAIN-SELF-REFUSED,
ROSTER-BATCH-UNPUSHED, ROSTER-PASS-STALE, ROSTER-LINT-CLONE-SILENT-NOOP,
ROSTER-QUEUE-SPLIT-APOSTROPHE, QUEUE-INLINE-QUOTE, CARRY-FOLD-RACE, postmerge-roster-sync-slow,
roster-batch-poison, and the lint-checkout part of TMP-LEAK-PREPR; two local prototypes.

Instances:
- 467 of 1451 recorded workaround minutes since 2026-12-03 (32.2%): one orphaned drain head 390,
  whole-roster lint 63, one lint hang 14 (seat ledger lines 41642, 36403, 41580). 390 of the 467
  is one event.
- No roster op applied for about 4 h on 2026-12-06 and 6.5 h on 2026-12-09.
- 14 of the last 202 drain passes timed out (the beat journal's roster-drain rows).
- `git log --first-parent --since=2026-11-15 -- tools/audit/seat/roster_edit.py | wc -l`: 6.
- Prototype: a two-group write gates in 7 to 11 s; a 17-group batch still took 1033 s.
- 6 keys refused at the drain on 2026-12-06 19:52Z after enqueue accepted them.

Cost: one M group, opus fixer and reviewer on a cloud seat; one non-production merge; no capped
file (neither file is in a `*_budgets.json`); 0.22 expected hotfixes per machinery merge
(`r10-round-end.md` P742). A defect here stalls every dispatch: priced at 0.22 x 6.5 h = 1.4 h
expected, against 10.5 h of stalls in the window. Standing cost falls: the gate does less.

Binding: the group's brief. The whole-lint switch stays; the overlays retire after 20 clean
drain passes on the merged code; the checkout the beat daemon runs from is refreshed first.
Merged behind every verdicted pull request that counts against nonproduction_merges.
Headroom: 4 merges under the target, and this batch creates 4: this file's pull request, P797's
policy half, and the two groups, in that order after the open hotfix and record pull requests.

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

## P798: mutation-table and nightly proposals ride on existing groups

Verdict: ACCEPT, as carries, no new group.

Source: NULL-CONTROL-PROSE and MUTDRAIN-NULL-DOCCLAIMS (one defect), MUTPIN-CHUNKED-DRAIN,
MUTPIN-DRAIN-MODULE; NIGHTLY-HA-TYPED-ARM; SURVIVOR-ROUTING.

Instances: not measured separately; each rides on a group that exists.

Cost: none beyond the host group's; no extra merge; no capped file.

Binding: three carries on R11-MUTATION-TABLE-BASELINE, sequenced behind pull requests 4138 and
4130; one on R11-CI-NIGHTLY-HA-TYPED; SURVIVOR-ROUTING is pull request 4130 itself.

## P799: every other overlay, proposal and held group

Verdict: DEFER, to the round-end triage for round 12. The refusals are P800.

Source: the 139 proposals, 67 overlays and 9 held groups deferred; 18 further ids restate
entries ruled on 2026-12-02.

Instances: tick and orphans 320 min (22.1%; `ledger.py`'s content arm 250 of it, 17.2%);
dispatch 208 (14.3%); train 106 (7.3%); GitHub budget 67 (4.6%); the rest under 6% each.

Cost: nothing built. Each family is under the 20% bar, or its instrument is past its third
change and owes a redesign (`merge_train.py` 20, `orchestrator_tick.py` 15, `bus.sh` 13,
`cloud_dispatch.py` 12), or it is unmeasured.

Binding: every deferred overlay stays, beatd-killpg among them: `kill_group` in `beatd.py` still
catches only ProcessLookupError on main. The eight governance-cron friction issues
are re-read: three are under the threshold since pull request 4081 and close at closeout; five
recur and go to round 12 with their figures.

## P800: the refusals

Verdict: REJECT

Source: 23 proposals, 17 overlays whose registry check reads landed or expired, and 3 held
groups, each with its evidence below. Checked at origin/main 44bcd60824.

Instances:
- P-R11-ROSTER-QUEUE-READBACK: one read-back FAILED line in the whole ledger, none since 12-02 (grep on the seat ledger)
- P-R11-PREPR-ANCESTRY-TTL0: main compares ages in seconds (file_age_s); filed 11-22
- P-R11-UPDPR-FIGBASE: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
- P-R11-PREPR-TTL0-FIND: at origin/main 44bcd60824: `git grep -n 'file_age_s()' origin/main -- tools/pr/prepr.sh` -> line 1506; ages compared in seconds
- P-R11-CARRY-GROUP-TOKEN-CASE: carry_audit GROUP_TOK admits lowercase on main
- P-R11-ROSTER-READBACK-FALSE-FAIL: one read-back FAILED line in the whole ledger, none since 12-02 (grep on the seat ledger)
- P-R11-CARRY-LOWERCASE-GROUP: at origin/main 44bcd60824: same line as P-R11-GROUP-TOK-CASE (carry_audit.py:188)
- P-R11-REPLAN-ABSORBED-RE-LOWERCASE: ABSORBED_RE reads roster_lib.GROUP_NAME since pull request 4062 (b1dd81c958)
- P-mutation-admission: at origin/main 44bcd60824: `git grep -n 'never reserved at the mutant' origin/main -- tests/mutation_table.py` -> line 3028: the exclusive tail is no longer charged at admission
- P-predict-residue: points at a held group ruled in table 3
- P-carry-toolchain-held: points at a held group ruled in table 3
- P-R11-CHURN-GUARD: at origin/main 44bcd60824: `git ls-tree origin/main -- tools/audit/seat/churn_guard.py` -> present, with its instrument page
- P-R11-CASE-CLOSURES-HAND-PRUNE: at origin/main 44bcd60824: re-index and range check landed (b69a103c05), confirmed by the review; the prune op itself is not built and is not needed
- P-R11-CP-EARLY-MINT: no early-mint path on main and none is built: the owner's approval on 12-05 was for that one time, the one-shot overlay has expired, and the 12-05 critical-path ruling routes such gaps to overlay plus proposal
- P-R11-GQL-READS: overlay gql-reads stays until each wired caller (churn guard, tick loop, beat rows) is confirmed on the tracked reader, then retires; 50 min recorded in the window
- P-R11-PLAN-CAPACITY: at origin/main 44bcd60824: `git grep -c 'def apply_capacity' origin/main -- tools/plan/replan.py` -> 1 (pull request 4172)
- P-R11-GH-BUDGET: at origin/main 44bcd60824: `git grep -n -i 'RATE-BUDGET' origin/main -- tools/audit/seat` -> the fire pacer in cloud_dispatch.py:881 and gh_read.refusal_wait
- P-R11-PLANTED-AUDIT-BACKLOG: no use recorded since 12-03
- P-R11-51: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
- P-R11-60: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
- P-R11-GROUP-TOK-CASE: at origin/main 44bcd60824: `git grep -n 'GROUP_TOK *=' origin/main -- tools/audit/carry_audit.py` -> line 188 reads roster_lib.GROUP_NAME
- P-R11-DRIVEPOOL-ADMISSION: at origin/main 44bcd60824: same line as P-mutation-admission (one defect, drive_pool's admission charge)
- proto:plan-render-regress: at origin/main 44bcd60824: `git grep -c stamp_label_rows origin/main -- tools/audit/seat/plan_page.py` -> 2, and apply_capacity -> 1
- R11-CARRY-PREDICT-P3: single instances, no ledger minutes since 2026-12-03.
- R11-INSTR-RESIDUE-P2: pagination needs over 100 check-runs a head, measured 56; its temp-path
  item is a new gate.
- R11-REPO-LISTING-GROWTH: the tracked listing is 1.38 MB against a 16 MiB trigger (LOG).
- Overlays: ci-card-trials, plan-r11-roster, flow-r11-roster, ci-supersede, round-generic, prepr-receipt, prepr-ttl0-find, roster-edit-wip-fetch, ci-rerun, updpr-figbase, botmerge-row, rca-open-axis, cp-hot-hold, churn-guard, early-mint-3907, plan-capacity, plan-render-regress. Each is retired only after its registry row's own
  landed check is re-run and reads landed or expired; a row whose fix is not on main stays.

Cost: nothing built.

Binding: a refused proposal is not re-filed without a new instance. The three groups stay
deferred on the roster with this entry named in their resume.
<<<END r11-fold-in.md>>>
