STATUS: READY

Issue: #4598 (D11-k3-20), tools/audit/seat/tmp_paths.py:grep
Base SHA (origin/main at branch cut): 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
Head SHA measured (code, before this file): 78310384cb7392d59ed48f496e85c788b56e9ea5
Commits: 1) failing self-test arm; 2) the fix and the 13 hits' dispositions.
Measured 2026-12-19T20:48Z, PYTHONPATH=tests/hastub, Linux.

## Cause
grep() carried its own git-grep pathspec (.github/workflows docs/decisions
dev/governance/decisions tools tests .claude) beside scope(), which also admits
dev/audit/harnesses/. Two owners of one set; the self-test drove classify()
only, so it stayed green while the directory went unread.

## Fix (why this one)
grep() drops the pathspec and greps the tree at <ref>; scope() is the single
owner of what is scanned. Alternatives: (a) add dev/audit/harnesses to the
pathspec -- keeps two copies that can drift again; (b) a shared ROOTS tuple
used by both -- still two encodings (prefix list vs scope()'s regexes).
Cost of whole-tree grep: --check 1.56 s wall at head (git grep alone 0.74 s
whole tree vs 0.12 s with the old pathspec, measured with `time`).
grep() takes root= (as ref_privacy.grep does) so the self-test can drive it.

## Harness (issue's metric: REFUSE lines naming dev/audit/harnesses/ from --check)
Plant: STATE = "/private/tmp/audit-7/x" appended to
dev/audit/harnesses/agreement_two_pr.mjs (and, null control, to
tools/audit/seat/bare_array.py), committed in a throwaway worktree.
- BEFORE, at 346ae68d, plant only: 0 lines naming dev/audit/harnesses; 'tmp_paths: 0 refused'.
  With both plants: 'REFUSE tools/audit/seat/bare_array.py:403 ...' / 'tmp_paths: 1 refused'
  (control refused, harness plant not).
  Issue's sed (dir added to pathspec) at 346ae68d: 14 refusals under
  dev/audit/harnesses (plant + 13 pre-existing), 'tmp_paths: 14 refused' -- reproduces.
- AFTER, at 78310384cb73, both plants:
  'REFUSE dev/audit/harnesses/agreement_two_pr.mjs:114: [private-tmp] ...'
  'REFUSE tools/audit/seat/bare_array.py:403: [private-tmp] ...' / 'tmp_paths: 2 refused'.
  No plant: 'tmp_paths: 0 refused, 0 stale allow entries' (rc 0).
- Intermediate (fix applied, hits not yet dispositioned): 'tmp_paths: 13 refused',
  every REFUSE line under dev/audit/harnesses/ (grep -vc of that prefix = 1, the summary line).

## Dispositions of the 13 pre-existing harness hits
- closing_keyword_ownership.py:39-40 (docstring commands): rewritten to a mktemp name.
- 11 ALLOW entries, each keyed (file, exact text), each reason in the entry:
  ci3885_queue.py:9,81 (disposable --cache default, as tests/ha_floor.py's);
  r10_card_evidence_kinds.py:57,59 (regex text stripping the cloud checkout prefix, opens no path);
  r10_fly_nightly_hb.py:63,78 and r10_nightly_pyspy_retry.py:35 (wrapper scripts run inside the
  throwaway HA container; its /tmp dies with it);
  r10_raise_paths.sh:23,78,79 (pr-contract.yml's extracted run blocks read /tmp/pr-* at fixed names);
  r11_why_hover_fit.mjs:32 (tests/plan_view.py's per-checkout plandata path, already ALLOWed there).
  Stale-entry refusal is the null control: 0 stale at head.

## PROOF
Hand mutation (fix is a 2->1 line deletion; mutant_run.py --list draws no LINE_REVERT):
restoring the old pathspec on grep()'s argv line ->
'FAIL --check reads and refuses a plant under every root scope() admits' /
'tmp_paths self-test: 52 checks, 1 failed' rc=1. Head: '52 checks, 0 failed'.
Failing-first: commit 1 alone prints the same FAIL (unread: .github/workflows/x.yml
was a plant bug -- the runner rule allows /tmp there -- fixed by a second plant line
'run: bash ~/hpo-seats/bin/x.sh'; then only dev/audit/harnesses/x.py unread).
Null control in the arm: dev/audit/waves/w5/x.sh is planted and must not be refused.

## Class enumeration (fixer.md step 8)
Rule: files tracked as *.py/*.mjs/*.sh that both call git grep and define a scope
predicate: `for f in $(git grep -lE '"git", "grep"|git grep' -- '*.py' '*.mjs' '*.sh'); do grep -qE 'def (scope|in_scope|_scope)\b|function (scope|inScope)\b|SCOPE *=' $f && echo $f; done`
-> tests/entities.py, tests/throwaway_git.py, tools/audit/seat/merge_train.py,
   tools/audit/seat/ref_privacy.py, tools/audit/seat/tmp_paths.py.
- tmp_paths.py: closed in this diff.
- tests/throwaway_git.py: pathspec (tools tests .claude dev/audit/harnesses) equals
  _SCOPE_DIRS at head -- consistent, but two literal copies (same shape, not reading wrong today).
- ref_privacy.py: pathspec (tools .claude/workflows .github/workflows) equals scope()'s
  prefix narrowing at head -- consistent.
- entities.py, merge_train.py: matches are GATE_SCOPE / _D801_IN_SCOPE / a local
  scope() closure, not a grep-pathspec scope predicate -- not the class.
The round-12 fixer decides whether the throwaway_git.py duplication is built here
(same fix shape) or carried; nothing was filed.

## Tests run (all at 78310384cb73)
- python3 -I tools/audit/seat/tmp_paths.py --self-test: 52 checks, 0 failed
- python3 -I tools/audit/seat/tmp_paths.py --check: 0 refused, 0 stale, rc 0
- tests/closure.py select --diff 346ae68d: MODE: SCOPED -- 1 script(s) run (tests/entities.py)
- python3 tests/entities.py: ALL 3238 ENTITY CHECKS PASSED
- python3 tests/structure.py: STRUCTURE RATCHET PASSED (no budget touched)
- tools/audit/archscore/score.py --diff 346ae68d: 'Architecture score: dS +0.0000 NULL'
- tests/throwaway_git.py --check: 0 refused; ref_privacy.py --check: 0 refused
- dev/audit/harnesses/closing_keyword_ownership.py: rc 0 after the docstring edit
- tools/ci/selftest_scope.py select: temp-or-machine-path step has objects=True, so it runs
  on every PR; its recorded files list lacks tests/throwaway_git.py, which the new arm imports
  (the table is re-measured on main, never hand-written).
No budget raise and no policy-file change needed.

## What the round-12 fixer must still do
1. Drop this PREWORK.md from the branch (a new unclassified tracked file:
   tests/entities.py refuses it).
2. Re-take base/head figures at its own merge base (steps 2-8 after any merge).
3. Run tools/pr/prepr.sh (PREPR_SKIP_CLOSURES=1) on the committed tree and answer
   what it prints; run node tools/policy/brief_lint.mjs; not run here (no GitHub tooling).
4. Decide the throwaway_git.py sibling (above).
5. Write the PR body (Closes #4598, ## Figures from the sections above), push via
   tools/pr/app_push.sh / body_push.sh handoff; hand off to fix review.
