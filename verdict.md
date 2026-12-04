Fix review: merge 0f1921d315c6bea11b95d6b958a36b17aa744b98

bus-nonce: b9ab6f53766d218d1da70ee95b6ba3ac

## Round

Round 2: a delta review against the blocked round-1 head `0ce2c62c51d00b90f2c92f57404caab646924a3f` (`verdict/4081` at `8d71478a20`, fix-review.md step 12). The head `0f1921d315` merges `f75c7f2d8d` into `0ce2c62c51`, and its tree equals `f75c7f2d8d`'s (`git diff f75c7f2d8d 0f1921d315` is empty). The delta is `tools/pr/prepr.sh` and `tools/audit/seat/ci_rerun.py` only (ev/delta-stat.txt, ev/delta.diff). It touches nothing under `custom_components/`.

## Findings

- Residual: prepr 7d rule A matches the backticked name only when it is exactly a drawn site's path, a trailing path, `path:line`, or the bare name of the enclosing `def`. The forms `` `_boost_ceiling_c()` `` and `` `m._boost_ceiling_c` `` in a "was deleted/removed" sentence pass rc 0 at the head (ev/harness-head.txt rows "A call-parens form" and "A module.func form"). The RCA's worked cases (R11-RCA-MUTATION-VACUOUS.md sections 3, 6.1 and 6.2) all name the bare function, and the head refuses that form. Rule A is a body-wording heuristic that backs up the mutation table and reviewer step 1, so it is not the detector of record. Carry: dismissed: these spellings are outside the RCA's documented corpus and the body's stated domain (file, trailing path, path:line, enclosing def); widening a wording heuristic to every spelling does not change what the mutation lane and reviewer step 1 detect

## Evidence

- Prior block resolved: the round-1 harness (ev/t.sh, t2.sh, t3.sh) plus this round's rows (ev/t4.sh) were run with `unpinned_line` extracted verbatim from each end's `prepr.sh`.
  - At `0ce2c62c51` (ev/harness-base.txt): "A function-name form" reads rc 0, and so does "A RCA 6.1 shape".
  - At this head (ev/harness-head.txt): both read rc 1, `rule A: <D>/m.py:2 GUARD_OFF -- body says a site in `_boost_ceiling_c` was deleted`.
  - Null control: "A null: function holding no drawn site" (`other`) reads rc 0 at both ends.
  - Async method: "A async method" (an `async def` inside a class, key `n.py:3`) reads rc 1 at the head.
  - All other rows read the same rc at both ends.
- Prior finding resolved: the ci_rerun hand mutant `return 2, f"UNREAD {e}"` -> `return 0, ...` now fails `ci_rerun self-test: 21 checks, 2 failed`, with `R11: a raising inherited read re-runs nothing` among the failures (ev/mutants.txt, ev/ci_rerun-mut3.txt). In round 1 it survived at 19 checks, 0 failed.
- Mutation proof at this head (ev/mutants.txt; every mutant restored and the tree left clean):
  - M1, `F[i] == t ||` deleted from rule A: `589 passed, 2 failed` (the RCA 6.1 refusal case and `and names the function and the key`). This reproduces the body's figure without the wall-clock flake.
  - M2, the shared site table's `encl()` never called: `587 passed, 4 failed`. Rules A and B both fail, so the refactored rule B is pinned through the shared table.
  - M3, the ci_rerun exception branch made CLEAR: `21 checks, 2 failed`.
- Self-tests at this head:
  - `ci_rerun self-test: 21 checks, 0 failed`
  - `ci_pause self-test: 29 checks, 0 failed`
  - `inherited_red self-test: OK`
  - `bash -n bus.sh` exits 0
  - `bus self-test: 260 checks, 0 failed`
  - `bash tools/pr/prepr.sh --self-test`: `591 passed, 0 failed`
  - Files: ev/ci_rerun-head.txt, ci_pause-head.txt, inherited-head.txt, bus-head.txt, prepr-head.txt.
  - These match the body's round-2 figures (21; 591 run alone) and its 260 and 29.
- Rule B refactor read by hand: the old loop skipped a key whose file was not a readable `.py`. The new table writes an empty function for such a key, and `$3 != ""` excludes it, so the behaviour is the same. The key is still cut at its first space.
- `git merge-tree --write-tree origin/main 0f1921d315` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`), so there is no conflict. origin/main is at `b99c1a52dc`.
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- The three-dot diff touches no `VERSION`, manifest, release-notes heading, claim file or `*_budgets.json` (ev/files.txt).
- CI: `merge_train.py classify 0f1921d315c6bea11b95d6b958a36b17aa744b98 --pr 4081` printed `GREEN 0f1921d315c6bea11b95d6b958a36b17aa744b98 pending: none red: none`, rc 0, both at the start and again before this verdict (ev/classify-1.txt, ev/classify-2.txt).
- Red checks: the only red is `tests / nightly-status` (ev/red-checks.txt). It is not in the `merge_train.py owed-reds` set, so no answer is owed. The body answers it anyway.
- The live head re-read before return is `0f1921d315c6bea11b95d6b958a36b17aa744b98` (ev/head-live.txt), the head measured.
- Carry audit: the two `dismissed:` carries in the body route (packet: `2 routed, 0 unrouted`).
- No finder's harness is named (packet: "Finder's harness: none named"). The rule-A rows are this reviewer's own probes, carried from round 1 (ev/t.sh, t2.sh, t3.sh) and extended here (ev/t4.sh).
- Out of scope for the review: the checkout holds an untracked entry named `.git\n/`, which this seat did not create. It is not committed, because the brief allows writes only to the return ref. Carry: dismissed: evidence, not a finding
