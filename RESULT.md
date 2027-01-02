partial
Not done: `3-trial-tree-test.patch` not applied because `dev/audit/harnesses/r13_workflow_trial/` is absent on `2f84075bd919` (lives on unmerged `origin/handoff-wip/r13-workflow-trial@6a1c65f79576`); `tests/entities.py` and full `governance.yml` CI were not run.
Must land as two PRs: Commit 1 (`8962f6cadf16`) first so base CI grades Commit 2 (`b5b0d5537fb0`).
Branch: `refs/heads/handoff-wip/r13-audit-plan-permanent-agy` at `b5b0d5537fb0b24837e0000edc6ec736f2cb6e98` (base `2f84075bd919`).
Commit 1 (PR 1): `8962f6cadf16195c9a09603349689aafeb2a57d0` — dual-shape `tools/policy/check-wave-script.mjs` (base `audit-plan.js`: `385 passed, 0 failed`, rc 0).
Commit 2 (PR 2): `b5b0d5537fb0b24837e0000edc6ec736f2cb6e98` — repaired `audit-plan.js`, `audit-verify.js` (draft roster path + `{title}` phases), `tools/audit/seat/p3/{plan_check,make_packs,merged_bodies}.py`, `governance.yml`, `INSTRUMENTS.md` + `instruments/p3_*.py.md`, old grader arm removed (`405 passed, 0 failed`, rc 0).
Self-tests on burst2 (`logs/burst2_run.log`, rc 0): `plan_check` 43/43 (real `architect-planner.md`: r13=22.2, r14 computed via `archscore.score.weights()` excluding `duplication_copies`), `make_packs` 5/5, `merged_bodies` 3/3.
Wiring on burst2: `selftest_wiring.py --check` -> 189 self-testing, 189 wired, 0 unwired, 0 controls without run line, 0 index gaps (rc 0).
Live `find` smoke test against round 11 `JUDGE.json`: `D0-s2-01` rc 0; `NO-SUCH-99` refused by name rc 1.
`test_audit_plan.mjs` omitted (all workflow drives live in `check-wave-script.mjs`).
Author: `hpo-fixer <70032254+tvofi@users.noreply.github.com>`.
