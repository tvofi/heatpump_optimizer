Fix review: blocked f1c93597a418b12531faa3524cc1de6474328d79 architecture-unsound: ships P2 items the approved design b8546515c2 section 2 stop rule withholds (measured failing, group closed unshipped), with mutants G3 S3 still surviving

bus-nonce: 5ea0659f70d27a0c01c3a9dbae866e38

Round 4 on this PR (after blocks at d333d1b98d, 8e2ac9d31c and the docstring repair). A re-cut is owed from the fourth round (fix-review.md). Scope: the delta 8e2ac9d31c..f1c93597a4 (tests/case_select.py +57, dev/audit/harnesses/case_select_p2_mutants.py +11, test-only), plus each prior finding. `review_carry.py 8e2ac9d31c f1c93597a4` prints FRESH-REVIEW, because the branch's own commit 20cff38d22 changes its content.

## Block

- architecture-unsound (step 15, a departure from the approved design note). The fixer's dispatch (dispatch/fixer-r11-ci-case-select-p2 f2c1692e82, PROMPT.md line 16) names the approved design as `design.md` at b8546515c2, design/R11-CI-CASE-SELECT-P2, which design-verdict/R11-CI-CASE-SELECT-P2 c32f48d04b approves. That note's section 2 says: "Items 1-4 ship together only if `saved > cost + dirty` for at least one script ... Otherwise the figures go to the orchestrator and nothing ships." (ev/design-b8546515-section2.txt).
  - handoff-wip/r11-ci-case-select-p2 e54495641121 BLOCKED.md (2026-11-28T21:29Z, ev/BLOCKED-e5449564.md) measured the rule failing for both scripts at b0a4ae22de. The bounds were saved ≤ 21,342 s against cost ≥ 99,550 s for entities.py, and saved ≤ 51,405 s against cost ≥ 80,885 s for features.py. The cause is that tests/case_closures.json is in `GATE_FILES`, so a recorder commit makes the PR's rerun FULL.
  - The roster (handoff/audit-r11-roster 5ebc5e42d8, group R11-CI-CASE-SELECT-P2, ev/roster-resume-5ebc5e42.json) reads `stage: done`, "closed unshipped by approved design b8546515c2 section 2's stop rule".
  - This PR ships items 1-3 anyway: the plan, the selection rule and the run.sh wiring that turns on span selection in scoped CI. It does not ship item 4 (freshness), which it carries to P3. tests/case_closures.json stays in GATE_FILES at this head (tests/closure.py:539).
  - The body cites only the parent design 25fa1f76. It never names b8546515c2, the stop rule, or BLOCKED.md. It prices no `saved > cost + dirty`.
  - The body's own figures agree with BLOCKED.md. At `FRACTION` 0.3, features.py saves 80 s (#3887) and 17 s (#3596) and entities.py saves 18 s and 0 s. A production PR (#3875) saves 0.
  - I found no ruling or owner review that waives the rule. RULINGS.md and HANDOVER.md on origin/main hold nothing for CASE-SELECT, and get_reviews is empty.
  - Owed before merge: either the orchestrator/owner rules a departure from b8546515c2 section 2, recorded where the fixer reads it and cited in the body; or the group stays closed unshipped and the PR closes. This is not a code repair the fixer can make alone.
- mutation-vacuous: G3 S3. Both were named as blocking at d333d1b98d (comment 7249898765) and are unchanged at this head. Driver: ev/own_mutants.sh, which copies tests/, applies one exact substitution and runs `--self-test`. Output: ev/own_mutants.txt.
  - G3: `gate`'s `event=os.environ.get("HPO_CI_EVENT", ""),` becomes `event="pull_request",`, which removes the event fail-safe from the runner. SURVIVED, `PASSED (62 checks)`.
    - The new `_exit_checks` gate cases all set `HPO_CI_EVENT=pull_request`, so none drives a non-pull_request event through `gate`.
    - M10 kills the event arm of `plan` only.
  - S3: `_free_reads` drops function and lambda defaults and decorators (`getattr(node, "decorator_list", []) + a.defaults + [...]` becomes `[]`). SURVIVED, `PASSED (62 checks)`.
    - It is not equivalent. In ev/s3_demo.py, `f = lambda v=K: v` loses its static need on the span that binds K. Unmutated it gives `'lam reads K through a default': ['a binds K']`; mutated it gives `[]` (ev/s3_demo.txt).
  - Owed: a gate self-test case with `HPO_CI_EVENT` unset or `push` that asserts the FULL exec, and one static-scoping check each for a default and a decorator read.

## Findings

- Follow-up: the design-trace item raised at d333d1b98d (design 25fa1f76 evidence 5) is still open at this head.
  - The design asks for a dynamic replay of ≥200 pins with the per-pin 90% null. The PR runs 6.
  - The design asks for a replay of 3 + 5 first-parent diffs comparing span outcomes. The PR does not run it.
  - The body raises the first departure, and no owner acceptance exists.
  - The architecture-unsound block above decides whether these items ship at all, so this is routed to the same decision, not blocked separately. Carry: R11-CI-CASE-SELECT-P3

## Evidence

- Head reviewed: f1c93597a418b12531faa3524cc1de6474328d79 (ev/HEAD.txt), the body's `## Head`. Merge base 1059c04a8b. `git diff <mb>...origin/main -- dev/governance/roles/` is empty (ev/roles-diff-lines.txt), so the contract is current.
- RESULT self-test: `CASE-SELECT SELF-TEST: PASSED (62 checks)` (ev/selftest.txt). That is the body's 55 plus the 7 repair checks.
- RESULT prior block X1-X5 (verdict 80c5851918): resolved. `_exit_checks` drives the failing, raising and string-SystemExit fixtures through `run`, `run --plan` and `gate` (scoped, the skip null, and FULL compared against `python3 <fixture>`). The fixer's harness gains X1-X5.
- RESULT fixer mutation harness `python3 dev/audit/harnesses/case_select_p2_mutants.py` at this head: `RESULT survivors=0` over M0-M26 and X1-X5, each KILLED by its aimed check (ev/mutants.txt).
- RESULT reviewer mutants: G3 SURVIVED, S3 SURVIVED (ev/own_mutants.txt).
- Merges with main: `git merge-tree --write-tree origin/main f1c93597...` exits 0 at origin/main dc6e593d50, tree 5519398a37, with `LEDGER-MERGE: resolved tests/closures.json` (ev/merge-tree.txt).
- VERSION, the manifest, RELEASE_NOTES.md, claim files and custom_components/ are untouched in the three-dot diff, so step 4 is vacuous.
- Not re-derived: the body's measurement-table seconds, the 200-pin static replay, the 6-pin dynamic replay and the recorder-overhead percentages, all heavy. The stop-rule bounds are BLOCKED.md's, quoted, not re-run.
- Finder's harness: none (owner report, per both design notes).
- CI: the classify poll at this head read `WAIT f1c93597a418b12531faa3524cc1de6474328d79 pending: gate red: none` (ev/classify.log). This verdict blocks on code and design, so it does not wait for CI. Owed reds (`merge_train.py owed-reds`) were read; no owed red had concluded at the head when read.
