Fix review: merge 0e5e3c7efdb0c3792ef6243e647ca91c6f895214

bus-nonce: 82b7e8e47dfada6efd5a972dc4b40a08
pending-ci: gate

## Scope

Round 1, full review (no reviewed head). PR #3962 by dependabot[bot]: one commit, five hash-locked files under `tests/` (requirements-build, -ci, -coverage, -nightly-ha, -typing); 16 distinct packages, 18 pin blocks changed. No `custom_components/` line, no new tracked file, no budget, closure, claim or golden file.

## Evidence

- RESULT hash-lock: every changed pin block re-checked against PyPI's JSON API for its new version (`ev/pypi_hash_check.py`, built by this reviewer, not a finder's harness; output `ev/pypi_hash_check.out`): `RESULT changed-pins=18 bad=0`. Each block's sha256 set equals PyPI's file-digest set exactly (0 hashes absent from PyPI, 0 missing, 0 carried over from the previous version), so the stale-hash class recorded in `dev/audit/rca/r10-rca-dependabot-stale-hash.md` does not recur here.
- RESULT body figures: the body's 16-row update table matches the diff's version lines one for one (packaging and pyyaml appear in two files each, hence 18 blocks).
- RESULT mutation (step 1): not applicable; the diff writes no production code line, so no mutant exists to draw. CI `tests / mutation` success is cited, not re-run.
- RESULT finder's harness (steps 2, 3, 6, 9): none named and none owed; a Dependabot bump carries no finding. Class: one seam (the five lock files), none enumerated outside the diff.
- RESULT claims and versions (steps 4, 5): `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` untouched at the three-dot diff; no claim file touched.
- RESULT merge (step 13): `git merge-tree --write-tree origin/main 0e5e3c7e` exit 0 at origin/main b34a7a23 (`ev/merge-tree.out`); merge base is origin/main's tip.
- RESULT step 14: no instrument number moves in the diff.
- RESULT install: the hash-locked installs themselves ran green in CI at this head (`tests / typing`, `tests / fast (3.14, 1/4..4/4)`, `tests / browser`, `tests / arch-instrument`); cited, not re-run.
- CI: `merge_train.py classify 0e5e3c7e --pr 3962` polled 12:56-13:26 UTC, every ~75 s, last line `WAIT 0e5e3c7efdb0c3792ef6243e647ca91c6f895214 pending: gate red: none` (`ev/classify-last.txt`); the earlier `gate` failure (job 141344020374) is its own `FAIL run(s) [46259984421] at this head are still being judged`, not a test failure. `tests / closures` and `tests / coverage` were still running at render. Hence `pending-ci: gate`.
- Reds outside the owed set (`merge_train.py owed-reds`), neither answered nor blocking: `tests / nightly-ha (stable)` and `tests / nightly-ha (2025.2.0)` fail `a5:pages_ok` (`raised=['grid:InvalidData']`) and `run:exit_status` (2025.2.0 also `contract:probes_agree`, on `SensorDeviceClass.TEMPERATURE_DELTA` absent upstream); these check the integration against the Home Assistant container, whose only input this diff moves is `py-spy` 0.4.3 -> 0.4.4; not attributed to this diff, not re-measured on main by this seat. `tests / nightly-status` grades main.
- Head re-read before return: `refs/pull/3962/head` is 0e5e3c7efdb0c3792ef6243e647ca91c6f895214 at 13:26 UTC, the head measured.
