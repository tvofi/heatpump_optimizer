Fix review: blocked bc6238413507129291b04a1d12b4829d5c2e4ff5 policy-lint: dev/audit/rounds/round12/finder-cut/README.md fails policy_lint.mjs [named-docs] (governance / policy-docs and governance / env-matrix red)

Review round: 1
PR: #4802 (fix/r12-finder-cut -> main)
Head SHA: bc6238413507129291b04a1d12b4829d5c2e4ff5
Merge base: b29766d502e072e96fafb72f09778f3cc04d7bbe
origin/main at review: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (v11.0.0)
Role-freshness diff (dev/governance/roles/): empty
merge-tree origin/main HEAD: d9e6a84a97500db081315f68cfd8a44df953127f (rc=0)
PR author: app/hpo-author
Diff scope: 14 added files under dev/audit/rounds/round12/finder-cut/ (13987 insertions, 0 deletions). VERSION, custom_components/heatpump_optimizer/manifest.json, RELEASE_NOTES.md, custom_components/, claim files, and budget files are untouched.

## Blocking finding

1. Required CI checks `governance / policy-docs` (step `Lint the policy corpus`) and `governance / env-matrix` (step `Require each declared environment shape to produce its declared outcome`) failed at `bc6238413507129291b04a1d12b4829d5c2e4ff5`.
   Reproduced locally with `node tools/policy/policy_lint.mjs` (rc=1, `TOTAL: 1 error(s) across 58 policy file(s)`):
   `ERROR [named-docs] dev/audit/rounds/round12/finder-cut/README.md: is named by .claude/rules/ratchet-budgets.md but has no cap in dev/governance/config/policy_budgets.json`.
   Fix: add `dev/audit/rounds/round12/finder-cut/README.md` with a reason to `dev/governance/config/corpus_excluded.json`'s `excluded` list (matching prior round READMEs such as `dev/audit/rounds/round10/catchup/arch-s2/README.md`), or place it under a `POLICY_GLOBS` pattern with a cap in `dev/governance/config/policy_budgets.json`.
   Evidence: `evidence/policy_lint_and_ci.txt`.

## Verification summary

- Scrub commit `bc6238413507`: 3 files, 71 insertions, 71 deletions (`INTAKE.json` 41 lines, `REVERIFY.tsv` 29 lines, `README.md` 1 line). Exact transform check found 0 unexpected edits (scratch-root paths -> `$SCRATCH`, cloud repo path -> `<repo>`, two runbook state exports -> `<orch-state>`). `ref_privacy.py --check --ref 1653a5e63b` reported `71 refused` (rc=1); at `bc6238413507` it reports `0 refused` (rc=0). `ref_privacy.py guard --commits bc6238413507 --over b29766d502` returned rc=0. `tmp_paths.py --check` returned `0 refused, 0 stale allow entries` (rc=0). `ref_privacy.py --self-test`: 145 checks, 0 failed.
- `INTAKE.json`: re-derived from all 409 live `r12-intake` GitHub issues (409 open, 0 closed) using `intake_list.py` plus the `bc6238413507` scrub rules: 0 diffs across 365 findings and 44 rollups, 0 empty harnesses, 0 severity mismatches, 0 orphan rollup members, 0 duplicate issues.
- `REVERIFY.tsv`: re-derived from `INTAKE.json` and `prework-branches.txt` using `reverify_plan.py`: byte-identical (409 rows, 21 seats, max 30 issues per seat, 34/34 `prework/r12/*` branches match live `origin` refs).
- `cut.py`: re-run at `b29766d502` produced byte-identical `CUT-dryrun-b29766d5.json` and `W-dryrun-b29766d5.txt` (`changed=146 pulled_by_closures=31 widened=177`, `D6 OVER ['s1']` at 4742u, rc=1 as expected on pre-resplit `scopes.json`). `tests/closures.json` keys are all in tree (0 missing). Multi-axis dims: none.
- `resplit.py` and `glob_units.py`: at `b29766d502`, exact README totals match (`D6-s11=4331`, `D5-s9=4460`, `D5-s7=4456`), and full pair coverage across D5 (`1099u/4396p`), D6 (`429u/1287p`), and D11 (`1749u/8745p`) has `lost=0 added=0 dups=0->0`.
- `cut_prompts.py`: synthetic prompt test passed (delta, docs, whole byte-identical, `-twin` skipped, D12/D16 ledger blocks, `<none>` D14 block, dropped seat excluded, missing-anchor rc=2 refusal). Referenced CLIs `product_reads.py generality|operation`, `enumerate.py d12-cells --pairs`, and `enumerate.py d16-writes --cells` exist.
- Governance/repo checks: `py_compile` ok; `rules_sync.mjs --check` ok; `fragments_sync.mjs` ok; `codeowners_gap.py --check` (`uncovered_files=0`, rc=0); `brief_lint.mjs` ok; `policy_lint.mjs --pr-body` 0 errors (`red-history` skipped without `--head`); `figure_lint.mjs --pr-body` 0 resolved, 0 not verified, 0 refused; `dev/audit/` is on `tests/closure.py`'s `INERT` list (line 366). Referenced commits `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` and `533daacf8a` exist.
- Mutation proof / null control / D12 matrix / actuator release: n/a (zero production code touched).

