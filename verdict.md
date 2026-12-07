Fix review: blocked 68ba01adff79f90ee5321e525a67d4b4aefc8761 harness: mutants.py M5 asserts on a line 3f623f8255 rewrote, AssertionError at this head so M5-M9 never run; added conjunct path != doc in one_home_findings survives mutation

bus-nonce: 78d430d9a0e0dff12ebeb349c475be90

Round: first (review scope full). Head reviewed: 68ba01adff79f90ee5321e525a67d4b4aefc8761, merge base bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5.

## Block

1. The committed mutation-proof harness does not run at this head. `python3 dev/audit/harnesses/r11_seam_docs/mutants.py` (the body's `## Mutation proof` command) prints M0 to M4 and then stops with `AssertionError: ('M5 paragraph word floor', 'if len(re.findall(r"[^\\W\\d_]{2,}", para)) >= 12:')`. The repair commit 3f623f8255 rewrote that line of tests/doc_claims.py to `if len(_WORDS.findall(para)) >= 12:`, so M5's search text matches nothing. M5 to M9, which the body lists as KILLED, are never run by the named command. fixer.md says steps 2 to 8 re-execute after any rebase or merge. That did not happen after the repair commit. Evidence: ev/mutants_committed_at_head.txt.
   Repair: point M5 at the line as it stands, then re-run. A copy of the harness with only that line fixed (ev/mutants_head_fixed.py) shows M5 to M9 KILLED at this head (ev/mutants_head_fixed.out), so the arms themselves hold. Only the committed instrument is stale.
2. One added comparison is not pinned. In `one_home_findings` (tests/doc_claims.py), the line `if path in inbound and path != doc:` loses its `and path != doc` under mutant R2. The mutant SURVIVES: all three arms exit 0. The body says every comparison line of the two new arms is mutated by hand, but this conjunct is not among M1 to M9. Without it, a document that links only to itself is counted as linked and escapes `orphan_doc`.
   Repair: either add a null control, a document whose only inbound link is a self-link reading as `orphan_doc`, or delete the conjunct and say why it is not needed.
   R3 (the age null control's own `== 4` loosened to `>= 0`) also survives. That is the null control's own assertion, so it is recorded here but does not block.

## Red checks

- `gate` (in the owed-reds set): classify reads `RED 68ba01adff79f90ee5321e525a67d4b4aefc8761 pending: none red: gate` (at 16:06:50 and again at 16:14:31 UTC, after a sweep-settle WAIT at 16:13:27; ev/classify.log).
  - The red is check run 146616527667 of the edit run 47810699001 (`CI edit pr=4164`, 12:15Z). Its log says `FAIL run(s) [47810696707] at this head are still being judged; their gate decides`: gate.py's deferral, which fails by design while the code run is unfinished.
  - The code run 47810696707's own gate (146701518111) concluded success at 14:33Z.
  - Both runs are completed, so merge_train's A5 rule keeps the older suite's red. Nothing has re-run job 146616527667 since.
  - This is not a defect of this diff, and no cheaper detector applies. It needs that job re-run by the seat that runs CI re-runs, not by the fixer. Note: root-cause-unrecorded: gate (deferral red left standing after the deciding run went green; the train's re-run path, not the branch).
- The five reds the body answers (run 47696498892: wave-script, instrument-self-tests, fast 2/4, fast 3/4, closures) are green on this head's code run. The body names each one's cheaper detector.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 68ba01adff` exits 0 (origin/main b49ff198f5); `LEDGER-MERGE: resolved tests/closures.json`. No conflict.
- RESULT scope: no file under custom_components/, www/, tests/golden/, VERSION or RELEASE_NOTES.md is in the three-dot diff. The D12 combination matrix has no reachable row, and the body says so (design section 5). Claim files are byte-identical to the merge base.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT tests/doc_claims.py at head: `ALL 468 checks PASSED`. The body's 457 was taken at 13986a60. The count grew with main's merged checks, so this is a stale figure, not a defect.
- RESULT mutants at head, own driver (ev/mutants_head_fixed.out):
  - M0 survives (the null mutant).
  - M1 to M9 KILLED.
  - My own R1 (fence floor `>= 5` to `>= 500`) KILLED and R4 (the `age:` reference doubled) KILLED.
  - R2 and R3 SURVIVED (see Block 2).
- RESULT D6 register: `dev/audit/rounds/round4/D6/claims.py` re-run at head leaves claims.md/claims.json unchanged (clean `git status`).
- RESULT companions at head reproduce the body's head figures:
  - d5s1_texts.py: two_tank_stale 0 of 4, paths_three_counts 0 (paths_table_rows 5), pages_unknown_names 0, fee_stale 0.
  - round11 D5/s2/structure.py: dup_fence 0, menu_twin_drift 0.
  - contributing_table.py: class_mismatch 0, ci_sentence_nothing_skipped 0, head_rule_stated 1.
- RESULT structure: tests/structure.py at head prints STRUCTURE RATCHET PASSED. No budget file is in the diff, and arch-score / budget-raise-gate are green on the code run.
- RESULT CI on the code run 47810696707: every required unit is green (tests / fast 1-4, closures, mutation, coverage, coverage-ratchet, typing, browser, briefs, pr-contract, wave-script, policy-docs, env-matrix, hassfest, validate-hacs, codeql). tests/entities.py was started locally and had not finished at verdict time; shards fast 1-4 ran it green in CI, which is cited instead.
- Not re-derived: the base-end figures (structure.py 15/15/4/2 at base, basis.py, ports.py arms, png_content.py) were not re-run at the merge base. They rest on the body. The head-end figures above were re-taken.
- Forward-carry: carry 3 is routed to R11-SEAM-docs in dev/programme/rosters/wave-r11-groups.json and states its re-measure precondition (#4132 on main). carry_audit at head: 2 routed, 0 unrouted.

## Findings

none
