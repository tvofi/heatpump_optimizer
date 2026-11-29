Fix review: blocked 5d2d42552a8aed635971c140b4105891cf9f27b2 mutation-vacuous: M11 main() run arm bypasses cache_lookup (inline ref-only lookup restored), M15 baseline_candidates drops the `files and` empty-diff guard

bus-nonce: 24969306370a06926b64bb5152b1d0d3

## Block

Round 3 (rounds 1 and 2 blocked 02f40172573b: ci-red, then mutation-vacuous M6-M10). Delta reviewed: `git diff 02f40172573b 5d2d42552a8a` (tests/env_drift.py, tests/entities.py), plus the full three-dot diff against merge base b0a4ae22dee6.

Round 2's M6, M7, M8, M9 and M10 are now killed at this head, and so are my M12, M13 and M16. Two mutants of production lines the body names still survive the PR's `# #3885 carry 2:` block, which is 9/9 PASS under each:

- M11: in `main()`'s run arm, replace `key_inputs, key, entry_path, cached_baseline, why_not = cache_lookup(repo, directory, ref_sha, everything)` with the base's inline lookup (`cache_key_inputs` / `cache_key` / `cache_entry_path` / `cache_load` on `ref_sha` only). SURVIVED. The body says "`env_drift.cache_lookup` is the run's lookup: `main()` calls it", and the check is named "the run's lookup (main())". But that check calls `cache_lookup` directly and never runs `main()`'s capture arm. If `main()` stops calling it, CI's restore-keys bring back the ancestor's entry, the run looks only under the fork point's key, misses, and captures cold: the defect this PR fixes. Round 2's M7 named this same line ("main() lookup baseline_candidates->[ref_sha]"). This head moved the logic out of `main()` and pinned the helper, but not the call site. Outside `tests/env_drift.py` itself, only `tests/entities.py` and the harness reference `cache_lookup`, `baseline_candidates` or `--cache-keys` (grep at the head). So no other script in the suite can kill M11.
- M15: in `baseline_candidates`, `files and reaches(files, ...)` -> `reaches(files, ...)`. SURVIVED. With the default rule, `closure.select([])` returns `mode: full` (measured), so `capture_reaches([])` is True. Without the guard, an ancestor whose tree equals the fork point's (an empty diff) ends the walk and loses the hit. No check walks across an empty diff with the default rule. The checks use `_bl_reaches`, which returns False for `[]`.

To unblock: drive `main()`'s capture-arm lookup (or a seam `main()` provably calls) from a light fork point with an ancestor-keyed entry, and assert the hit (for example the `CACHE HIT ... ref X -> Y` line). Add a walk across a tree-identical ancestor under the default `capture_reaches`.

## Evidence

- Head measured: 5d2d42552a8aed635971c140b4105891cf9f27b2, which is the body's head (`ev/HEAD.txt`). Mutants were applied in a detached worktree at that SHA, each one restored (`restored True`, sha256 equal): `ev/mutants.txt`. The driver runs the block from `# #3885 carry 2:` to `R.section("The tests/features.py freeze` with a minimal R: `ev/run_block.py` (sha1 729a5d529924a5308ee078e812201282a4f20c0a), `ev/mutants.py` (sha1 0158d0c1a47161a8ba4ca926dd612e3bd3c0fa2d). Both are the reviewer's own instruments, not the finder's.
- Null control: unmutated head, same driver: 9/9 PASS, rc 0 (`ev/null_control.txt`).
- KILLED: M6 break->continue, M7 cache_lookup candidates->[ref_sha], M8 --cache-keys shas->[ref_sha], M9 key_inputs=hit_inputs->pass, M10 select drops base, M12 closure-entry guard removed, M13 limit ignored, M16 cache_resolve hit returns ref inputs.
- SURVIVED: M11, M15 (above). M14 (`capture_reaches` drops the `plan["mode"] != "scoped"` arm) also survives, but it is equivalent: `closure.select` returns `run` holding tests/env_drift.py whenever mode is full (`[]`, `.github/workflows/tests.yml` and `tests/closure.py` all gave mode full, env_drift in run, 34 scripts). Not a block.
- Merge with main: `git merge-tree --write-tree origin/main 5d2d4255` exit 0, `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`).
- VERSION, the manifest, RELEASE_NOTES.md, tests/golden/claimed_drift.txt and card_claimed_drift.txt are untouched in the three-dot diff. No budget file changes.
- Finder's harness: the packet reports none named. The body's `ci3885_drift_fork.py walk` figures (14/46/60 at ac9045c22372, 18/42/60 at 1059c04a8b69) were not re-taken this round: the block does not turn on them. The timing figure (347 s vs 179 s) is the earlier head's, as the body says, and was not re-derived.
- CI at this head: `merge_train.py classify 5d2d4255 --pr 3950` printed `WAIT 5d2d42552a8aed635971c140b4105891cf9f27b2 pending: gate red: none` (`ev/classify.log`). The check-runs API shows `gate` failure, `tests / fast (3.14, 4/4)` failure (log tail: `1 TEST SCRIPT(S) FAILED`), `tests / nightly-status` failure, and `tests / closures` and `tests / arch-instrument` in progress. No red answer is given here: classify had not concluded when this blocked verdict was written.
