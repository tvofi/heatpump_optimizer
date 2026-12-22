Implements accepted non-gating card E12-D16 (owner ruling 2026-12-20, `dev/audit/yardstick/round12/EVALUATION.json`, transcribed at `15632f0f71`). Until this PR merges, `dev/audit/rounds/round12/finder-cut/cut_prompts.py` (`1ddb3cc11f`) carries the ledger format in D12 and D16 finder prompts.

This group touches `dev/governance/**` (`dev/governance/dimensions/D16.md`): policy/codeowner/mandate review applies (`CLAUDE.md`, "Where the policy is").

- `dev/governance/dimensions/D16.md`: requires the D16 cell ledger in `product_reads.py operation` format (`<cell>\t<script>::<check>`), re-cut to `python3 -I tools/audit/enumerate.py d16-writes --cells` at the baseline (re-key or drop seed rows naming no item), run through `python3 -I tools/audit/product_reads.py operation --ledger <ledger> --repo .` before reporting (must print `RESULT` and exit 0; exit 2 `REFUSE` is a ledger to fix, never a finding). Tightened prose in *What you are hunting*, *The oracle is the plan*, and *Method* step 1 to stay inside `policy_budgets.json` (no cap raise).
- `dev/audit/rounds/round11/product-reads/operation.tsv`: re-keyed moved `custom_components/heatpump_optimizer/pump_arbiter.py` sites (`1610` -> `1647` `_write domain=?`, `630` -> `553` `_space_target`) for both `idle` and `baseline` rows, matching `enumerate.py d16-writes --cells` at `origin/main` (`a8912b4682`).

Note: `ADR-R12-025` is referenced in the task brief as the approved shape; it is not tracked in this repository.

## Head

`14446d22df4360929de86103224251097d98453b` (measured on base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, 2026-12-22T14:44Z).

## Mutation proof

Reverting `dev/audit/rounds/round11/product-reads/operation.tsv` to `origin/main` (`pump_arbiter.py:1610` and `pump_arbiter.py:630`) causes `tools/audit/product_reads.py operation` to refuse with exit 2 and no `RESULT` line:

- `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 2` at head: `HEAD_RC=0`, `RESULT read=operation universe=686 examined=4 moved=4 reached=2`.
- At `origin/main` ledger (`git show origin/main:dev/audit/rounds/round11/product-reads/operation.tsv` written to a temp file and passed to `python3 -I tools/audit/product_reads.py operation --ledger <file> --repo . --jobs 1`): `BASE_RC=2`, `REFUSE: ...:3: 'write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle' is no item of this universe as printed`.

No production code changed. For `dev/governance/dimensions/D16.md`, `python3 -I tools/audit/enumerate.py --briefs` prints `ok D16 d16-writes --cells` (17 briefs checked), `node tools/policy/policy_lint.mjs` prints `TOTAL: 0 error(s) across 58 policy file(s)`, and `node tools/policy/policy_lint.mjs --budgets` confirms `D16.md` stays within both caps (94/95 lines, ~1491/1523 tokens).

## Null control

The unmodified `origin/main` seed ledger (`dev/audit/rounds/round11/product-reads/operation.tsv`) is refused by `product_reads.py operation` with exit 2 (`REFUSE: ...:3: 'write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle' is no item of this universe as printed`). At head, the re-keyed ledger prints `RESULT read=operation universe=686 examined=4 moved=4 reached=2` and exits 0.

## Figures

