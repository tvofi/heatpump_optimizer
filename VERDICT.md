Fix review: merge 272427ac6cf7048249aac55ae639bd42d16cbba2

bus-nonce: 2e4ea3860247d0b73c41d39c29c58e8d

Round 1 (full review, no earlier reviewed head). Reviewed from a detached worktree at 272427ac6cf7048249aac55ae639bd42d16cbba2. Merge base with main is 4ef8f59891.

## Evidence

- CI: `merge_train.py classify 272427ac6cf7048249aac55ae639bd42d16cbba2 --pr 3973` printed `GREEN 272427ac6cf7048249aac55ae639bd42d16cbba2 pending: none red: none`, exit 0. I re-read it just before this verdict and the PR head was still 272427ac6cf7048249aac55ae639bd42d16cbba2. The only failing check is `tests / nightly-status`, which is not in the `owed-reds` set, so it needs no answer.
- Merge with main: `git merge-tree --write-tree origin/main 272427ac6cf7048249aac55ae639bd42d16cbba2` exits 0 against origin/main 1b4070dfd4. The `LEDGER-MERGE: resolved tests/closures.json` line shows the driver merged that file's entries as a set.
- Role contract: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the tree's copy is current.
- Byte-identity of the move (ev/byte_identity.txt): each of the 61 non-import top-level statements in tests/plants.py appears verbatim in tests/features.py at the base 4ef8f59891. None of them is still bound with the same ast.dump in tests/features.py at the head.
- Freeze at the head: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. The manifest's `lines` is 105520, which equals `wc -l tests/features.py` at the head. The base value was 105871.
- Mutation proof of the guard (ev/guard_mutants.txt, driver ev/mut_driver.py): I cut the freeze section out of tests/entities.py, with the file's header, and ran it. Unmutated, all 9 checks pass (ev/freeze_section_unmutated.txt). The body's M1 to M8 are all killed, and so are two mutants of my own: M9 (`_global_reads` returns nothing) and M10 (`_binds` ignores assignments). There are no survivors.
- Moved-body mutant (ev/plants_body_mutant.txt): I made `_ds_plan` in tests/plants.py return an empty plan. tests/features_plan.py then fails T1, T1b and T2, raises IndexError and exits 1. With the file restored, it prints `ALL 76 FEATURE CHECKS (PLAN SEAM) PASSED`.
- VERSION, the manifest version, RELEASE_NOTES.md and custom_components/ are untouched. No golden fixture or claim file is in the diff, so step 4 has nothing to compare.
- Class enumeration: the body names the guard itself as the enumeration rule, and it returns nothing at the head over every tests/features_*.py. I did not re-derive the six refusals at 0a27792cf7. The `_FFZ_LIVE` check and controls A and B are consistent with them.
- Carries: `Carry: R11-ARBITER-PLANT` names a pending orchestrator ruling, which is one of the exceptions fixer.md allows. #3758 is listed by R11-SEAM-cycle-reporting and #3760 by R11-SEAM-learners on handoff/audit-r11-roster (dev/programme/rosters/wave-r11-groups.json), and both issues are open.
- Not re-run, per the rule to cite CI's heavy runs: the full features.py comparison, the gate, mutation, arch-score and structure. All are green on CI at this head.

Note: stale-figure: the body says the manifest `lines` is 105462 at the head against 105813 on main, and names fd489d1698 as the merge base and origin/main tip. At 272427ac6cf7048249aac55ae639bd42d16cbba2 the manifest reads 105520 against 105871 at merge base 4ef8f59891. This is paperwork only.

## Findings

- Residual: condition 4 recognises a copy only when its ast.dump matches. A copy that differs only in the names of the imported aliases it reads passes the guard. tests/features_plan.py still holds two such copies, which its own comment calls "Seam-local copies ... each as written there": `_dhw_ctx` (`_hdr_with` where tests/features.py has `_dhw_store_with`) and `_hsr_opt` (`ThermalParameters`/`ThermalModel`/`_hdr_om` where it has `_HsrTP`/`_HsrTM`/`_hsr_om`). This is inside the approved design's predicate, so it does not block. Carry: dismissed: outside the approved design's same-text copy predicate; an instrument proposal for round-end triage beside the design's section 8 binder proposal
