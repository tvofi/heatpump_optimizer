Fix review: merge 623b1babf0b814532c2f73d9cfdf2c826333bb0c

bus-nonce: d12e7b079d34641659364823573f84b9

## Evidence

Later round over the reviewed head 1a281ea9a487e71f1d6b728f6173582ec8ecc893 (previous verdict: merge, no findings), scope delta (fix-review.md step 12). Worktrees detached at 623b1babf0 (merge base 356e7dca8c, origin/main 11409a606b at review).

- RESULT delta: the PR's own +/- lines per path (merge base..head against 66f542ec14..1a281ea9a4) are identical on every production, test and golden-fixture path. They differ only on dev/audit/config/supported_installs.json (new `curve-learning` row), docs/setup.md (its generated block: one row, footnotes renumbered), dev/audit/rounds/round4/D6/claims.json and claims.md (C108 106 -> 107 links), tests/golden/claimed_drift.txt (the same config_flow claim re-declared under main's v10.2.2 stamp) and the five mutation-autofix killed_by pins. No custom_components/ line changes in the delta, so the review is not widened.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 623b1babf0` exits 0 (ev/merge_tree.txt).
- RESULT version: VERSION, manifest version and the RELEASE_NOTES.md heading are absent from the three-dot diff.
- RESULT registry row mutant: removing the `curve-learning` row from supported_installs.json at the head makes `tests/doc_claims.py` read `3 of 460 checks FAILED` (setup.md block mismatch, `every options-field gate is a row's or a declared not-user-facing one [commanded]` and its null control) (ev/mut_registry_row.txt). The unmutated head reads `ALL 460 checks PASSED` (ev/doc_claims.txt). The body states 2 of 460 at 0debd8897b, before setup.md carried the row; the third failure is the block mismatch that the regenerated setup.md adds.
- RESULT D6: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` at the head leaves claims.json and claims.md byte-identical (`D6-BYTE-IDENTICAL`), with C108 at 107 links (ev/d6_claims.txt). This settles the harness_headers red the body answers at 5e7be7114e.
- RESULT claims: `env_drift.py --claims-only 356e7dca8c`: `claims hygiene: ... ok`. claimed_drift.txt differs from main by this branch's one config_flow line only.
- RESULT structure: `STRUCTURE RATCHET PASSED`; no budget file in the diff.
- RESULT vacuous probe (round note), `--base 356e7dca8c`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, `ALL 77 FEATURE CHECKS (MODEL SEAM) PASSED` (main's merges add checks over the body's 73), with the matrix check `ok` (ev/kernels.txt).
- RESULT other checks at the head: tests/config_flow_steps.py `ALL 767 checks PASSED`. tests/features.py showed no failing line when its run was cut off at the verdict; CI's `tests / fast` lanes are success at this head (ev/features.txt partial).
- RESULT pins: the five killed_by pins added by mutation-autofix name exactly the five `## Unpinned sites`; each was killed by this seat's own mutants in the previous round, and the production lines they anchor are unchanged.
- RESULT D12 (owner order): the delta adds no production behaviour. The previous round checked the 56-cell matrix, and features_model still asserts it at this head. No new axis is reached.
- RESULT CI: `merge_train.py classify 623b1babf0 --pr 4159` printed `GREEN 623b1babf0b814532c2f73d9cfdf2c826333bb0c pending: none red: none`, exit 0, at 2026-12-09T13:58:07Z (ev/classify.txt). No owed red is open at this head.
- RESULT figures: the body's figures for this delta (C108 107, 460 doc_claims checks, STRUCTURE RATCHET PASSED, claims hygiene ok, probe PASS) re-derive at this head as above. The replay A/B and harness_headers job figures are at 5e7be7114e and were not re-run; both lanes are green at this head.
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable here. classify read over REST and decided GREEN.
