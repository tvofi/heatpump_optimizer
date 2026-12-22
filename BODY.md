Implements Round 12 group `R12-EVAL-D12` (card `E12-D12`, non-gating per the owner's ruling of 2026-12-20 ~10:20Z transcribed in `dev/audit/yardstick/round12/EVALUATION.json` on `handoff/r12-evaluation` `15632f0f71`; temporarily carried in finder prompts by `cut_prompts.py` on `handoff/r12-finder-cut` `1ddb3cc11f`).

**Policy path notice:** this pull request touches `dev/governance/dimensions/D12.md` (`dev/governance/**`), which is policy and code-owned and requires the owner's approving review before merging (`CLAUDE.md`).

Updates `dev/governance/dimensions/D12.md` step 1 to:
- cite `python3 -I tools/audit/enumerate.py d12-cells --pairs` (replacing `[--pairs]`, so `tools/audit/enumerate.py --briefs` validates pairs as well as levels and surfaces);
- require the cell ledger format `python3 -I tools/audit/product_reads.py generality --ledger <tsv> --repo .` reads (`<level cell>\t<source>\t<script>::<check>`, one row per cell; exit 0 with `RESULT`, exit 2 `REFUSE` is a ledger to fix, never a finding);
- state that a pair cell counts only on a run whose generator is shown to have drawn it (not walked by hand), and that `--pairs-out` writes witnessed same-config pairs for `d12-cells --pairs --ledger` (all cells: levels, pairs, surfaces; each row or `not run`).

Redundant wording in `D12.md` is tightened to pay for the added specification inside the existing per-file caps (`72/74` lines, `971/997` tokens); `dev/governance/config/policy_budgets.json` is untouched. `VERSION`, manifest version, and `RELEASE_NOTES.md` are untouched. `ADR-R12-025` named by the group brief is not present as a tracked file at this base or on `handoff/audit-r12-plan`.

## Head

`29fbd4b0076a33375e17c3df4a1600008b88627f` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured 2026-12-22T13:35Z).

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --list --diff a8912b46825f7ab650b45c172e1630d8f8c82538...29fbd4b0076a33375e17c3df4a1600008b88627f` -> 0 lines (`rc=0`; doc-only diff, no added `.py` line).

Doc and oracle mutation checks:
- Mutating `d12-cells --pairs` to `d12-bogus --pairs` in a copy of `dev/governance/dimensions/D12.md` and calling `enumerate.briefs` -> `REFUSED_MUTANT: D12 cites \`enumerate.py d12-bogus --pairs\`: no such universe`.
- `python3 -I tools/audit/product_reads.py --self-test` -> `SELF-TEST passed (86 arms)` (`rc=0`).
- Synthetic invalid ledgers against `python3 -I tools/audit/product_reads.py generality --ledger <fixture> --repo .`: `pair` row -> `rc=2` (`'pair two_zone_mode=off & two_zone_mode=on' is no item of this universe as printed`); `surface` row -> `rc=2` (`'surface card custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js' is no item of this universe as printed`); round-11 style without `::` -> `rc=2` (`a row is the item, its source, and \`<script>::<check>\`, tab-separated`); comment-only ledger -> `rc=2` (`no ledger row: a read with nothing cited examines nothing`).

## Null control

At base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`:
- `python3 -I tools/audit/enumerate.py --briefs` -> `ok D12 d12-cells` (does not check `--pairs`).
- `python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/D12/s1/ledger.tsv --repo .` -> `rc=2`, `REFUSE: dev/audit/rounds/round11/D12/s1/ledger.tsv:2: a row is the item, its source, and \`<script>::<check>\`, tab-separated` (that historical ledger holds 193 `level` rows and 6 `surface` rows).
- `node tools/policy/policy_lint.mjs --budgets` -> `dev/governance/dimensions/D12.md`: `74` lines (cap `74`), `997` tokens (cap `997`), corpus `~72268` tokens (cap `72206 +band 500 = 72706`).

## Figures

