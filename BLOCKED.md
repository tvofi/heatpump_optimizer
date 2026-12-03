# BLOCKED: fixer-r11-carry-predict (r3), PR #4062

Question: pr-contract (an owed red: `merge_train.py owed-reds` lists `pr-contract / pr-contract`) cannot go green at any head of this PR, because the job restores `tools/audit/seat/roster_lib.py` from the base while it runs the head's `tools/audit/carry_audit.py`, which reads `roster_lib.GROUP_NAME`, a symbol absent on main (`git show origin/main:tools/audit/seat/roster_lib.py | grep -c GROUP_NAME` prints 0). By fixer.md step 5 the repair is a split: p1 is the `roster_lib.GROUP_NAME` hunk alone (+10 lines, `git diff a5ce51741d...ca4f53df3c -- tools/audit/seat/roster_lib.py`), landed on main first, and this PR follows as p2. This seat may write only its return refs. Will the orchestrator cut and land p1, so that this head is handed off as p2 once p1 is on main? Or does it rule another route?

## The measured cause

- CI: pr-contract job 144615629031 at 381bed1abd failed with `AttributeError: module 'roster_lib' has no attribute 'GROUP_NAME'` (`tools/audit/carry_audit.py`, line 183, `GROUP_TOK`). `.github/workflows/pr-contract.yml` restores roster_lib from the base (the restore list names `tools/audit/seat/roster_lib.py`; the carry step's comment says "roster_lib.py, which it imports, is restored from the base above").
- Local prediction at ca4f53df3c: `python3 -I tools/pr/ci_predict.py --only graders --body <the PR's body>` prints `PREDICT pr-contract GRADER carry_audit.py check ... REFUSED by the base's copy, over tools/audit/seat/roster_lib.py, tools/pr/prepr.sh: rc 1: ... AttributeError: module 'roster_lib' has no attribute 'GROUP_NAME'`. The other predicted pr-contract red is the body's `## Head`, which the handoff body sets.
- Routes refused: the first is moving the shape's owner into carry_audit.py, which is not restored. roster_lib, plan_page, review_strength, size_durations, record_row and replan would then import the shape from the carry checker, and roster_lib importing carry_audit would form a cycle. The second is a `getattr` fallback copy, which would be a second definition of the one shape. Both would bend the design around the pin (fixer.md step 17). The grader reads no unpinned data that could carry the shape.

## What the step pushes settle (handoff-wip tip, code head ca4f53df3c)

- e17de68bb5 (r2): plan_page `_GROUP_ID` and `_DELIVERY_TITLE`, review_strength `GROUP_RE` and size_durations `MARKER` read `roster_lib.GROUP_NAME`. The bus sentinel is now `R10-LIVE_x`, with its premise checked against GROUP_NAME. replan has the `absorbed into R10-SEAM-low-case` arm.
- d1f7508555: record_row `GROUP_TAIL` (the automerge guard's roster suffix) reads GROUP_NAME. This is a fourth sibling the verdict did not list. At the base it refused 72 of the 938 dashed roster ids, R11-SEAM-store-cells among them. The arm failed before the fix: `1 self-test check(s) failed: automerge: a row suffixed (R11-SEAM-store-cells) passes`.
- ca4f53df3c: `dev/audit/harnesses/r10_review_strength_mutants.py` copies roster_lib.py and topic_grammar.py into its scratch root. Without them M0 fails on ModuleNotFoundError at the head. The stale GROUP_RE disposition is dropped; all 6 mutants of the new GROUP_RE statement are killed.
- The rule that enumerates the readers, run over tools/, .claude/workflows/, .github/, tests/*.py, tests/*.mjs and dev/audit/harnesses/ (excluding *.md and tools/policy/vendor), is: `git grep -nE '\[A-Z\]\[A-Z0-9|R\\\\?d\+?-|\[A-Z0-9\]\[A-Z0-9-\]|-\[A-Z0-9\]\+\)'` plus `git grep -nF 'R\d'`. Each hit and its disposition:
  - plan_page `_ROUND_PREFIX`: a round prefix, not an id reader.
  - doc_claims `\bR\d+-`: a prefix count, not an id reader.
  - record_row `GROUP_TAIL`: moved, d1f7508555.
  - the r10_roster_sync_mutants M5 text: a mutant's replacement parser, not production.
  - the r10_review_strength_mutants key: dropped, ca4f53df3c.
  - the r10_carry_parser_mutants P-group-upper tuple: already in the diff.
  - owner_only, brief_lint SCREAM_RE: not group ids.
- Readers on the 938 dashed roster ids (`dev/programme/rosters/wave-r*-groups.json`, `dev/archive/rosters/*.json`, and the r11 roster at origin/handoff/audit-r11-roster a6ac2b470a), measured at base a5ce51741d and at the head:
  - plan_page `_GROUP_ID`, `_DELIVERY_TITLE`, review_strength `GROUP_RE` and size_durations `MARKER`: 770 at the base, 938 at the head.
  - record_row `GROUP_TAIL`: 866 at the base, 938 at the head.
  - Null control: R11-CARRY-PREDICT is read as true at both ends by every reader.
  - carry_audit `GROUP_TOK` over the r11 roster: 138 of 194 at the base, 194 of 194 at the head.
- Self-tests at the head, each with 0 failed:
  - replan: 0 failed;
  - carry_audit: 454 checks;
  - plan_page: 158 checks;
  - review_strength: 143 checks;
  - size_durations: 0 failed;
  - record_row: all passed;
  - bus.sh --self-test: 251 checks, run at d1f7508555, whose bus.sh is unchanged at ca4f53df3c.
- Mutants:
  - review_strength:141 and size_durations:392 LINE_REVERT: PROOF, by `mutant_run.py --probe`.
  - record_row:630 by hand: rc 1. Its probe read VACUOUS, because the self-test exits 1 in the archive copy.
  - plan_page `_GROUP_ID` and `_DELIVERY_TITLE` by hand: each 1 failed.
  - replan `ABSORBED_RE` set to the upper-case shape: 2 failed.
  - bus sentinel `&& echo x` dropped: 1 failed. Token reverted to `R10-LIVEx`: 2 failed.
- `tests/structure.py`: STRUCTURE RATCHET PASSED. Scope: `MODE: FULL` (tests.yml changes the gate).
- Not done:
  - the full r10_review_strength_mutants sweep, stopped at the 30-minute background limit with no output;
  - `agreement.mjs` registration of a group-id concept: agreement_py's restore closure would gain 14 files through plan_page and size_durations, a governance.yml restore-list change;
  - prepr and the handoff body.
