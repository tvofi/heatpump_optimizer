PR 1 of `R12-DESIGN-REVIEW-READINESS` (design r3 `4f281710fdc67ab6955f682228f8e12f40150be7`, verdict `0e661e37939dbe2f1409bee0c71cc3f71725daed`): verdict vocabulary & alias folding, `introduced-red` mechanical-class lockstep sync, `policy_lint.mjs --verdict-aliases` single extractor, `carry_audit.py check --extra-ref`, and the 2026-12-22 owner rulings in `dev/programme/RULINGS.md`.

`tools/policy/agreement.mjs` is untouched. `VERSION`, manifest version, `RELEASE_NOTES.md`, and all PR 2 files are untouched.

Code-owned paths touched (requiring `@tvofi` approving review per `.github/CODEOWNERS`):
- `dev/governance/roles/fixer.md`
- `tools/audit/carry_audit.py`
- `.claude/workflows/web-fix-wave.js`

## Head

`5b94bb85c6435fa638337a24eeee0900c372a64c`

Base `origin/main`: `08797b8b9ddc05eb1688df3ab9f20e6aa4cc0517`.

## Mutation proof

Each mutation was applied individually on `5b94bb85c6435fa638337a24eeee0900c372a64c`, tested, and restored:

1. Drop alias folding in `.claude/workflows/web-fix-wave.js` `parseVerdict` (`class: taught ? rawCls : 'other'`): `node tools/policy/check-wave-script.mjs` exited red (`308 passed, 2 failed`: `#alias-red key=ci-red route=other expected=ci-red, #alias-conflict key=conflict route=other expected=conflict`; all 13 `VERDICT_ALIASES` entries drifted).
2. Drop `'introduced-red'` from `.claude/workflows/web-fix-wave.js` `VERDICT_CLASSES`: the `bus.sh` `:2436-2440` `comm -23` check printed `missing=[introduced-red]`.
3. Drop `introduced-red` from `tools/audit/seat/bus.sh` `MECHANICAL_CLASSES`: the `bus.sh` `:2430-2433` lockstep check against `dev/governance/roles/fixer.md` diverged (`fixer` includes `introduced-red`, `bus` omits it).
4. Disable alias folding in `tools/policy/policy_lint.mjs` `statsHistogram` (`const aliases = {}`): `node tools/policy/check-wave-script.mjs` exited red (`308 passed, 2 failed`: `#alias-red key=tests-red route=ci-red expected=ci-red, #alias-conflict key=merge-conflict route=conflict expected=conflict`; all 13 `VERDICT_ALIASES` entries drifted).
5. Break `BLOCK_CLASS_ALIASES_LITERAL_RE` in `tools/policy/policy_lint.mjs`: `node tools/policy/policy_lint.mjs --verdict-aliases` printed `policy_lint: could not read VERDICT_ALIASES from .claude/workflows/web-fix-wave.js` and exited `1`.
6. Drop `extra_ref=a.extra_ref` on `tools/audit/carry_audit.py` `check` fold-answer path (`load_dests` call at `FOLD_LINE.search(body)`): `python3 tools/audit/carry_audit.py --self-test` reported `FAIL check CLI (fold path) routes #777 with --extra-ref` (`468 checks, 1 failed`, rc `1`).
7. Drop `extra_ref=a.extra_ref` on `tools/audit/carry_audit.py` `check` finding-row path (`dests = dests or load_dests(...)`): `python3 tools/audit/carry_audit.py --self-test` reported `FAIL check CLI (finding path) routes #777 with --extra-ref` (`468 checks, 1 failed`, rc `1`).

## Null control

- `not-a-real-class` is neither in `VERDICT_CLASSES` nor in `VERDICT_ALIASES`: `statsHistogram` keys it raw (`not-a-real-class`) and `parseVerdict` routes it to `other` (`check-wave-script.mjs` group 14 positive control).
- `blockClassAliases('// no aliases here')` returns `null`, and duplicate keys in `VERDICT_ALIASES` return `null`.
- Taught classes (`root-cause-unanswered` on `#1418`, `product-tradeoff-regression` on `#1429`) agree unchanged across `statsHistogram` and `parseVerdict`, and `parseVerdict` evaluated with only `VERDICT_RE` and `VERDICT_CLASSES` bound (as in `tests/entities.py` `_STATS_BODIES`) stays green for `plain-merge`, `plain-blocked`, `merge-trailing-space`, and `blank-opener`.
- `carry_audit.py check` without `--extra-ref` refuses `#777` on both the fold path and the finding path; with `--extra-ref pr-carry`, `#778` (absent from both `origin/main` and `pr-carry`) still refuses on both paths.
- `bus.sh --self-test` `carry 11` null controls (`root-cause-unanswered`, `preflight-mismatch`, `proof`, unknown class, and mechanical rounds followed by `harness`) all refuse.
- `tools/policy/agreement.mjs` (via `python3 -I tools/policy/agreement_py.py --run`) passes with zero edits (`RESULT divergent=0 unregistered=0 dead=0 refused=0`).

## Figures

- `node tools/policy/policy_lint.mjs --verdict-aliases`: 13 alias keys emitted (10 mapping to `ci-red`, including `required-red`; 3 mapping to `conflict`).
- `node tools/policy/policy_lint.mjs`: `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 281 pins across 12 check classes`.
- `node tools/policy/check-wave-script.mjs`: `310 passed, 0 failed`.
- `python3 -I tools/policy/agreement_py.py --run`: `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`, `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=98.5`, `AGREEMENT ok`.
- `python3 tools/audit/carry_audit.py --self-test`: `carry_audit self-test: 468 checks, 0 failed`.
- `python3 tools/audit/seat/review_strength.py --self-test`: `review_strength self-test: 146 checks, 0 failed`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `bash tools/audit/seat/bus.sh --self-test`: `bus self-test: 262 checks, 3 failed` (all `carry 11`, `MECHANICAL_CLASSES`, `VERDICT_CLASSES`, and `introduced-red` checks passed; see `## Red checks`).
- `python3 tests/closure.py select`: `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).

## Red checks

- Local `bash tools/audit/seat/bus.sh --self-test` reported 3 failures unrelated to this PR:
  1. `push-verdict refuses evidence names that differ only by case, naming both` (`bus.sh` creates `HEAD.txt` and `head.txt` in one directory on macOS case-insensitive APFS; cheaper detector: Linux CI runner).
  2. `dispatch under a superseded HPO_SEAT_GEN refuses and records nothing` and `dispatch under the current HPO_SEAT_GEN records as before (null control)` (direct `seat_gen.py check-env` returns `SUPERSEDED roster gen=1 held=2` rc `1` and rc `0` respectively; none of this PR's diff touches `seat_gen.py` or `bus.sh`'s `HPO_SEAT_GEN` path).
- Full unscoped `tests/entities.py` was not run locally (stops on pre-existing `#4812` failures on `origin/main` and exceeds local runtime); the `_STATS_BODIES` compatibility snippet was verified directly with `node` against `web-fix-wave.js` and `policy_lint.mjs`.

## Unpinned sites

- `mutation-autofix` mutates `custom_components/` only; all 7 mutation proofs above were run directly against the in-tree JS/sh/Python checks for this PR's `tools/`, `.claude/`, and `dev/` diff.

## Forward-carry

none

## Friction

none

## Approval

Pending `@tvofi` approving review (code-owned policy and enforcement paths: `dev/governance/roles/fixer.md`, `tools/audit/carry_audit.py`, `.claude/workflows/web-fix-wave.js`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
