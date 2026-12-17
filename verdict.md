Design review: approve a04bd04543a700fcb472bce2ec94aa426b4f0de8

Round 3 (final). Group R11-SHARED-LIST-FRAGMENTS (parts C2a, C2b, C2c, S3a, S3b). This round reviews the delta `git diff 09cfedea39 a04bd04543` (DESIGN.md only, +136/-22) and checks whether round 2's required change (verdict at 9166be1f56) and notes n9-n12 are resolved. I checked them against `origin/main` 99d5cea938, which is the SHA the note reads, so every line reference resolves as cited. I worked from a detached worktree at the handoff SHA. I reran nothing; this design has no code. The harness reports no token count for this seat.

The claims-autofix retirement is the orchestrator's decision under mandate 7761231887, quoted in the note under "Decisions, binding". This review does not re-route it, and no decision is left open.

## Round-2 required change (R9), resolved

- Sweep. I reran the note's `git grep` at 99d5cea938 and got the same 4231 lines in 2742 files. Every site round 2 named is now assigned to a part:
  - C2a: `tools/pr/prepr.sh:3110-3135`.
  - C2b: `tools/release/stamp.py:159-162`. This is the one `CLAIM_FILES` tuple; the loop at `:3197` iterates it, as the note says. Also `tools/audit/seat/orchestrator_tick.py:137` and `:1508-1525`.
  - C2c: `tools/audit/seat/merge_train.py:1135-1155` with its K15 self-test, `orchestrator_tick.py:4819-4867`, and `tools/pr/app_approve.sh:334`/`:514`.
  - S3a: `tools/policy/agreement.mjs:493` with its twin `tools/policy/agreement_py.py:325`.
- #527 pin and stale closure entries. These now land in C2c together with the deletion, which is the move this round asks about. I checked it on its own below.
- d1 and d2 are sound. `tests/features.py:43540-43548` and `tests/entities.py:39012-39112` do swap `BUDGET_FILE` for a scratch table. `tools/pr/prepr.sh:2522-2541` does copy `budget_raise_gate.py` alone into a throwaway repository (to `.claude/workflows/`), so a loader that resolves through `__file__` and is copied beside it is the right constraint.

## The legacy-file deletion moved from the stamp into C2c

- Stamp atomicity holds. `STAMP_WRITES` (`tests/env_drift.py:2334`) covers neither `tests/closures.json`, `tests/case_closures.json` nor `tests/closure.py`. `closure.py`'s PHANTOM check (`tests/closure.py:2478-2492`) refuses a committed closure that names a missing file. So a stamp that deleted the files would have been red on main with no way to repair itself.
  - After the move, the first stamp after C2b writes only predicate members: `M` of both legacy files, `A` of `released/v<X>.txt`, and `D` under `claims/{solver,card}/`.
  - The deletion lands in a PR whose own gate runs `closure.py`. C2c touches `tests/closure.py` and `tests/closures.json`, which are `GATE_FILES` (`:503-505`), so that gate is FULL.
- The `raw_six` pin holds before and after the move.
  - At 99d5cea938, all six paths are in `tests/card_drift.mjs`'s committed closure (150 entries).
  - Until C2c, `card_claimed_drift.txt` survives the stamp as a header-only file, so the pin is untouched in that window.
  - In C2c, the file, its `raw_six` row and the stale entries go in one diff. The five remaining paths are each in the 150, so `set(raw_six) < old_drift` holds at C2c's head. The "full merge does not drop files" pin (`:4227`) holds too, once the closures entry is pruned in the same diff.
  - The legacy files appear in no `inert_reads` entry.
- The may-drift and claims window is consistent with one exception, given as n14 below.
  - C2a leaves both legacy files byte-for-byte and moves `_may_drift` to `may_drift.txt`.
  - Old-format stamps between C2a and C2b keep the legacy `# may-drift:` lines (`restore_suspended`, `rewrite_claims` at `tools/release/stamp.py:639`/`:689`), and n6 carries fragments across them.
  - From C2b on, the stamp archives the legacy claims, and the `claims-autofix` job and the legacy arm of `inherited_claims_error` stay live until C2c removes them together. No window has an inherited red without its repairer.

