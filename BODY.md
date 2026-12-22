Adds the `class-ratchet-red` mechanical verdict class so a blocked verdict on a class-ratchet regression routes as a mechanical block without triggering the three-round `## Re-cut` requirement.

Changes (3 files, +5 / -4 lines):
- `tools/audit/seat/bus.sh`: add `class-ratchet-red` to `MECHANICAL_CLASSES` and update its header comment.
- `.claude/workflows/web-fix-wave.js`: add `'class-ratchet-red'` to `VERDICT_CLASSES` and `'class-ratchet-red': null` to `VERDICT_CLAUSES` (no numbered step in `dev/governance/roles/fix-review.md` teaches this class).
- `dev/governance/roles/fixer.md`: add `` `class-ratchet-red` `` to the `**Never for a mechanical-only gap**` paragraph so the role contract, `bus.sh`, and `web-fix-wave.js` stay in exact agreement.

Policy note: `dev/governance/roles/fixer.md` is a policy file; owner (`@tvofi`) approving review is required before merge (`CLAUDE.md`, decision 0009 step 6).

## Head

`69c672fc122b01b219e993ca1ac2a2fda95f0648` (base `origin/main` `775bc0ecf6c9f90d77d75148888fc75efeb1803e`, descendant of `#4829` at `1370c1d8bc7c3376fabb7e1fb0c7e1c7388582a9`).

## Mutation proof

Reverting `class-ratchet-red` independently from each side breaks the corresponding gate:
1. `tools/audit/seat/bus.sh` `MECHANICAL_CLASSES` (drop ` class-ratchet-red `):
   - Parity against `dev/governance/roles/fixer.md`: `HEAD parity ok: 14 classes, contains class-ratchet-red: True`; mutant fails with missing `['class-ratchet-red']`.
   - Live `mechanical_block` against a synthetic `origin/verdict/101` (`class-ratchet-red`): `HEAD mechanical_block(class-ratchet-red) rc=0`; `MUTANT mechanical_block(class-ratchet-red) rc=1`.
2. `.claude/workflows/web-fix-wave.js` `VERDICT_CLASSES` (drop ` 'class-ratchet-red',`):
   - `parseVerdict` on `Fix review: blocked <sha> class-ratchet-red: seams_flagged=52 > 51`: `HEAD parseVerdict class-ratchet-red: class-ratchet-red | seams_flagged=52 > 51`; `MUTANT (reverted VERDICT_CLASSES) parseVerdict class-ratchet-red: other`.

## Null control

- Failing-before probe at `origin/main` `775bc0ecf6c9f90d77d75148888fc75efeb1803e`: `class-ratchet-red` was absent from `MECHANICAL_CLASSES` (`BEFORE: ABSENT`).
- `mechanical_block` on unrelated classes: `introduced-red` returns `rc=0`; `harness` returns `rc=1`.
- `parseVerdict` on unrelated classes: `introduced-red` returns `introduced-red`; `unknown-class-x` returns `other`.
- `tools/audit/seat/bus.sh --self-test` carry-11 suite: all 14 mechanical classes dispatch on round 4 with no `## Re-cut` note (including `class-ratchet-red`), while `root-cause-unanswered`, `preflight-mismatch`, `proof`, `nosuchclass`, and `ci-red` x3 followed by `harness` all refuse.
- Local `bus.sh --self-test` reported 271 checks, 3 failed — all 3 outside this diff: 1 case-collision check on case-insensitive APFS (`push-verdict refuses evidence names that differ only by case, naming both`), and 2 `HPO_SEAT_GEN` checks (`dispatch under a superseded HPO_SEAT_GEN refuses and records nothing`, `dispatch under the current HPO_SEAT_GEN records as before (null control)`).

## Figures

- `node tools/policy/policy_lint.mjs --budgets` — `dev/governance/roles/fixer.md`: lines `312` (cap `315`), `~5202` tokens (cap `5216`), delta `+6` tokens from `5196` at `origin/main` `775bc0ecf6c9f90d77d75148888fc75efeb1803e` (within `<= +24` budget and zero budget raises). `corpus`: `~72274` (cap `72206 +band 500 = 72706`); `role fixer`: `~6268` (cap `5852 +band 500 = 6352`); `always-loaded`: `~3610` (cap `3349 +band 500 = 3849`).
- `node tools/policy/rules_sync.mjs --check` — `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/check-wave-script.mjs` — `310 passed, 0 failed`.
- `python3 tools/audit/seat/review_strength.py --self-test` — `review_strength self-test: 148 checks, 0 failed`.
- `bash tools/audit/seat/bus.sh --self-test` — `271 checks, 3 failed` (all 3 unrelated to this diff; carry-11 `fixer.md` parity, `VERDICT_CLASSES` membership, `class-ratchet-red` round-4 dispatch, and all 5 null controls `ok`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending owner (`@tvofi`) approving review before merge: this diff modifies `dev/governance/roles/fixer.md` (policy; `CLAUDE.md`, decision 0009 step 6).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
