Completes `R12-OWNER-PROPOSAL-TRIAGE` and `R12-OWNER-PROPOSAL-BUILD` per owner ruling of `2026-12-26`: triages all 13 local Round 12 proposals (`P870`–`P882`) and builds both accepted non-`PR-MM` proposals permanently into the tree with zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim edits:

1. **Round 12 proposal triage addendum (`dev/programme/triage/r12-roundend.md`)**:
   - Records measured cost/benefit rulings for `P870`–`P882`: `P870` (`replan.py` Carbon batching/speculative/stamp-every-4 model) `ACCEPT` and built; `P871` (`ci_ratchet.py` jobless cancelled push guard) `ACCEPT` and built; `P872`–`P881` ruled with citations (`ALREADY-BUILT` / `SUPERSEDED` / `REFUSE`); `P882` (`refs-differ-only-in-case`) ruled `DEFER` with active `--ref-format=reftable` workaround and explicit re-evaluation condition.
2. **`P870` permanent build (`tools/plan/replan.py`, `tools/plan/group_costs.py`)**:
   - Models Carbon batching, speculative pre-work, and stamp-every-4 cadence in the planner and cost table so `plan.html` reflects realistic data-backed ETAs without excessive stamps.
3. **`P871` permanent build (`tests/ci_ratchet.py`)**:
   - Guards against jobless cancelled push runs in `ci_ratchet.py` (`90/90` self-test checks passing).

## Head

`db0bff1158c3b753ca155f49ed9a2e730d90177c` adds the `P870`–`P882` triage addendum and permanent `P870` + `P871` builds on top of `origin/main` (`PR-MM r4`).

## Approval

Approved under standing owner mandate `7995383668` (`https://github.com/tvofi/heatpump_optimizer/issues/3394#issuecomment-7995383668`, scope: `all`, valid until `2027-01-15T06:14Z`) and explicit owner directives of `2026-12-26` (`R12-OWNER-PROPOSAL-TRIAGE`, `R12-OWNER-PROPOSAL-BUILD`) and `2026-12-28` (`replan.py` batch/stamp realism).

## Mutation proof

Verified by adversarial Opus review (`origin/probe/rev-proposal-triage-build-d8692b58` -> `Fix review: merge db0bff1158c3b753ca155f49ed9a2e730d90177c`) and stand-in CI receipt (`origin/probe/ci-proposal-triage-build-db0bff11` -> `PASS`):
- `python3 tools/plan/replan.py --self-test`: rc=0 (`0 failed`)
- `python3 tools/plan/group_costs.py --self-test`: rc=0 (`ok`)
- `python3 tests/ci_ratchet.py --self-test`: rc=0 (`90 checks, 0 failed`)
- `python3 tools/audit/seat/plan_page.py --self-test`: rc=0 (`174 checks, 0 failed`)
- `python3 tools/audit/seat/selftest_wiring.py --check`: rc=0 (`185/185 wired`)
- `python3 tools/audit/machinery_ratchet.py --check`: rc=0
- `node tools/policy/policy_lint.mjs`: rc=0 (`0 errors across 58 policy files`)
- `python3 tools/audit/seat/ref_privacy.py --check`, `tmp_paths.py --check`, `tests/structure.py`: all rc=0

## Null control

With zero new proposals or unchanged plan inputs, `replan.py --self-test`, `group_costs.py --self-test`, `ci_ratchet.py --self-test`, and `plan_page.py --self-test` preserve all existing invariants. Zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim files are modified.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
