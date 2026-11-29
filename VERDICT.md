Fix review: blocked 02f40172573b0af653be63e46aaf26b2f8c8c943 mutation-vacuous: M7 main() lookup baseline_candidates->[ref_sha], M8 --cache-keys shas->[ref_sha], M9 main() hit keeps ref key_inputs, M10 capture_reaches drops base, M6 walk break->continue

bus-nonce: 09dedcd0b9fff6e60fc50c3a35ca36f5

Round 1 (no `--reviewed-head`; review scope full). Head measured: 02f40172573b0af653be63e46aaf26b2f8c8c943 (`ev/HEAD.txt`), the head the body names.

## Block

The body's five mutants (M1-M5) all pin `baseline_candidates`, `cache_resolve` and `capture_reaches` as library functions, and all five are killed. But the two lines that deliver the fix to CI and to the run are unpinned: no test in the tree runs `env_drift.py --cache-keys`, and none runs `main()`'s cache lookup (`grep` for `--cache-keys`, `baseline_candidates`, `CACHE HIT`, `DRIFT_CACHE_DIR` outside `tests/env_drift.py` finds only the new block and `tests.yml`).

- M7 `tests/env_drift.py:3048` `cache_resolve(repo, directory, key_inputs, baseline_candidates(repo, ref_sha))` -> `[ref_sha]`: SURVIVED. The run path goes back to the pre-fix lookup, a light fork misses again, and the suite stays green.
- M8 `tests/env_drift.py:2911` `shas = baseline_candidates(...) if ... else [ref_sha]` -> `shas = [ref_sha]`: SURVIVED. `tests.yml` gets no restore-keys, so CI never restores the ancestor entry. This reverts the whole claimed effect (60/60 hits, 168 s per light fork).
- M9 `tests/env_drift.py:3052` `key_inputs = hit_inputs` -> `pass`: SURVIVED. `print_cache_hit` then reports the ref's inputs, not the ones the entry was written under, which is the banner the body quotes (`ref 265e061f65e4 -> 7b0ddc205f25`).
- M10 `capture_reaches`: `closure.select(files, base)` -> `closure.select(files)`: SURVIVED. Passing the older commit's closures "the way run.sh gives them" is how the body justifies the rule, and nothing pins it.
- M6 the walk's `break` -> `continue`: SURVIVED. It is near-equivalent, because the diff is cumulative against `ref_sha`, so every older ancestor normally also reaches. It still lets the walk step past a reaching commit to an ancestor whose cumulative diff happens to revert the change. Listed because the driver reports it.

What would settle it: in the existing throwaway repository, drive `env_drift.py --cache-keys <light2> --all` (with a `tests/closures.json` whose env_drift entry matches across commits and a `reaches` that holds), then check the key count and order. Also drive `main()`'s lookup, or a function the two arms share, to a hit under the ancestor's key. Mutants M7-M9 must then fail.

## Findings

- Follow-up: the `walk` figure does not reproduce at this head. Re-run here over the same ref (`walk --count 60 --ref ac9045c22372`, harness sha1 c69cd6dff579538357a377658e3cf42f8e804569, the same file) it prints `14 fork point(s) recorded no baseline; hits before 46, after 60`, where the body says 18 / 42 / 60. It also classifies fd93aa3e9b16 `recorded=yes` (body: `recorded=no`, resolves to 46d0a521befa). The harness takes the closure rule from the checkout, and `tests/closures.json` changed by +31/-6 between 984536019dc8 (where the body measured) and this head. The 60/60 "after" figure reproduces, and so does the null control (every recorded commit resolves to itself). The fixer re-takes the figure at the re-cut head and states that it depends on the checkout. Carry: dismissed: body figure for the fixer's re-cut of this PR, not a code defect (C5 note)

## Red checks

- `tests / fast (3.14, 1/4)` failure (job 141179021250), in the owed-reds set as `tests / fast (3.14)`. All three FAILs are the `tests/features.py` freeze: `105273 lines, above the 104695 tests/features_frozen_budgets.json records`. This red is inherited from the base, not introduced by the PR. The PR touches neither file. At base b0a4ae22dee6 the file has 105273 lines against a budget of 104695, and origin/main fixed it in #3946 (budget 105273). `git merge-tree --write-tree origin/main <head>` gives 24ffe2a598a0, which holds 105273 against 105273. Answered as main's red, which the train's re-proof on current main clears. Root-cause not owed by this PR.

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK; `role_pack.py render fix-review` rc 0; `review_packet.py render` rc 0, refusals none (`ev/review-packet.md`).
- RESULT roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT merge: `git merge-tree --write-tree origin/main 02f40172573b` exit 0, tree 24ffe2a598a0c8f276466173d233042848e0c81b, no conflict.
- RESULT block alone at head: 5/5 PASS (`ev/block_head.txt`, driver `drv/run_block.sh`, built by this reviewer: it extracts the PR's block from `# #3885 carry 2:` to the next `R.section` with a minimal `R`).
- RESULT mutants (`ev/mutants_block.txt`, driver `drv/mutants.py`, built by this reviewer; file restored, sha256 equal): M1-M5 KILLED with the body's named FAILs. M6-M10 SURVIVED. The driver's printed rc is the pipeline's tail, so kill is read from the FAIL lines.
- RESULT `--cache-keys` at this head (`ev/cache_keys_head.txt`): 265e061f65e4 prints 1 key. That is correct, because the closure guard trips: this checkout's env_drift closure adds `custom_components/heatpump_optimizer/flow_anchor.py` over 265e061f65e4's. b0a4ae22dee6 (this PR's GOLDEN_REF) also prints 1 key: the guard holds and the walk stops at once.
- RESULT walk re-run: `ev/walk_ac9045_head.txt` (rc 0; null control passed).
- RESULT structure and scope (`ev/structure_scope.txt`): `STRUCTURE RATCHET PASSED`; `MODE: FULL -- every test script runs`.
- RESULT step 5: no VERSION, manifest, RELEASE_NOTES or claim file in the three-dot diff (`ev/files.txt`). Step 4: no golden or claim file moved; CI's drift lane is cited, not re-run.
- RESULT closure soundness: `tests/closure.py`, `tests/closures.json` and `tools/ci/prelude.py` are gate files (`is_gate_file` True, `select` mode full), so any commit touching them stops the walk. The new lazy import of `closure` on env_drift's cache path is outside env_drift's measured closure, which `derive_closures.sh` records from the `--cache-key` stub. That cannot redden main's re-record and needs no closure change.
- Not re-derived: the 347 s / 179 s timing (needs a warmed 25-minute capture) and the 56-scenario payload equality. Both are the fixer's figures and are cited as such.
- CI: classify exits 1, `RED 02f40172573b0af653be63e46aaf26b2f8c8c943 pending: none red: gate` (`ev/classify.txt`); the gate red is the inherited `tests / fast (3.14, 1/4)` above. `tests / mutation` is green, but per the body it draws no mutant from `tests/` production lines, so it evaluated nothing here.
- The tests.yml restore-keys path: on a restore-key hit, actions/cache's post step saves the ancestor's entry under the fork point's primary key. `cache_resolve` still reads it under the ancestor's key, so the extra entry is harmless.
