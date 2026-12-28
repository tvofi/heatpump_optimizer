Fix review: merge 6293452d1292fda4ba23104ebfb90ffd8db8d3e7
bus-nonce: cd40b4b4a5cf2bae185d874a8c1270b7

Review of `db0bff1158c3b753ca155f49ed9a2e730d90177c` (`refs/heads/handoff/r12-owner-proposal-triage-and-build`) against `origin/main` (`020edc4029ae8bb5fd55466a0f91c0f597c7ab07`).

## Scope checked
- `dev/programme/triage/r12-roundend.md`: addendum `P870`-`P882` (149 lines added).
- `tools/plan/replan.py`, `tools/plan/group_costs.py`: `P870` build.
- `tests/ci_ratchet.py`: `P871` build.
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md`: untouched.

## P882 check vs `dev/governance/roles/proposal-triage.md`
- `P882` (`P-R12-refs-differ-only-in-case`) is ruled `DEFER` with active workaround (`--ref-format=reftable`) and `tools/pr/app_push.sh` at L5=4 (no patch allowed).
- Under `proposal-triage.md`, `DEFER` properly names what would change it ("re-evaluate during post-round `origin` ref cleanup or if a reftable checkout hits a case-collision failure"), and defers no R12 obligation to R13.
- At R12 closeout, `closeout.py` + `prune_refs.py` deletes non-kept refs, covering existing non-kept case-colliding ref pairs.

## Verification summary
- `replan.py --self-test`: rc=0 (0 failed)
- `group_costs.py --self-test`: rc=0
- `ci_ratchet.py --self-test`: rc=0 (90 checks, 0 failed)
- `plan_page.py --self-test`: rc=0 (174 checks, 0 failed)
- `selftest_wiring.py --check`: rc=0 (185/185 wired, 0 unwired, 0 index gaps)
- `machinery_ratchet.py --check`: rc=0 (nonproduction_merges 392 <= 454+5, churn 5166 <= 34898+3636)
- `policy_lint.mjs`: rc=0 (0 errors across 58 policy files)
- `ref_privacy.py --check`: rc=0 (0 refused)
- `tmp_paths.py --check`: rc=0 (0 refused, 0 stale allow entries)
- `tests/structure.py`: rc=0 (STRUCTURE RATCHET PASSED)
- `git merge-tree --write-tree origin/main HEAD`: rc=0 (`578ee128b56672c0240c7087217b4a534377b4f8`)
- `brief_lint.mjs`: rc=124 (timeout at 120s after `CARRY ok` / `CONTROL ok`; also exceeded 10m background limit on first attempt).

Note: `node tools/policy/brief_lint.mjs` timed out (`rc=124`) after passing `CARRY ok` and `CONTROL ok`; `db0bff1158c3b753ca155f49ed9a2e730d90177c` modifies no brief files. Carry: dismissed: R12-OWNER-PROPOSAL-BUILD landed in this PR
