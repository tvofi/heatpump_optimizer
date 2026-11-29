Fix review: merge a0a1bb4709bf0f6c46bc081c6379e514557bda9f

bus-nonce: d6d801683e39b7cd9b9e6d637f19ba2c
pending-ci: gate

## Scope

Round 4. Rounds 1 to 3 blocked: ci-red at 02f40172573b, then mutation-vacuous M6-M10 at 02f40172573b, then mutation-vacuous M11 and M15 at 5d2d42552a8a. This round reviews its delta (fix-review.md step 12). `git diff 5d2d42552a8a a0a1bb4709bf` touches only `tests/entities.py`, +58/-2 (ev/delta_stat.txt). The head merges b783a4c49b2c into 5d2d42552a8a. There is no main merge and no production line changes. Round 3's two findings are checked below. This round returns merge, so the re-cut that is owed from the fourth round is not needed.

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK. `role_pack.py render fix-review` rc 0. `review_packet.py render` rc 0 with no refusals; its one advisory is `required-wait`, where classify decides. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the roles are current.
- RESULT head (steps 7, 12): the body names a0a1bb4709bf0f6c46bc081c6379e514557bda9f, the head I measured (ev/HEAD.txt), and the authored head b783a4c49b2c. The head commit chain matches the body.
- RESULT null control: the PR's `# #3885 carry 2:` block, run alone and unmutated from a detached worktree at the head, gives 11/11 PASS, rc 0 (ev/null_control.txt). The driver is ev/run_block.py (sha1 aeb6c19180852dccd4174df8f536992a9d70b633). It is this reviewer's own instrument, not the finder's.
- RESULT mutation (step 1): all 15 mutants were applied in place to `tests/env_drift.py` and the file was restored afterwards (`restored True`, sha256 equal). Output is in ev/mutants.txt; the driver is ev/mutants.py (sha1 9dd762fce955476c3010676e9e30195e510e1b9e). Every mutant is KILLED:
  - Round 3's two survivors. M11 (`main()`'s run arm goes back to the base's inline lookup of the ref only) now fails `main()'s run from a light fork point hits the heavy push's entry ... (#3885 M11)`. M15 (`files and` guard dropped) now fails `under tests/closure.py's rule a tree-identical ancestor continues the walk ... (#3885 M15)`.
  - Earlier mutants, re-run: M6, M7, M8, M9, M10, M12, M13 and M16.
  - My own new mutants: R1 (a hit returns the ref's key), R2 (an ancestor is appended before the stop), R3 (lookup uses the ref-key entry path), R4 (`--cache-keys` prints the ref's key on every line) and R5 (`capture_reaches` is always False).
  - No survivors. M14 is equivalent, as round 3 measured, and was not re-run.
- RESULT M11 check is not vacuous: under M11 its FAIL detail shows the run's banner missing `CACHE HIT` and `ref <fork> -> <heavy>`. Unmutated, it asserts `WORKTREE REFUSED`, which shows the run reached the lookup and stopped at the stubbed worktree.
- RESULT figures (step 8):
  - `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at the head: `ALL 445 checks PASSED`, matching the body (ev/doc_claims.txt).
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - `tests/closure.py select --diff <merge-base>`: `MODE: FULL -- every test script runs`, matching the body (ev/structure.txt).
  - Not re-derived and cited as the fixer's: the `walk` counts (14/46/60 and 18/42/60), the 347 s / 179 s timing and the 56-scenario payload equality. The body says these were not re-taken, and no production line moved since round 1, where the walk counts were re-derived from their named checkouts.
  - Not re-run: the body's `3 of 2812 ENTITY CHECKS FAILED` in `tests/entities.py`. At the head, `tests/features.py` has 105273 lines against the head's frozen budget of 104695 (origin/main's budget is 105810), so the three freeze failures are inherited from the base. CI's fast lanes at this head are cited instead.
- RESULT steps 4, 5: the three-dot diff touches `.github/workflows/tests.yml`, the new harness, the delivery row, `tests/closures.json`, `tests/entities.py` and `tests/env_drift.py`. It touches no claim file, golden fixture, VERSION, manifest, RELEASE_NOTES.md or budget file.
- RESULT step 14: the only `tests/closures.json` change is the new harness's INERT-list line, which the new file earns.
- RESULT step 13: `git merge-tree --write-tree origin/main a0a1bb4709bf` exits 0 with `LEDGER-MERGE: resolved tests/closures.json` and no conflict (ev/merge_tree.txt).
- RESULT step 6: carry 2 of `dev/programme/carries/carry-3885.json` states one seam. The body names no enumeration rule, which is read as a one-seam class, not as compliance by absence, as in round 1.
- RESULT step 10: the body's `## Forward-carry` is none. This PR settles carry 2 of carry-3885.json. Round 1's follow-ups to #3885 (X2, X3, X7, X8) are now pinned by M9, M8 and M10's checks.
- RESULT red checks (step 11): round 3's `tests / fast (3.14, 4/4)` red at 5d2d4255 is in the owed-reds set as `tests / fast (3.14)`. The body answers it under `## Red checks`: the cheaper detector is `tests/doc_claims.py` (38 s; 40 s here), the process state is (b), and no new countermeasure is built. `tests / nightly-status` failure is outside the owed-reds set and is not answered.
- RESULT CI: `merge_train.py classify a0a1bb4709bf0f6c46bc081c6379e514557bda9f --pr 3950` printed `WAIT a0a1bb4709bf0f6c46bc081c6379e514557bda9f pending: gate red: none` on every run from 09:01Z to 09:30Z, 24 runs about 75 s apart (ev/classify.log). The review was complete, so the verdict carries `pending-ci: gate`. When the packet was rendered, `gate` read failure in the check-runs digest while classify read it as pending; `tests / closures` and `tests / coverage` were in progress. `tests / mutation` is green but draws no mutant from production lines under `tests/`, so the targeted mutants above are the proof.
- RESULT self-audit: `carry_audit.py check --body <body> --comments <this verdict>` gives `CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`, rc 0. The body file is a copy of the PR body's Head, Red checks, Forward-carry and Friction sections, taken from the PR read (ev/body_sections.md). The review packet's own carry_audit at the head also read 0 items.
