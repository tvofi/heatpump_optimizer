# R13-AUDIT-PLAN-PERMANENT

Base: `refs/heads/handoff-wip/r13-hold-ledger-joined2` (`2f84075bd919e20df1bef111db879414b2e34b6d`), which already carries `R13-POLICY-standin`'s wording in `dev/governance/roles/architect-planner.md` lines 64-66 (`**dS >= +22.2** in round 13, from round 14 over the scored metrics not zero at the fork, \`duplication_copies\` left out`).

Sources: `origin/plan/r13` (`38cd344ea94f`, `dev/audit/rounds/round13/PLAN/source/tool/`) and `origin/probe/pre-t-par-b-audit-plan-permanent` (`7e680031b500`).

## Two-PR landing order (mandatory)

CI grades a pull request with the base commit's `tools/policy/check-wave-script.mjs`. Land in order:
1. **PR 1 — Commit 1 (`8962f6cadf16195c9a09603349689aafeb2a57d0`)**: `tools/policy/check-wave-script.mjs` alone, carrying both old and `P3_BY_FILES` shapes. Verified against base `audit-plan.js`: `385 passed, 0 failed` (`rc=0`).
2. **PR 2 — Commit 2 (`b5b0d5537fb0b24837e0000edc6ec736f2cb6e98`)**: `.claude/workflows/audit-plan.js`, `.claude/workflows/audit-verify.js`, `tools/audit/seat/p3/{plan_check,make_packs,merged_bodies}.py`, `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/p3_*.py.md`, `.github/workflows/governance.yml`, and removal of the old grader arm in `tools/policy/check-wave-script.mjs`. Verified: `405 passed, 0 failed` (`rc=0`).

## Disposition of all 11 findings from `probe/pre-t-par-b-audit-plan-permanent@7e680031b500`

1. **Two PRs (grader before workflow)**: fixed — Commit 1 (dual-shape grader) before Commit 2 (workflow + old half removed).
2. **`R13-POLICY-standin` target sentence**: fixed — already present on `2f84075bd919`; `plan_check.py` matches `**dS >= +22.2** in round 13` and computes round 14+ targets from `--fork-json` using `tools/audit/archscore/score.py` `weights()` and `SCORE_METRICS`, excluding `duplication_copies`. `audit-plan.js` passes `--fork-json ${work}/fork.json`.
3. **Missing `find.py`**: fixed — added `make_packs.py find --register JUDGE.json <id> [<id> ...]` (refuses unknown id by name, exit 1) and updated `audit-plan.js` `ground` prompt.
4. **Missing `TABLE.tsv`**: fixed — `make_packs.py` reads `--register JUDGE.json` directly (legacy `--table` kept optional) and `audit-plan.js` `Read` step 6 passes `--register ${judged} --out ${work}/packs`.
5. **Trial script `small-fix.js` missing tree test**: carried on — `dev/audit/harnesses/r13_workflow_trial/` is absent on `2f84075bd919` (exists only on unmerged `origin/handoff-wip/r13-workflow-trial@6a1c65f79576`); `3-trial-tree-test.patch` applies on that branch.
6. **`fleet` ignoring `asked !== answered` without `rows`**: fixed — always compares `out[i].asked !== out[i].answered`, plus `s.rows` when provided.
7. **Session architect skipping two-revise loop**: fixed — `revisions` reads `args?.revisions ?? 0` in session mode and `owner_decision` is `verdict.verdict !== 'approve' && revisions >= 2`.
8. **Update publish missing `before/PLAN.json`**: fixed — when `delta` is true, publish fetches `origin ${planRef}` and writes `git show FETCH_HEAD:${planDir}/PLAN.json > ${work}/before/PLAN.json`.
9. **`test_audit_plan.mjs` path / CI**: fixed — omitted; all workflow drive checks live in `tools/policy/check-wave-script.mjs`.
10. **`make_packs.py` and `merged_bodies.py` missing self-tests / CI wiring**: fixed — added `--self-test` to both, wired all three (`plan_check.py`, `make_packs.py`, `merged_bodies.py`) into `governance.yml` step `p3-move-ledger-and`, and added `INSTRUMENTS.md` index entries and `instruments/p3_*.py.md` pages.
11. **`audit-verify.js` draft roster path & lint**: fixed — writes `${ROUND_DIR}/roster/wave-r${round}-groups.json`, passes that path to `node tools/policy/brief_lint.mjs`, converts `meta.phases` to `{ title }` objects, and lists the draft seed among architect inputs in `audit-plan.js`.

## Checks executed on `burst2` (log: `logs/burst2_run.log`)

- `node tools/policy/check-wave-script.mjs` at Commit 1 (`8962f6cadf16`): `385 passed, 0 failed`, `rc=0`.
- `node tools/policy/check-wave-script.mjs` at Commit 2 (`b5b0d5537fb0`): `405 passed, 0 failed`, `rc=0`.
- `python3 -I tools/audit/seat/p3/plan_check.py --self-test`: `43 checks, 0 failed`, `rc=0`.
- `python3 -I tools/audit/seat/p3/make_packs.py --self-test`: `5 checks, 0 failed`, `rc=0`.
- `python3 -I tools/audit/seat/p3/merged_bodies.py --self-test`: `3 checks, 0 failed`, `rc=0`.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `189 self-testing, 189 wired, 0 unwired`, `6 control(s) that need a run line, 0 without one`, `0 index gap(s)`, `rc=0`.
- `python3 -I tools/audit/seat/p3/make_packs.py find --register dev/audit/rounds/round11/JUDGE.json D0-s2-01`: JSON record returned, `rc=0`.
- `python3 -I tools/audit/seat/p3/make_packs.py find --register dev/audit/rounds/round11/JUDGE.json NO-SUCH-99`: `unknown finding id(s): NO-SUCH-99`, `rc=1`.

## Not run

- `tests/entities.py` and full `governance.yml` CI.
- `3-trial-tree-test.patch` against `origin/handoff-wip/r13-workflow-trial` (`6a1c65f79576`).
