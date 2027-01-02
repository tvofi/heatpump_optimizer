Fix done: 763eb053d8c36964e2c377d16926ebb12a515f37

# R12-TEXT-dev-docs

Code: `refs/heads/handoff-wip/r13-text-dev-docs` at 763eb053d8c36964e2c377d16926ebb12a515f37, base main 33fe6194ce. One commit per folder: dimensions, roles, rules, CLAUDE.md (two), programme, dev READMEs, ROADMAP/SECURITY/RELEASE_NOTES, harnesses, archscore page. No pull request, no comment.

## Checks
- policy_lint: TOTAL 0, rc 0. rules_sync --check: ok.
- brief_lint, doc_claims (493 checks), entities (3533 checks): passed on the tree before the last fix-up round (lint fix-ups and two harness headers).
- tests/entities.py re-run at the head: ALL 3533 ENTITY CHECKS PASSED (two harness header lines were re-wrapped while it ran).
- prepr scoped (code and closure steps skipped): every step ok at the head except the body's licence box, since ticked; body check re-run rc 0.
- The red history was not read here (box lint).

## Measured with the round-13 finder scripts
- D6/s5 (run_checks), units left at the head: CLAUDE.md 1, ratchet-budgets.md 1, RULINGS.md 1; the other eight files 0.
- D6/s7 (claimcheck): fix-review.md 1 left; the other dimension and role pages 0; the plan page 153 (152 at main; dated, see below).
- D5/s2, D5/s4, D5/s5 on the listed harnesses: no listed unit left.
- claimcheck.py was patched in a scratch copy to skip sentences added after its baseline.

## Left alone, true by now (named)
- D6-s5-11 brief-citations.md: 0 contradicted at main.
- D6-k2 on D7, D8, D10-criteria, D13, D14 and D17: no longer false at main. CLAUDE.md's /tmp citation (k2-24), dev/README's refresh job and designs folder (k2-21): already right.
- D6-k2-4 and D11-k2-29: the HANDOVER passages were rewritten before this pass; only the merge_pr UNSTABLE and body_push layout-guard traps remained, now removed.
- D6-k2-3 (tests/README.md): held by another group.

## Not corrected, with reason
- fix-review.md "steps 1 to 17"; CLAUDE.md "enters the Delivery-status table": the policy branches change those lines.
- orchestrator.md docs/decisions/0010: beside a changed line (merge-tree conflicted), and policy_lint pins the old spelling.
- fixer.md docs/decisions/0011; the globs tools/audit/briefs/** (defect-root-cause.md) and tools/audit/README.md (ratchet-budgets.md, D6-k2-25/26 and one D6-s5-16 unit): removing them refuses policy_lint (EXCLUDED_BECAUSE_CITED; rule-binding). They need a change in tools/policy/policy_lint.mjs, outside this group's files.
- RULINGS.md, 2026-11-15 delivery-rows card: a verbatim ruling. The record job merges record/autofix on its own guard, which differs from it. For the owner.
- delivery-status-tracking.md now says open_pr.sh and update_pr.sh write the per-PR row, which the tree does; whether they should is not a text question.
- plan-2026-09-open-issues.md: dated by a note at the top; the sentences are not rewritten. A finder that counts sentences still counts them.
- D5-s4-03 and D5-s2-71: harnesses that no longer run carry a "Frozen evidence" line; none was repaired or deleted. D5-s5-17: repaired (ran to exit 0).
- Live-roster carries on #4730, #4739, #4759 (comment drift and long sentences in code and tools), and the R13-INTAKE residue carries: not in this group's files, untouched.
- No check was added; tests/features.py untouched; no scope change (check scopes passed).

## Dead and stale documents (list only; nothing deleted)
Source: the read-only audit at 23fe5d9eac (RESULT.md, TABLE.tsv; base ab7f45c2ad). Existence re-checked at main 33fe6194ce; of its 85 flagged rows 26 are gone. Reasons are that audit's unless re-checked here.

Dead (no reader found by file name at main, outside audit, archive, delivery, rosters, closures):
- docs/img/brand/{lockup-inline,lockup-stacked,mark,tile}-{dark,light}.svg: no page, script or test shows them (re-checked for three of the eight); pages.yml publishes the folder.
- docs/img/readme/{banner,how-it-works,how-it-works-dark}.svg: intermediates make_readme_figures.py rewrites; pages show the PNG (re-checked for two).
- dev/governance/roles/standing-roster.md, standing-tick.md: retirement notices only. Still cited by CLAUDE.md, dev/README.md, policy_budgets.json, tests/entities.py and closure tables, which a deletion must edit.

History, to archive and never delete:
- .claude/workflows/wave-3l-groups.json: its issues are closed (dev/archive/rosters).
- dev/programme/carries/carry-3529.json, carry-3885.json: issue closed; move after each carry has a disposition.
- dev/audit/intake/4239/TRIAGE.md: issue closed; mark closed.
- docs/design/2026-09-05-wood-furnace-economics/: design and plan of a shipped feature, no status line.
- tools/audit/archscore/ABOUT.md, the per-counter history: move, keeping the reach table tests/arch_score.py reads.
- dev/programme/HANDOVER.md and RULINGS.md spent passages: as that audit lists them; both have since been rewritten or are being restructured, so re-read before moving.

Stale, keep and correct (still open at main, not in this pass):
- Decision records 0001, 0005, 0008, 0009, 0014: status lines outdated. 0018 lines 5-6: "from round 12" now simply gates.
- Rules tied to a round or finished group: D6 (lines 3-12), D8, D11, D13, D16, D17, architect-planner.md, orchestrator.md, proposal-triage.md, fix-review.md's P-R11-SELFTEST-ABSORB, ROADMAP.md "planned in round 11", ci-autofix.md "until M-3", finder_overlap.py.md.
- root-cause.md line 10 names the .cursor copy; beatd.py.md says a tracked file is absent; dev/archive/README.md names two old paths; docs/how-it-works.md offers dev/archive/backlog.md as open findings; .claude/hooks/stop-selfcheck.sh names docs/HANDOVER.md.
- Kept orphans: autofix_statuses.sh.md, nightly_ha_local.sh.md, docs/img/card/setup-{dark,light}.png (read by tests).

## Note on scope and effort
The 101 units were re-measured with the finder scripts and the judged sentences read; surrounding documents were not re-read whole.