- `wc -l -c dev/governance/dimensions/D12.md` -> `72 3885 dev/governance/dimensions/D12.md`
- `node tools/policy/policy_lint.mjs --budgets` -> `dev/governance/dimensions/D12.md` `72` / `74` lines, `971` / `997` tokens; corpus `~72242` tokens (cap `72206 +band 500 = 72706`); always-loaded `~3610` tokens (cap `3349 +band 500 = 3849`); role fixer `~6268` (cap `5852 +band 500 = 6352`); role record `~7237` (cap `7405 +band 500 = 7905`); role policy `~9988` (cap `9958 +band 500 = 10458`)
- `node tools/policy/policy_lint.mjs` -> `rc=0`, `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`
- `node tools/policy/rules_sync.mjs --check` -> `rc=0`, `RULES-SYNC ok: every generated rule is the generated form of its source`
- `python3 -I tools/audit/enumerate.py --briefs` -> `rc=0`, `ok D12 d12-cells --pairs`
- `python3 -I tools/audit/enumerate.py d12-cells --pairs` -> `27719` items (`236` level, `27477` pair, `6` surface); `python3 -I tools/audit/check_scopes.py --repo . --population` -> `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`
- `python3 -I tools/audit/product_reads.py --self-test` -> `rc=0`, `SELF-TEST passed (86 arms)`
- `python3 -I tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538` -> `rc=0`, `Architecture score: dS +0.0000 NULL`
- `python3 -I tests/structure.py` -> `rc=0`, `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-eval-d12 --commits HEAD` -> `rc=0`
- `python3 -I tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538` -> `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` (`RUN tests/entities.py`)
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` -> `rc=0`; `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> `rc=0` (`ALL 137 closure shrink pins PASSED`); `PYTHONPATH=tests/hastub python3 tests/layout.py` -> `rc=0`
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> not run to completion on this shared host (terminated after 28 min inside `tests/replay.py --kernels whatif`, past `tests/case_closures.json`'s only `dev/governance/dimensions/D12.md` span `#558 D6 numeric schedule companion`: `3161` `ok` lines, `0` `FAIL` lines after the `a3..a13`/`hb` self-test block); left to CI's `tests/entities.py` gate.
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` -> `rc=0`, `PRE-PR: 29fbd4b0076a33375e17c3df4a1600008b88627f 000000000000000000000000000000 rc=0 elapsed=1676s` (`policy_lint` 62s ok, `mutants` 257s `MUTANTS ok`, `rules_sync` 0s ok, `fragments` 1s ok, `hooks` 10s ok, `codeowners_gap` 4s `RESULT uncovered_files=0 count`, `machinery ratchet` 53s ok, `brief_lint` skip, `field coverage` 639s `FIELD COVERAGE ok`, `agreement lane` 36s `AGREEMENT ok`, `register check` skip, `temp paths` 1s ok, `ref privacy` 2s ok, `shell hazard` 0s ok, `inline walks` 3s ok, `pinned graders` 0s ok, `self-test` skip, `wave-script` 0s `310 passed, 0 failed`, `no version edit` 0s ok, `claim files` 0s ok, `claims hygiene` 1s ok, `closures` skip, `ci predict` 513s `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`, `merged structure` 63s `STRUCTURE RATCHET PASSED`, `diff mutants` skip, `no-copies` skip, `layout guard` 0s ok, `throwaway git` 1s ok, `claims register` skip, `preflight` 0s ok, `pr-body` 17s `PR-BODY: 0 error(s)`, `figures` 0s `FIGURES: 16 resolved, 0 not verified, 0 refused`, `figure blocks` 0s ok, `carry` 1s `CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`, `receipt 29fbd4b0076a written`, `receipt ref ca0246c3cfa32425a20d0db1320c3ba1ce5703fd-code-4c1f12c3db3cfeed7cd4c18fd833769a37c994ec written (lanes code)`).

## Approval

Pending owner approving review before merging (`CLAUDE.md`): this pull request modifies `dev/governance/dimensions/D12.md` (`dev/governance/**`). Card `E12-D12` was accepted and made non-gating by the owner's ruling of 2026-12-20 ~10:20Z (transcribed in `dev/audit/yardstick/round12/EVALUATION.json` on `handoff/r12-evaluation` `15632f0f71`).

## Red checks

`none`

## Forward-carry

Once both `D12.md` and `D16.md` merge, `cut_prompts.py` on `handoff/r12-finder-cut` (`1ddb3cc11f`) no longer needs its temporary `ROUND-12 LEDGER` paragraph for `D12` Carry: dismissed: temporary prompt carrier scoped to retire once `D12.md` and `D16.md` merge (owner ruling 2026-12-20 ~10:20Z).

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
