Implements `R12-OWNER-MERGE-METHODS` (`dev/audit/rounds/round12/merge-methods-study.md`, governance contracts, and permanent Round 12/13 batch-merge & swimlane tooling) with zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or claim-file edits:

1. **Merge-methods empirical study & Round 13 contract (`dev/audit/rounds/round12/merge-methods-study.md`, `dev/governance/roles/{orchestrator,standing-dispatch,standing-merge}.md`)**:
   - Compares merge train, one-by-one admin merge, and pre-joined batch PRs across throughput, lead time, tokens per landed group, runner time, and late reds.
   - Adopts pre-joined batch PRs (`tools/audit/seat/batch_build.py`) + batch-aware `merge_train.py` with gradual Round 12 switchover (`standing-merge.md` retires `agy_cloud_admin_merge.py` at the Round 13 cutover post-`v12.0.0`).
2. **Permanent batch & CI resilience instruments (`tools/audit/seat/{batch_build,merge_train,plan_page,postmerge,roster_sync}.py`, `tools/ci/sweep.py`, `.github/workflows/tests.yml`)**:
   - `batch_build.py` + `batch_build_selftest.py`: pre-merge conflict partitioning, batch join builder, and review-delta checks (`158/158` self-tests pass).
   - `merge_train.py`: `ciproxy` receipt handling when `governance / instrument-self-tests` was superseded/cancelled alongside passing `Gate-Status: PASS`.
   - `postmerge.py` + `roster_sync.py`: multi-group batch PR synchronization so all constituent roster groups update deterministically at merge.
   - `plan_page.py`: swimlane batch & wave visualization and conflict-cluster serial routing.
   - `.github/workflows/tests.yml` + `tools/ci/sweep.py`: single `SLOW_RUNNER` (`host_probe.py > 35s`, `run_attempt == 1`) retry and unrelated-conclusion filtering (`170/170` `sweep.py --self-test` pass).

## Head

`91b422493a83e98a7c5002629efe65fff1a6ef1a` merges `#4955` (`62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf`) into `7b54c19573e5ed71701ea52e1d919b754fb1765b` and unions `dev/governance/roles/standing-dispatch.md` (`35/39` lines, `~488/509` tokens) and `dev/governance/roles/orchestrator.md` (`262/295` lines, `~4216/4251` tokens).

## Approval

Approved under standing owner mandate `7995383668` (`https://github.com/tvofi/heatpump_optimizer/issues/3394#issuecomment-7995383668`, scope: `all`, valid until `2027-01-15T06:14Z`) and owner ruling of `2026-12-25` (`dev/programme/RULINGS.md`: *"the policy texts of `R12-CLASS-CLOSE-GOV` (simplicity, model routing), the round playbook and the merge method may merge after an approving review without tvofi reading them first, under mandate 7995383668"*). Zero `*_budgets.json` caps are raised.

## Mutation proof

Verified by independent self-tests and adversarial Round 4 fix review (`origin/probe/rev-pr-mm-r4-a03febe1` at `91b422493a83e98a7c5002629efe65fff1a6ef1a`) and stand-in CI proxy (`origin/probe/ci-pr-mm-r4-91b42249`):
- `python3 tools/audit/seat/batch_build.py --self-test`: `158 checks, 0 failed` (exit 0)
- `python3 tools/ci/sweep.py --self-test`: `170 checks, 0 failed` (exit 0)
- `python3 tools/audit/seat/merge_train.py --self-test`, `postmerge.py --self-test`, `roster_sync.py --self-test`, `plan_page.py --self-test`: all exit 0
- `node tools/policy/policy_lint.mjs --budgets` & `node tools/policy/policy_lint.mjs`: `0 error(s) across 58 policy file(s)` (`standing-dispatch.md` `35/39` lines `~488/509` tokens; `orchestrator.md` `262/295` lines `~4216/4251` tokens)
- `node tools/policy/brief_lint.mjs`: `0 error(s) across 42 file(s)`
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`
- `python3 tools/audit/seat/selftest_wiring.py --check`: `185 self-testing, 185 wired, 0 unwired`
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD` & `tmp_paths.py --check --ref HEAD`: `0 refused`
- 20/20 `.github/workflows/*.yml` validated with `yaml.safe_load` and `SLOW_RUNNER_STEP` parity check `True`.

## Null control

On pre-PR `origin/main`, multi-group batch PR merges updated only a single primary group in `roster_sync.py`/`postmerge.py`, `plan_page.py` rendered constituent groups without batch swimlane grouping, `merge_train.py` rejected valid `ciproxy` `Gate-Status: PASS` receipts when `instrument-self-tests` was superseded/cancelled, and `tests.yml` had no `run_attempt == 1` `SLOW_RUNNER` (`host_probe.py > 35s`) retry. Zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim files are modified (`git diff origin/main...HEAD -- custom_components VERSION RELEASE_NOTES.md tests/golden` is empty).

## Figures

none

## Red checks

none

## Forward-carry

- Final Round 12 end-of-round throughput numbers from the closing merges are appended in `dev/audit/rounds/round12/merge-methods-study.md` by the closing batch (`R12-CLOSEOUT-AND-CLEANUP` in `dev/programme/rosters/wave-r12-groups.json` on `origin/handoff/audit-r12-roster` at `422d8a128f0`). Carry: dismissed: owned by round-12 R12-CLOSEOUT-AND-CLEANUP on origin/handoff/audit-r12-roster

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
