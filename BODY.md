Lands only after a new mandate that its own rule accepts is in force on the tracking issue.

Round 12 group `R12-GOV-merge-integrity`: enforces the ruleset review rules and approver-App verdict comment on `tools/audit/seat/agy_cloud_admin_merge.py` (integrated onto `#4824`'s `classify_ciproxy_merge`), owns `dev/governance/roles/COMMON.md` and the workflow-executed budget graders (`tests/structure.py`, `tests/cycle_lane.py`) with rule H's bounded residue, monitors all 5 live repository rulesets in `tools/policy/counts.mjs` + `tools/policy/fixtures/required-contexts.json`, and refuses mandate grants whose body past line 1 matches `AGENT_DECLARED`.

- Closes #4595.
- Closes #4596.
- Closes #4612.
- Closes #4646.

Additional issues in this group: `#4645` (code halves `D11-k3-8`, `D11-k3-9`, and in-driver `D11-k2-7` addressed here; config/lane halves remain open on `#4645`), `#4597` (`pending owner confirmation`), and `#4546` (`pending owner confirmation`).

Policy and code-owned paths touched (owner approving review required at merge): `.github/CODEOWNERS`, `tools/policy/budget_raise_gate.py`, `tools/policy/counts.mjs`, `tools/policy/field_coverage.mjs`, `tools/policy/fixtures/required-contexts.json`, `tools/policy/policy_lint.mjs`.

Integration note on `#4824`: `origin/main` at `a8912b46825f` already replaced `check_gh_ci_coverage` in `agy_cloud_admin_merge.py` with `merge_train.py classify --stage merge --ciproxy-lane --json`, where `head_ready.decide` evaluates `introduced` before waiving `pending` checks under a `ciproxy` pass receipt. The `#4645` and `#4596` prework changes were layered directly onto that design (`check_reviews`, `verify_app_verdict`, `proof_watch.newest_app_verdict`, and dead-control coverage for every `raise SystemExit(` line above `run_self_test`).

### Merge notes and pending owner decisions

- `#4646` (merge warning): live mandate `7761231887` (active until `2027-01-15T06:14Z`) contains `orchestrator`, `mandate`, and `seat` past line 1, so `mandate_state` will refuse it once merged until `@tvofi` posts a fresh mandate directly without `AGENT_DECLARED` words past line 1 (or narrows the pattern; note `AGENT_DECLARED` matches `mandate` and `seat` inside human-written successor notes). Undeclared agent posts under the owner account remain inseparable on GitHub's record.
- `#4595` (merge warning): ruling (c) (`H_RESIDUE = ("tests/entities.py", "tests/features.py")`) is quoted from `prework/r12/4595` (routine `r12prework-4595-r2`, 2026-12-19) and is not yet recorded in `dev/programme/RULINGS.md`; approving `.github/CODEOWNERS` confirms it. `dev/governance/decisions/0008-a-seat-identity-distinct-from-the-owner.md:58` still repeats the stale `COMMON.md is not policy` rationale (record left untouched).
- `#4612` (admin read owed): `bypass_actors` on `22628467`, `23937752`, `28726563`, and `28726572` were omitted rather than guessed as `[]` because the 2026-12-19 capture (`origin/r12pre/find/D11-k2`) used a non-admin token; record from an admin read (`_ruleset_objects` documents this).
- `#4645` (non-code halves on `#4645`): `D11-k2-7` toggle retirement / ruleset bypass actor or receipt required context and `verdict/<pr>`/`probe/ci-*` pusher auth require owner ruling plus GitHub ruleset configuration. `D11-k2-10` out-of-driver manual ruleset toggles require a new post-merge CI detector lane. `tools/ci/selftest_closures.json` does not yet list `agy_cloud_admin_merge.py`'s new imports (`tools/pr/dependabot_merge.py`, `tools/policy/budget_raise_gate.py`); left to `ci-autofix.md` rather than duplicating.
- `#4597` (`D11-k2-6`, `pending owner confirmation`): `hpo-approver[bot]` shares orchestrator custody with `hpo-author` (decision 0011) and `merge_pr.sh` owner mode posts as `tvofi` under decision 0013's 2026-10-02 mandate ruling; separating principals requires owner key-custody/App configuration or amending decisions 0011/0013, not unilateral removal of owner mode.
- `#4546` (`D14-k1-1`, `pending owner confirmation`): relaxing exact-head approval binding in `budget_raise_gate.py:641`, `merge_train.py:3250,3734,5742`, or `orchestrator_tick.py:1468` (or `agy_cloud_admin_merge.py` `check_reviews`) conflicts with `CLAUDE.md` rule 2 ("at its head") and `merge_train.py` `_policy_move` ("the train does not re-review"); no gate was relaxed.

## Head

`4c25f7eebffe11527fd608d6d26e88c55822d411` (merge-base `origin/main` = `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T14:17:54Z`).

## Mutation proof

Failing tests committed first (`ca0201677b`, `969e6ebb4a`, `67c904dddf`):
- `proof_watch.py --self-test` failed with `NameError: name 'newest_app_verdict' is not defined` before the fix; passes `56 checks, 0 failed` after.
- `agy_cloud_admin_merge.py --self-test` failed `21/60` (all `#4596` App-verdict arms and `#4645` review/code-owner arms merged); passes `60 checks, 0 failed` after.
- `budget_raise_gate.py --self-test` failed `7/320` (all 7 `AGENT_DECLARED` tokens accepted past line 1); passes `320 checks, 0 failed` after.
- `policy_lint.mjs` failed `FIXTURE VACUOUS: a live ruleset absent from ruleset_objects produced 0 finding(s), 1 required` before the fix; passes `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes` after.

`mutant_run.py --probe --diff a8912b4682...HEAD` proofs (measured at `8b7f0e274872`; `3ed16138c750` and `4c25f7eebffe` only replaced `Path(__file__).resolve().parents[3]` with `repo_root(__file__)` in the three new harnesses):

```text
PROOF tools/audit/seat/agy_cloud_admin_merge.py:252 LINE_REVERT: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/proof_watch.py:302 LINE_REVERT: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/proof_watch.py:308 GUARD_OFF: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
PROOF tools/policy/budget_raise_gate.py:486 GUARD_OFF: killed by tools/policy/budget_raise_gate.py, which the diff changed; green on the head and on an inert edit
PROOF tools/policy/budget_raise_gate.py:485 CONST_SWAP: killed by tools/policy/budget_raise_gate.py, which the diff changed; green on the head and on an inert edit
```

(`budget_raise_gate.py` probes ran with `--in-place` and `env PYTHONPATH=tests/hastub` because the self-test uses git.)

Dead-control enumerator (`python3 -I dev/audit/harnesses/r12_4645_deadctl.py`):
- `RESULT refusal_lines=31`
- `RESULT dead=0`
- `RESULT live=31`

Hand mutants for `#4595` (`python3 -I dev/audit/harnesses/r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>`):
- `RESULT unmutated=PASS`
- `RESULT mutants_killed=13/13` (M1-M13 all killed).

## Null control

- `#4596`: `r12_4596_admin_merge_verdict.py` keeps `refused_with_app_verdict=0/59` at both `a8912b46825f` and `4c25f7eebffe`, while a later non-App `Fix review: blocked` comment is ignored in `agy_cloud_admin_merge.py --self-test`.
- `#4595`: `codeowners_gap.py --self-test` reports `59 probe(s), 20 null(s), 0 wrong` (including non-derived and owner-held residue nulls); `policy_owner_gap.py` and `G2_3.py` drop `unowned_policy_files` from `1` (`dev/governance/roles/COMMON.md`) to `0` while keeping all other files unchanged.
- `#4612`: `r12_4612_ruleset_drift.py` reads `baseline_drift=0` and `null_detected_23698884_change=1` at both ends, and `policy_lint.mjs` asserts `0` findings when live and recorded multi-ruleset objects match.
- `#4646`: a plain single-line mandate (and a mandate with benign human text past line 1) stays `ok=True` in both base and head (`budget_raise_gate.py --self-test` and raw-mandate replay).

## Figures

Commits `3ed16138c750` and `4c25f7eebffe` only replaced `Path(__file__).resolve().parents[3]` with `repo_root(__file__)` in the three new harnesses (`r12_4595_codeowners_mutants.py`, `r12_4612_ruleset_drift.py`, `r12_4645_deadctl.py`); `r12_4612_ruleset_drift.py` was re-run at `4c25f7eebffe`:
- `#4596` companion (`python3 -I dev/audit/harnesses/r12_4596_admin_merge_verdict.py --tree <T> --cache <export>/dev/audit/rounds/round12/D11/s2/cache --conformance <export>/dev/audit/rounds/round12/D11/s2/conformance.py`, harness sha1 `5cbc4ef45a54d88c571eab3af2459ecfbc1089e7`, `conformance.py` sha1 `9aea3c46f83b23d68031b69609600d3f4381c803`): base `ref_verdict_at_head=59 admitted=59/59 admitted_without_app_verdict=18/59 refused_with_app_verdict=0/59`; head `ref_verdict_at_head=59 admitted=41/59 admitted_without_app_verdict=0/59 refused_with_app_verdict=0/59`.
- `#4595` (`python3 -I <export>/G2_3.py`, sha1 `e75683561ba137a92e6ecb7f2a49e2c6a057c2d9`): base `policy files: 86, unowned_policy_files=1 (dev/governance/roles/COMMON.md)`; head `policy files: 86, unowned_policy_files=0`.
- `#4595` (`python3 -I <export>/policy_owner_gap.py`, sha1 `a7cd02d89abea5025e713b0839ea59c873d3a11c`): base `policy_files=54, unowned_policy_files=1`; head `policy_files=54, unowned_policy_files=0`.
- `#4595` (`python3 -I dev/audit/harnesses/r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>`, sha1 `35a6adfc3a47efe2c8d8e3e9444e40c61b58b622`): `unmutated=PASS`, `mutants_killed=13/13` (measured before `repo_root` helper swap).
- `#4612` (`python3 -I dev/audit/harnesses/r12_4612_ruleset_drift.py --rulesets-dir <export>/rulesets_saved`, sha1 `22999ba207f5bd14874d8e3f2a3e0a69c0c1cdb5`, re-run at `4c25f7eebffe`): base `baseline_drift=0 detected_22628467_change=0 detected_23937752_change=0 detected_28726563_change=0 detected_28726572_change=0 detected_unrecorded_added=0 detected_recorded_deleted=0 null_detected_23698884_change=1 uncontrolled_rulesets=4`; head `baseline_drift=0 detected_22628467_change=1 detected_23937752_change=1 detected_28726563_change=1 detected_28726572_change=1 detected_unrecorded_added=1 detected_recorded_deleted=1 null_detected_23698884_change=1 uncontrolled_rulesets=0`.
- `#4645` (`python3 -I dev/audit/harnesses/r12_4645_deadctl.py`, sha1 `887a1119ec6a50551eaa3f27769958a9e38cd110`): `refusal_lines=31 dead=0 live=31` (measured before `repo_root` helper swap).
- `#4646` (raw mandate captures from `origin/r12pre/find/D11-k2`, `mandate_6893738184.json` sha1 `50ab6a7f3ff09f407c4e2ef44a0e669c07c11b7e`, `mandate_7761231887.json` sha1 `9fb074790639b094ec91839d9489716d39d57f8b`, passed to `budget_raise_gate.mandate_state`): base `6893738184=True 7761231887=True null_plain=True`; head `6893738184=False 7761231887=False null_plain=True`.
- `node tools/policy/field_coverage.mjs --only ruleset --ruleset-json <export>/ruleset_23698884.json`: `RESULT read=21 ignored=9 declared_none=0 blind=0 dead=0 refused=0 runs=22`, `FIELD COVERAGE ok`.
- `node tools/policy/field_coverage.mjs --only registry`: `RESULT read=3 ignored=0 declared_none=39 blind=0 dead=0 refused=0`, `FIELD COVERAGE ok`; `--self-test`: `FIELD COVERAGE SELF-TEST ok`.
- `node tools/policy/rules_sync.mjs --check`, `python3 -I tests/layout.py --guard` (`0 refusal(s) against a8912b46825f`), `PYTHONPATH=tests/hastub python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`), `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` (`RESULT classes=14 controls_run=11 void=2 failed=0`), `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (`ALL 476 checks PASSED`), `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` (`ALL 137 closure shrink pins PASSED`).
- `python3 -I tools/audit/archscore/score.py --diff a8912b46825f`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 -I tools/pr/ci_predict.py --base a8912b46825f`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --base a8912b4682`: `34 file(s) with a push site, 13 guarded, 1012 line(s) added since a8912b46825f judged, 0 refused`.
- `prepr.sh` code-keyed run (before `repo_root` helper fix, hit 10-min shell timeout after `machinery ratchet`): `ok policy_lint [143s]`, `ok mutants [350s]`, `ok rules_sync [0s]`, `ok fragments [2s]`, `ok hooks [9s]`, `ok codeowners_gap [5s] RESULT uncovered_files=0 count`, `ok machinery ratchet [51s]`.
- `tests/closure.py select --diff a8912b46825f`: `MODE: SCOPED -- 4 script(s) run, 40 scoped out` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`). Note: full local `tests/entities.py` and `tests/harness_headers.py` hit 10-min shell timeout under shared VM CPU load; targeted `_ruleset_reader_fixture` printed `OK ruleset_reader_fixture moved and null-stable`.

## Red checks

`none` (no PR checks exist before handoff; `ci_predict.py` predicts no reds).

## Forward-carry

n/a: round-12 issues (`#4645`, `#4595`, `#4612`, `#4646`, `#4597`, `#4546`) are on `origin/handoff/audit-r12-roster` rather than `origin/handoff/audit-r11-roster`; owner warnings and unclosed halves are noted above under Merge notes.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