- `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 2`: `RESULT read=operation universe=686 examined=4 moved=4 reached=2` (`HEAD_RC=0`). Per-row outcomes: `hold ...pump_arbiter.py:553 _space_target | idle` (`reached`), `hold ...pump_arbiter.py:553 _space_target | baseline` (`reached`), `write ...pump_arbiter.py:1647 _write domain=? | idle` (`moved` for `#1913 GCHV writes`, `#1913 GCHV hold`, `#1913 GCHV write_ints`; `not witnessed: the check does not move` for `#1913 GCHV daytime`, `R9-SW-2 mode writes its option`), `write ...pump_arbiter.py:1647 _write domain=? | baseline` (`moved` for `#1913 GCHV daytime`; `not witnessed: the check does not move` for the other 4).
- `python3 -I tools/audit/enumerate.py d16-writes --cells`: 686 cells at `a8912b4682`.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D16.md 94 95 1491 1523`; `corpus: ~72236 tokens, cap 72206 +band 500 = 72706` (down from 95/95 lines, ~1523/1523 tokens, corpus ~72268).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`; `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/` (stderr carried `fatal: Not a valid object name audit-round2-evidence` because tags are not fetched with `--no-tags`).
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `python3 -I tools/audit/enumerate.py --briefs`: `ok D16 d16-writes --cells` (all 17 brief checks ok).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --files dev/governance/dimensions/D16.md dev/audit/rounds/round11/product-reads/operation.tsv`: `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` (`tests/entities.py`).

## Approval

Pending `@tvofi` approving review (codeowner/policy/mandate review applies): this diff modifies `dev/governance/dimensions/D16.md` (`CLAUDE.md`, "Where the policy is") to carry accepted non-gating card `E12-D16` (owner ruling 2026-12-20, `dev/audit/yardstick/round12/EVALUATION.json` at `15632f0f71`). No `policy_budgets.json` cap is raised (`D16.md` moves from 95/95 lines, ~1523/1523 tokens to 94/95 lines, ~1491/1523 tokens).

## Red checks

`none` from completed checks (`prepr.sh` hit the 600s command-runner wall timeout after `codeowners_gap`, before reaching the remaining steps; see individual step outputs below). Verbatim `prepr.sh` (`GATE_SCOPE=auto PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`) output before timeout:

```
  ok       body path              not directly in a shared root
  ok       merge-base             [0s] a8912b46825f7ab650b45c172e1630d8f8c82538
  ok       receipt                RECEIPT: none: not-ancestor
  ok       transport              [0s] no commit since the merge base writes under tools/audit/handoff/ handoff/
  ok       gate priority          0 (env, .gate-priority, then the critical-path default)
  ok       gate mode              [0s] MODE: SCOPED
  ok       policy_lint            [125s]  FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/ 
  ok       heavy slot             taken slot=1 label=prepr-1624615 expires_at=2026-12-22T15:16:55.371461+00:00
  ok       mutants                [412s] MUTANTS ok: every check this clone could drive turns the acceptance red when it is emptied -- corpus [checkIndex, checkDuplicates, checkBudgets, coverageOverTree, namedDocsOverTree, citationPresenceOverTree, orphanCapsOverTree, requiredContextsOverTree, checkProvenance, rowFreezeOverPlan, ruleBindingOverTree]; record [record-known-bad, checkRecord, checkTableSplit, checkRender, enumSkipLine, badRefLine, checkCounts, CAP_RES, checkPrBody, figureBlockProblems, frictionEntries, frictionKey, recordClassPaths, sunsetMarkerLine]
  ok       rules_sync             [0s] RULES-SYNC ok: every generated rule is the generated form of its source
  ok       fragments              [1s] FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 4 script(s)
  ok       hooks                  [10s] HOOKS ok: 4 wired hook(s) exist and pass their own --self-test
  ok       codeowners_gap         [4s] RESULT uncovered_files=0 count 
```

Remaining `prepr.sh` steps run individually on `14446d22df`:

- `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`: `RC=0` (`ok nonproduction_merges 399 <= 454 + band 5`, `ok churn_per_kilo_product_lines 14739 <= 34898 + band 3636`, `ok target nonproduction_merges 399 <= 406 + band 5`).
- `node tools/policy/brief_lint.mjs`: `RC=0`.
- `python3 -I tools/policy/agreement_py.py --out <tmp> && node tools/policy/agreement.mjs --py-json <tmp>`: `RC=0` (`RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=21.7`, `AGREEMENT ok`).
- `python3 -I tools/audit/fold_ledger.py --self-test && python3 -I tools/audit/fold_ledger.py check`: `RC=0` (`fold_ledger: 0 violation(s)`).
- `python3 -I tools/audit/seat/tmp_paths.py --self-test && python3 -I tools/audit/seat/tmp_paths.py --check`: `RC=0` (`tmp_paths self-test: 50 checks, 0 failed`, `tmp_paths: 0 refused, 0 stale allow entries at HEAD`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `RC=0` (`CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)`).
- `bash tools/pr/prepr.sh --body-check <body-file>`: initially refused for missing `## Approval` (fixed above); re-run passed `BODY_RC=0` (`pr-body ok: PR-BODY: 0 error(s) ...`, `carry ok: CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`, `preflight ok`, `figures ok: FIGURES: 9 resolved, 0 not verified, 0 refused`, `figure blocks ok: figure_block verify: 0 stored block marker(s) refused`, `ref_privacy ok`, `ref_privacy (body) ok`).
- `node tools/policy/field_coverage.mjs`: hit the 600s command-runner wall timeout (exit `-1`) while executing its internal `tests/structure.py` pass under shared host CPU load; left to CI.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: hit the 600s command-runner wall timeout (exit `-1`) at 1979 lines logged (0 `FAIL` lines) past `stamp`/`Tibber` and `SyntaxWarning: "\;"`; left to CI.

## Forward-carry

- `tools/audit/product_reads.py` (`operation` run above): printed `unlisted writer custom_components/heatpump_optimizer/coordinator.py:6858	4`. `coordinator.py:6858` calls `self.hass.services.async_call("weather", "get_forecasts", ..., return_response=True)`, and `weather` is in `READ_ONLY_DOMAINS` in `tools/audit/enumerate.py`, so `d16-writes` excludes it intentionally. `product_reads.py` checks `e["site"] not in sites` without re-filtering `READ_ONLY_DOMAINS`. Carry: dismissed: `weather.get_forecasts` is a read-only call on `READ_ONLY_DOMAINS`, excluded by `enumerate.py d16-writes`, and `tools/audit/product_reads.py` is outside this group's files.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
