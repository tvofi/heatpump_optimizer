Fix review: blocked 68ba01adff79f90ee5321e525a67d4b4aefc8761 harness: dev/audit/harnesses/r11_seam_docs/mutants.py stops on AssertionError at M5 at this head, so the body's mutation-proof command does not run and M5 to M9 are unproven by the tree

bus-nonce: 44d5ff2280675ebc929c79276e68807f

## Block

The body's mutation proof is "`python3 dev/audit/harnesses/r11_seam_docs/mutants.py` (it runs `check_mechanism_defaults`, `check_one_home` and `check_product_page` per mutant)". This head contains that driver. Run from the repository root of a clean worktree at 68ba01adff79f90ee5321e525a67d4b4aefc8761, it prints M0 to M4 and then fails `assert orig.count(a) == 1` on M5 (ev/mutants.txt):

    AssertionError: ('M5 paragraph word floor', 'if len(re.findall(r"[^\\W\\d_]{2,}", para)) >= 12:')

Repair commit 3f623f8255 replaced the inline word regex in `one_home_findings` with `_WORDS` imported from tools/audit/text_ledger.py. The production line now reads `if len(_WORDS.findall(para)) >= 12:`. The driver's M5 anchor still names the old text, so the driver stops there, and M6 to M9 never run either. The mutation proof the PR commits therefore does not reproduce at the head it is offered for.

Repair: change M5's anchor pair in mutants.py to `("if len(_WORDS.findall(para)) >= 12:", "if len(_WORDS.findall(para)) >= 1200:")` (ev/mutants_anchor_patch.diff, the only change), re-run it at the new head, and update the body's mutation list. With that patch applied out of tree, every mutant is killed at this head. So the defect is in the harness and not in the checks. The next head's review is the delta.

## Findings

none

## Evidence

- RESULT head-reviewed: 68ba01adff79f90ee5321e525a67d4b4aefc8761 (ev/HEAD.txt). The body's `## Head` names this sha. This is round 1, a full review.
- RESULT ci: `merge_train.py classify 68ba01adff79f90ee5321e525a67d4b4aefc8761 --pr 4164` printed `GREEN 68ba01adff79f90ee5321e525a67d4b4aefc8761 pending: none red: none` (rc 0, ev/classify.txt). No owed red is at this head. The body's `## Red checks` answers the five reds of the earlier head 77a94fca.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt). Its LEDGER-MERGE driver line resolved tests/closures.json.
- RESULT scope: the diff touches no file under custom_components/, www/, tests/golden/ or VERSION, and it leaves the manifest and RELEASE_NOTES.md untouched. So no `--kernels` run is owed and there is no D12 row. Both claim files are byte-identical to merge base bd8cfa6d12.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT head checks: tests/doc_claims.py prints `ALL 468 checks PASSED` at this head (ev/doc_claims_head_tail.txt). The body's 457 was taken at 13986a60, before the merges of main. tests/entities.py prints `ALL 2899 ENTITY CHECKS PASSED` at this head (ev/entities_head_tail.txt). The body's 2898 is a figure from an earlier head.
- RESULT mutation, the body's own entities mutant: deleting the `| Grid peak tariff |` row of docs/configuration.md gives `1 of 2899 ENTITY CHECKS FAILED`. The failing check is "the README links the options-page table, and it names every options page by its real menu label [Grid peak tariff]" (ev/entities_mut_gridpeak_tail.txt). The mutant is killed for the stated reason. The file was restored and the worktree is clean.
- RESULT mutation, the hand mutants of the doc_claims arms. Committed driver: M0 survives (the null), M1 to M4 are killed, and it crashes at M5 (ev/mutants.txt). Patched driver at this head (ev/mutants_head_patched.txt): M0 survives, and M1 to M9 are all killed by the checks the body names. M9 is killed by "exactly one setup-flow diagram ... [[]]" and by its null control. The worktree is clean afterwards.
- RESULT forward-carry: carry 3 (items d28e5b31) is present in the R11-SEAM-docs group of dev/programme/rosters/wave-r11-groups.json on handoff/audit-r11-roster. It names a pending orchestrator ruling and #4132, which is not merged. That fits fixer.md's own-group exception, so it does not trigger a carry-missing block.
- Not re-derived: the body's per-harness `## Figures` at 13986a60 (structure.py, basis.py, comments.py, ports.py, contributing_table.py, d5s1_texts.py). I did not re-run them. I confirmed only that figure_lint resolves 23 of 26 commands at this head (review packet). They are unverified by this seat.
- Note: the review packet refused `head-ready` only because the classify read went through GraphQL (HTTP 403 in this cloud seat). I ran classify directly, as above, and it read GREEN.
