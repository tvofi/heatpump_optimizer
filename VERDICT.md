Fix review: merge ee39d7f11248f3e1b0c1b6fe4ef76c850702c91d

PR: #4946 (`handoff/selftest-absorb`, `ci: absorb main's measured self-test reads`)
Base (`origin/main`): `60032bc8ebd4111caea1bf870c59f3c9be7a737d`
Head: `ee39d7f11248f3e1b0c1b6fe4ef76c850702c91d`

## Diff

- `git diff $(git merge-base origin/main HEAD)...HEAD` touches `tools/ci/selftest_closures.json` only (`+1` line).
- Adds `"dev/audit/harnesses/r12_outside_why_now.py"` to `steps["ci-predictor"]["files"]` (2337 entries).
- No changes to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, claim files, or budget files.
- `git merge-tree --write-tree origin/main HEAD` exits 0 (`18f8d9736b2e0975975f75c7cbcc05cd9e7d2c21`).

## Verification

- `python3 -m json.tool tools/ci/selftest_closures.json >/dev/null`: exit 0; matches `selftest_scope.py` `indent=1` formatting; `steps["ci-predictor"]["files"]` is sorted and unique.
- `python3 -I tools/ci/selftest_scope.py static`: `selftest_scope static: 144 gated step(s), 0 problem(s)`.
- `python3 -I tools/ci/selftest_scope.py grows`: `0 read(s) of the old table the new one drops`.
- `dev/audit/harnesses/r12_outside_why_now.py` exists on `origin/main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`).
- Owning step `ci-predictor` runs `tools/pr/ci_predict.py --self-test`, whose `class_ratchet_self_test` executes `tools/audit/classes/n_finally_return.py` (`gate_self_test: true`, `reads: ["any_py", "any_js"]`).
- `strace -f -e trace=openat` on `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_finally_return.py` confirms `openat(AT_FDCWD, "dev/audit/harnesses/r12_outside_why_now.py", O_RDONLY|O_CLOEXEC) = 3`; `n_finally_return.py` exits 0 (`RESULT seams_baseline=0 seams`, `2501 files`).
- `tools/audit/seat/selftest_absorb.py --self-test`: `117 checks, 0 failed`.
- `tools/audit/seat/ref_privacy.py --check --ref HEAD`: `0 refused`.
- Note: full `python3 -I tools/pr/ci_predict.py --self-test` timed out at the 600 s command limit; the owning `n_finally_return.py` enumerator and `ci_predict.class_ratchet_select` ran cleanly.

Verdict: merge
