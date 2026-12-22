Implements Round 12 group `R12-0018-TRIM-DEFINITIONS` for accepted cards `E12-TRIM-INTAKE-ATTRIBUTION` and `E12-TRIM-COVERAGE` option (b) from `dev/audit/yardstick/round12/EVALUATION.json` (identical on `15632f0f71` and `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`), both carrying `gates_finders: false`.

**Policy / code-owned path notice:** This pull request modifies `dev/governance/decisions/0018-objective-function.md` (under `dev/governance/**`, code-owned per `CLAUDE.md` and decision 0018 section 5). Per `ADR-R12-024` (`plan/r12`) and `dev/audit/yardstick/round12/EVALUATION.json`, approval is recorded as relayed under mandate `7761231887` (scope `all`, valid to `2027-01-15T06:14Z`) once the fix reviewer returns `merge`; fallback is owner review if the mandate is not in force at merge.

Changes (2 files, `327` insertions, `37` deletions; no changes to `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`):
- `dev/governance/decisions/0018-objective-function.md`: adds two amendment paragraphs in section 2 (`escapes` for card `E12-TRIM-INTAKE-ATTRIBUTION`; `coverage` for card `E12-TRIM-COVERAGE` option (b)) and matching cross-references in the section 2 and section 5 tables. Discloses both section 5 false moves explicitly, keeps `scopes.json`'s universe unchanged, notes the deletion rule difference against `dev/audit/rounds/round12/finder-cut/cut.py`, notes `D15` recorded `examined=0` (`not_reached: install-1`) across `r12pre/find/D15-k1..k3` and `DX0` was not run, and records that `D1` alone carries an empirical re-examination null control in round 12.
- `dev/audit/rounds/round11/evaluation/escapes.py`: requires the `reporting_pass` header column (all 9 required columns checked regardless of column order), checks row field counts, validates `reporting_pass` against `PASS_RE` (`-` or `[A-Za-z0-9][A-Za-z0-9._-]*`), refuses `-` or invalid tokens in `--next-round-passes` (default `r12pre`, empty string `""` for the unamended literal reading), refuses `owner`/`outside` (case-insensitive) carrying a next-round pass, excludes `window=in` rows with a next-round pass from `window=in`, `UNOWNED`, `REPORTERS`, and `RCA_TRACKED` (reporting them under `window=next_round` and `NEXT_ROUND_FINDS`), prints `NEXT_ROUND_UNRELEASED` for `window=unreleased` rows with a next-round pass, prints `REPORTING_PASSES` over all `window=in` rows, and adds `--self-test`. `dev/audit/rounds/round11/evaluation/escapes_hand.tsv` (round 10's frozen 8-column ledger) is left untouched.

`R12-EVAL-COVERAGE-READ` (`tools/audit/seat/round_metrics.py`) waits on this group per `ADR-R12-025` to implement option (b)'s intake-sweep rows; keeping coverage-credit enforcement out of `escapes.py` preserves single-owner separation.

## Head

140187e898a5ef8ee016f6a91f44f0a1a6bfa5eb

Measured against merge base `a8912b46825f7ab650b45c172e1630d8f8c82538` (`origin/main`).

## Mutation proof

`tools/audit/seat/mutant_run.py` skips `dev/` and `tests/` (`fixer.md` step 2):

- `python3 -I tools/audit/seat/mutant_run.py --list --diff origin/main...HEAD` -> exit `0`, empty output.
- `python3 -I tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'dev/audit/rounds/round11/evaluation/escapes.py:67 LINE_REVERT' --cmd 'python3 -I dev/audit/rounds/round11/evaluation/escapes.py --self-test'` -> `mutant_run: refusing: --mutant 'dev/audit/rounds/round11/evaluation/escapes.py:67 LINE_REVERT' is not a mutant this diff draws (see --list)`.

Per `fixer.md` step 2, every added predicate in `dev/audit/rounds/round11/evaluation/escapes.py` was mutated by hand in a temporary copy and run under `python3 -I <copy> --self-test` (`11/11` killed; the initial pass caught `dash_in_passes_disabled` surviving because `evaluate()` also refused `-` as an install-reporter pass, fixed by asserting the exact `REFUSED --next-round-passes:` line before re-running):

- `KILLED missing_col_disabled rc=1 ()`
- `KILLED row_width_disabled rc=1 ()`
- `KILLED pass_re_disabled rc=1 (escapes self-test: 44 checks, 10 failed)`
- `KILLED dash_in_passes_disabled rc=1 (escapes self-test: 44 checks, 1 failed)`
- `KILLED parse_passes_bad_disabled rc=1 (escapes self-test: 44 checks, 1 failed)`
- `KILLED install_reporter_guard_disabled rc=1 (escapes self-test: 44 checks, 4 failed)`
- `KILLED install_reporter_case_disabled rc=1 (escapes self-test: 44 checks, 2 failed)`
- `KILLED next_round_filter_disabled rc=1 (escapes self-test: 44 checks, 4 failed)`
- `KILLED next_in_filter_disabled rc=1 (escapes self-test: 44 checks, 3 failed)`
- `KILLED next_unrel_filter_disabled rc=1 (escapes self-test: 44 checks, 1 failed)`
- `KILLED out_row_excluded_bug rc=1 (escapes self-test: 44 checks, 5 failed)`
- `MUTANTS 11/11 killed`

`dev/audit/rounds/round11/evaluation/escapes.py --self-test` at head: `escapes self-test: 44 checks, 0 failed` (exit `0`).

## Null control

Failing test first on unmodified `escapes.py` at `a8912b46825f7ab650b45c172e1630d8f8c82538` with a 9-column ledger containing a released `r12pre` row (`window=in`, `reporter=programme`, `owner=none`, `reporting_pass=r12pre`), an unreleased `r12pre` row (`window=unreleased`, `owner=D2`), an owner row (`window=in`, `reporter=owner`, `owner=D3`, `reporting_pass=-`), and an unruled sweep row (`window=in`, `owner=none`, `reporting_pass=adhoc`): unmodified `escapes.py` exited `0` with `window=in	rows=3	D3=1 none=2` and `UNOWNED R11-HOTFIX-SWEEP-REL,R11-HOTFIX-UNRULED` (silently ignoring `reporting_pass` and counting `r12pre` as an escape and unowned).

At head (`escapes.py --self-test`, `44` checks, `0` failed):
- `E12-TRIM-INTAKE-ATTRIBUTION` unreleased null control: `window=unreleased`, `reporting_pass=r12pre` stays out of `window=in` under both `--next-round-passes r12pre` and literal `--next-round-passes ""`, appearing only in `window=unreleased` and `NEXT_ROUND_UNRELEASED`.
- Unruled/wrong-case/install-report null control: `reporting_pass=adhoc`, `reporting_pass=R12PRE`, and `reporter=owner`/`reporting_pass=-` stay in `window=in` (and the `none` rows stay in `UNOWNED`).
- False-move guard: `reporter` in `owner`, `Owner`, `outside`, `OUTSIDE` with `reporting_pass=r12pre` is refused (`rc=1`).
- Missing column (`reporting_pass` absent), short/wide row (`8` or `10` fields under a `9`-column header), empty ledger, invalid `reporting_pass`, and `--next-round-passes -` are refused (`rc=1`).

`E12-TRIM-COVERAGE` option (b) structural null controls measured across all 19 `dev/audit/config/scopes.json` dimensions between `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` and `a8912b46825f7ab650b45c172e1630d8f8c82538` (using `tools/audit/check_scopes.py` `resolver`, `git diff --name-status -M`, `tests/closures.json`, and `git ls-remote origin refs/heads/r12pre/find/*`; read-only probe, because the tracked coverage reader belongs to `R12-EVAL-COVERAGE-READ`):
- `changed` (modified/added/renamed/deleted since `20d2f3a9e5`), `closure_inv` (unchanged files whose `tests/closures.json` closure reads a changed file), unrun (`DX0`), `not_reached` (`D15`'s `install-1`, `examined=0` in `r12pre/find/D15-k1..k3`), and whole-scope (`D11`, `D13`, `DX0`) cells all return `0` credited.
- Per-dimension counts (`dim mode uni chg cl_inv unchg swept emp_null`):
  - `D0 delta uni=3 chg=3 cl_inv=0 unchg=0 swept=True emp_null=none`
  - `D1 delta uni=129 chg=33 cl_inv=0 unchg=96 swept=True emp_null=D1-twin`
  - `D2 delta uni=129 chg=33 cl_inv=0 unchg=96 swept=True emp_null=none`
  - `D3 delta uni=215 chg=62 cl_inv=26 unchg=127 swept=True emp_null=none`
  - `D4 delta uni=18 chg=11 cl_inv=0 unchg=7 swept=True emp_null=none`
  - `D5 docs uni=1119 chg=116 cl_inv=26 unchg=977 swept=True emp_null=none`
  - `D6 docs uni=430 chg=65 cl_inv=0 unchg=365 swept=True emp_null=none`
  - `D7 delta uni=129 chg=33 cl_inv=0 unchg=96 swept=True emp_null=none`
  - `D8 delta uni=6 chg=1 cl_inv=0 unchg=5 swept=True emp_null=none`
  - `D9 delta uni=130 chg=34 cl_inv=0 unchg=96 swept=True emp_null=none`
  - `D10 delta uni=151 chg=44 cl_inv=0 unchg=107 swept=True emp_null=none`
  - `D11 whole uni=1770 chg=112 cl_inv=4 unchg=1654 swept=True emp_null=n/a-whole`
  - `D12 delta uni=129 chg=33 cl_inv=0 unchg=96 swept=True emp_null=none`
  - `D13 whole uni=1 chg=0 cl_inv=0 unchg=1 swept=True emp_null=n/a-whole`
  - `D14 delta uni=1 chg=0 cl_inv=0 unchg=1 swept=True emp_null=none`
  - `D15 delta uni=1 chg=0 cl_inv=0 unchg=1 swept=True emp_null=none` (`not_reached: install-1` across `D15-k1..k3`, `0` findings)
  - `D16 delta uni=129 chg=33 cl_inv=0 unchg=96 swept=True emp_null=none`
  - `D17 delta uni=136 chg=35 cl_inv=0 unchg=101 swept=True emp_null=none`
  - `DX0 whole uni=1 chg=0 cl_inv=0 unchg=1 swept=False emp_null=n/a-whole`
- Empirical re-examination null control: `D1` only (`D1-s1`..`D1-s3` twin seats at round 12's close); the other 15 credited dimensions have none in round 12.

## Figures

- `python3 -I dev/audit/rounds/round11/evaluation/escapes.py --self-test` -> `escapes self-test: 44 checks, 0 failed` (rc `0`)
- `python3 -I tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL` (rc `0`)
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (rc `0`)
- `node tools/policy/policy_lint.mjs --budgets` -> rc `0` (always-loaded `~3610` <= `3849`, corpus `~72268` <= `72706`, role fixer `~6268` <= `6352`, role record `~7237` <= `7905`, role policy `~9988` <= `10458`)
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 321b384aaaa8` (rc `0`)
- `python3 tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538` -> `MODE: SCOPED -- 0 script(s) run, 44 scoped out.` (rc `0`)
- `python3 -I -c "import json,collections;d=json.load(open('dev/audit/rounds/round12/finder-cut/INTAKE.json'));print(len(d['findings']),len(d['rollups']),dict(sorted(collections.Counter(r['severity'] for r in d['findings']).items())))"` -> `365 44 {'critical': 1, 'high': 16, 'low': 225, 'medium': 123}` (rc `0`)
- `git diff --name-status -M 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 a8912b46825f7ab650b45c172e1630d8f8c82538 | wc -l` -> `549` (rc `0`)
- `git ls-remote origin 'refs/heads/r12pre/find/*' | wc -l` -> `54` (`D0`..`D17`, 3 slices each; `DX0` absent) (rc `0`)

## Red checks

`none`

## Forward-carry

- `R12-EVAL-COVERAGE-READ` (`tools/audit/seat/round_metrics.py`): implements the coverage credit read for option (b) of card `E12-TRIM-COVERAGE` using the conditions and `tests/closures.json` deletion rule recorded in `dev/governance/decisions/0018-objective-function.md` section 2. Carry: dismissed: `R12-EVAL-COVERAGE-READ` is planned on `plan/r12` (`ADR-R12-025`) and is not yet a group of `wave-r11-groups.json`; decision 0018 section 2 already records the rule it implements.
- `dev/audit/rounds/round12/evaluation/finalise.sh` line 90 invokes `escapes.py` with default `--ledger` (`escapes_hand.tsv`, round 10's frozen 8-column ledger); any round 11+ ledger passed to `escapes.py` must carry `reporting_pass`. Carry: dismissed: `round11/OBJECTIVE.json` records no round-11 escapes ledger exists, and `escapes_hand.tsv` covers round 10 only.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