## Notes for the fixer

- n14. C2c's deletion removes every `# may-drift:` line from `tests/golden/claimed_drift.txt` in its own three-dot. Under C2a's legacy rule, "a `# may-drift:` line a branch removed from the legacy file reads as a `suspend-may-drift:`", which yields 20 suspensions without a claim (`SUSPENDED WITHOUT CLAIM`). The first stamp after C2b does the same if its "header comments" drop those lines.
  - The fix: the inference reads nothing when the legacy file is absent at head. The legacy arm retires in C2c with the other legacy arms. C2b's compaction keeps the legacy `# may-drift:` lines, as today's `rewrite_claims` does.
  - Failing tests: `env_drift.py --claims-only HEAD^1` passes on a post-C2b stamp tree and on C2c's tree. Carry: R11-SHARED-LIST-FRAGMENTS (item n14)
- n15. The legacy file holds 20 `# may-drift:` entries (`tests/golden/claimed_drift.txt:70-184`; line 45 is prose). The note says "the 19 `# may-drift:` lines" in C2 shape and "20 names" in the null control. `may_drift.txt` takes all 20, or C2a's own coverage check reports `MAY-DRIFT UNCOVERED`. Carry: R11-SHARED-LIST-FRAGMENTS (item n15)
- n16. `tests/golden/may_drift.txt` is a file, so it does not go in `UNIT_DIRS` (`tests/closure.py:487`). `_is_real_file` (`:1795-1802`) answers `is_dir()` for a `UNIT_DIRS` entry, so the file would read as missing: the trace drops it, or PHANTOM refuses it. It stays an ordinary closure path. Carry: R11-SHARED-LIST-FRAGMENTS (item n16)
- n17. The unit `tests/golden/claims/` counts as real only while the directory exists (`:1800-1801`), and C2a carries no fragment. Main therefore has no such directory from C2a's merge until a fragment or the first `released/` archive lands. A re-derivation in that window records no unit, and the first fragment PR selects an unmeasured path.
  - C2a either seeds the directory with a classified non-fragment file, exempted by name from n1's refusal, or answers this case explicitly in `select`.
  - Pin: an added `tests/golden/claims/solver/x.txt` selects `tests/env_drift.py` and `tests/card_drift.mjs` on C2a's tree. Carry: R11-SHARED-LIST-FRAGMENTS (item n17)
- n18. The stale `tests/closures.json` entries for the deleted files are repaired in C2c with `python3 tests/closure.py prune`, the remedy PHANTOM itself names (`:2492`). This is not a re-derivation: `gate-scoping.md` forbids a full `derive_closures.sh` off Linux. `tests/case_closures.json:328` is edited in the same diff. Carry: R11-SHARED-LIST-FRAGMENTS (item n18)
- n19. Legacy claim lines that a branch adds between the first stamp after C2b and C2c's merge would be deleted by C2c unarchived. C2c merges only when both legacy files at `origin/main` hold no claim line. If a branch lands one first, C2c waits for the next stamp, which archives it; a pull request may not write under `released/` (n1). Carry: R11-SHARED-LIST-FRAGMENTS (item n19)

## Checked and holding

- n9-n12 are folded in as constraints.
  - n9 cites `GOLDEN_REF` with `tests/env_drift.py:1399`/`:2986`.
  - n10 makes the `--budget-paths` spawn fail closed.
  - n11 lists the `tests/entities.py` clusters by part.
  - n12: I verified that `claim-files.md`'s `paths:` is already `tests/golden/**`, and that `ci-autofix.md`'s two legacy globs leave in C2c's policy diff.
- The seams, the R6 identity rules, the S3 p1/p2 split, the sibling-design supersession (R8) and the K1 -> C2 -> S3 after-edges are unchanged from round 2, where they held. C2c's after-edge ("first stamp after C2b") and its new failing tests (`card.mjs` and the #527 guard pass with both legacy files deleted) match the move.
- I spot-checked the cited sites at 99d5cea938, and each matches the note's description: `stamp.py:159-162`, `orchestrator_tick.py:137`/`:1508`, `merge_train.py:1135-1155`, `prepr.sh:2522-2541`, and `features.py:43540-43548`.