## Non-blocking notes

Note: root-cause-unrecorded: PR body `## Red checks` lists `none`, while `governance / policy-docs`, `governance / env-matrix`, and `tests / nightly-status` (non-required; restores `tests/nightly_status.py` from base) are red at head `bc6238413507`.
Note: pending-ci: `tests / closures` and `governance / instrument-self-tests` were still `in_progress` at review time.
Note: resplit-at-main: running `resplit.py` + `glob_units.py` at `origin/main` (`8178ae9f36`, v11.0.0) keeps `lost=0 added=0 dups=0->0` (D5 `1118/4472`, D6 `430/1290`, D11 `1768/8840`) but pushes `D5-s9` (`rest`) to `4602` units (> 4500 cap; `D5-s7` is `4457`, `D6-s11` is `4343`), matching the README's warning about the round-11 tail.
Note: dryrun-count: `README.md` lines 45-46 report 9 not-fired seats (`D0-s1..s3, D3-s1, D6-s4, D6-s6, D8-s1..s3`), omitting `D6-s8..s11` (`sv/da/fi/nb.json`). `scopes.json` at `b29766d502` has 69 non-DX0 seats; `CUT-dryrun-b29766d5.json` fires 56 and omits 13.
Note: scrub-residuals: all pass `ref_privacy.py --check`. Three classes remain in `INTAKE.json`/`REVERIFY.tsv`: (a) `cd <public-account-home>/wt` in 6 `INTAKE.json` lines (3269-3272, 3910, 3925) and 3 `REVERIFY.tsv` lines (3, 4, 118), covered by `PUBLIC_ACCOUNTS` / `CLOUD_ROOTS`; (b) the bare word `scratchpad` (no path) in `INTAKE.json:1678` and `REVERIFY.tsv:238`; (c) synthetic test literal `STATE = "/private/tmp/audit-7/x"` in issue `#4598`'s command (`INTAKE.json:2035`, `REVERIFY.tsv:216`).
Note: intake-parser: `intake_list.py` left `harness_source: []` on 6 findings (`#4590-#4594`, `#4713`) whose issue bodies omit the `refs/heads/` prefix. Of 47 distinct `harness_source` values, 41 exist verbatim on `origin`; 3 carry a `:harness/` suffix (`r12pre/find/D13-k{1,2,3}:harness/`) and 3 are prose examples (`handoff/t`, `handoff-body/t`, `verdict/`).
Note: naming-and-paths: `seats.py` names D1 control seats `D1-s1c..s3c` on `B4`, while `README.md:73` names `box T1 --seats D1-s1-twin,D1-s2-twin,D1-s3-twin`. `cut.py:112` writes `W.txt` alongside `--out` (`$R12/W.txt` in runbook step 2), while `cut_prompts.py:53` directs `<none>`-axis seats to `dev/audit/rounds/round12/finder-cut/W.txt` at the baseline.
