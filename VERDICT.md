Fix review: blocked a5dbbd35cc635bc51e7001da78accf971aa11e90 carry-missing: own-group: the Forward-carry bullet for item 788ffda3 (move the R11-OWNER-FROST-HOLD span to the surface seam script) ends `Carry: R11-ARBITER-PLANT`, and the bullet names neither of fixer.md's exceptions; its stated reason is also false at this head, where tests/features_surface.py exists

bus-nonce: 898ead8f6617dffa253cfaca163b4e94

## Block

- Step 10 (fix-review.md): "An own-group `Carry:` naming neither `fixer.md` exception is `blocked <sha> carry-missing: own-group`." fixer.md: "A finding in your own group's seam is built in this PR, not carried. `Carry: <own group>` only names a pending owner or orchestrator ruling, or a split part the approved plan names." The body's `## Forward-carry` bullet "Carry 1 (from #3882, item 788ffda3 ...)" ends `Carry: R11-ARBITER-PLANT` and says "this group keeps it". It names no pending owner or orchestrator ruling. The approved design (fec90d347c, section 6) does not name it as a split part of this group: the design routes it to R11-SEAM-cycle-reporting.
- The bullet bases this on "#3845 is not on main at this merge base, so the script does not exist". At this head that is false. #3845 merged at 2026-11-30T15:34:12Z, and `tests/features_surface.py` is in the tree at a5dbbd35cc (ev/seam_scripts_at_head.txt). The freeze guard reads it as a seam script.
- Repair, either one: (a) build the FROST-HOLD span move into tests/features_surface.py here, now that the script exists, or (b) give the item a destination other than this group: a `dev/programme/carries/carry-<N>.json` for the stage that will own it, or a pending orchestrator ruling the bullet names as such (for example, the orchestrator's `roster_edit.py mark-carry` placement, which design section 6 assigns). The code, tests and harness below pass, so a re-review after (b) is the body delta only.

## Findings

- Note: figure: the body's freeze figures are stale at this head. It quotes `lines` 105462 (and 105471, 105518/105520), but `tests/features_frozen_budgets.json` at a5dbbd35cc reads 106526, which equals `wc -l tests/features.py`. The cap is lowered against main's 106894, so it is not a raise. The body's merge-base line also still reads fd489d1698, while the actual base is f2d001c5ba. Carry: R11-ARBITER-PLANT
- Note: instrument: `review_carry.py 272427ac6c a5dbbd35cc` prints FRESH-REVIEW because 37c8b4203e (a main merge that also re-records the manifest) "is not the automatic merge of its parents". The prior merge verdict at 272427ac6c therefore did not carry, and this review re-ran the full steps (ev/review_carry.txt). Carry: dismissed: evidence of scope, not a defect

## Evidence

- Round: this is the third reviewed head (65ee3a7b1e merge, 272427ac6c merge, this one). review_carry gives FRESH-REVIEW, so the full review was re-run here.
- Role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge: `git merge-tree --write-tree origin/main a5dbbd35cc` exits 0, with `LEDGER-MERGE: resolved tests/closures.json` (ev/HEAD.txt). The merge base is f2d001c5ba, which is origin/main's tip.
- Failing test first: at 0a27792cf7, `features_freeze.py --check` exits 1 with six `copy:` refusals (`_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`, `_ds_pkg`), as the body states. At this head it prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze_head.txt).
- Mutation proof (step 1). I cut tests/entities.py's freeze section, R.section line 45517 to the end, into ev/ffz_cut_harness.py with the file's header imports. Unmutated, it prints `ALL 9 ENTITY CHECKS PASSED`. Each of the body's eight guard mutants, applied to dev/audit/harnesses/features_freeze.py in its own worktree at this head, is killed (ev/mutant_M*.log, each holding its own diff):
  - M1 (`if seam_sources:` set to `if False:`): `null control (copy)` and `(copy, the tree read)` fail.
  - M2 (ast.dump match replaced by a name match): four checks fail.
  - M3 (fixpoint never drops a candidate): three checks fail.
  - M4 (a non-import binding always resolves): three checks fail.
  - M5 (plants-import arm removed): the resolution-rule check fails.
  - M6 (reference-import arm removed): two checks fail.
  - M7 (`tree_refusals` passes no plants text): the tree-read check fails.
  - M8 (frozen tree dropped from the reference): `null control (copy)` fails.
  - Survivors: none.
- The move: comparing every removed non-blank line of tests/features.py and tests/features_plan.py (three-dot) with tests/plants.py, only the following removed lines are absent from plants.py:
  - features_plan.py's own copy-explanation comments;
  - its `_ML_OFF` line, which differs from features.py's only by a trailing comment;
  - `from pathlib import Path as _DsPath`.
  The 7386a5aef8 delta moves `_sh_inputs` byte-identical and adds `_sa_pa` to plants' imports.
- At this head, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 82 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0. `tests/features.py` in full printed 6601 `ok` lines and 0 `FAIL` lines by the time this verdict was written; its tail is in ev/features.head.tail.log. I did not wait for its close.
- Structure ratchet at this head: `STRUCTURE RATCHET PASSED`. VERSION, the manifest version, RELEASE_NOTES, golden fixtures and claim files are untouched. No file under custom_components/ changes.
- Class (step 6): the guard is the enumeration rule. It reads every tests/features_*.py (features_plan.py and features_surface.py at this head) and returns none.
- CI: `merge_train.py classify a5dbbd35cc --pr 3973` printed `WAIT a5dbbd35cc635bc51e7001da78accf971aa11e90 pending: gate red: none` (rc 3) at every poll through 00:42Z (ev/classify.txt). `tests / closures` was still in progress. The `gate` failure in the digest is its placeholder: "FAIL run(s) [46539633944] at this head are still being judged". `tests / nightly-status` is red and is not in the owed-reds set. This verdict is a block and does not wait on CI.
