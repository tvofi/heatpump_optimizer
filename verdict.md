Fix review: merge ae1be9a1a5625b8e26bf8c814eec446c51745d99
pending-ci: gate

Delta review of `refs/heads/fix/r12-batch-tools-1` (`ae1be9a1a5625b8e26bf8c814eec446c51745d99`) against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, v11.3.1), covering only the commits after the previously merged join `caae0c237afcb494f33e333465153ef1a6e18062` (`probe/pre-batch-tools2-caae0c23-local` at `7571c1f8752c27b871a964afa642a3df70d45f09`). Round 1 of this delta. `dev/governance/roles/` has zero diff between the merge base and `origin/main`.

## Delta checked

1. `805bd3c81fae4512317fb35d95309e49c96e55bc` (merge of batch F `334371f242bacb34b392b24641f104f509d213ad` into `caae0c237afcb494f33e333465153ef1a6e18062`):
   - `git merge-tree --write-tree` reports a single conflict in `tools/ci/selftest_closures.json`; every other path matches the automatic merge byte-for-byte.
   - All seven conflict hunks (`beat-job-rows`, `hooks-setup`, `open-pr`, `outside-contract`, `owner-only-channel`, `pr-args`, `update-pr`) cleanly dropped deleted `tools/audit/seat/codeql-triage-poll.sh` and retained `tools/audit/seat/content_guard.py`.
   - `ci-predictor.files` kept batch F's removal of `tools/audit/classes/*.py` and dropped deleted `.claude/workflows/web-decomp-stage.js` and `tools/audit/seat/codeql-triage-poll.sh`.
   - All 144 step keys are preserved with valid JSON and pass `selftest_scope.py static` (`144 gated step(s), 0 problem(s)`).

2. `33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916`:
   - Adds tracked file `tools/policy/platform_antigravity.md` (introduced in `8d8c15c19f45e12b1ed79b27c66f688f36b7712f`) to the exact three rows of `tools/ci/selftest_closures.json` that read it (`agy-local-ports`, `policy-lint-mutants`, `self-tests-outside-seat`). Both generators (`tools/policy/rules_sync.mjs:58` and `tools/audit/seat/agy_sync_from_claude.py:28`) reference `PLATFORM_REL = tools/policy/platform_antigravity.md`.

3. `ae1be9a1a5625b8e26bf8c814eec446c51745d99` (merge of `d8f38327b87267b91f14ac81d5583ce166e986e0` into `33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916`):
   - Re-running `git merge-tree --write-tree 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 d8f38327b87267b91f14ac81d5583ce166e986e0` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`, `inert_reads.tests/class_ratchet.py: merged as a set (1997 entries)`, dropping deleted `tools/audit/seat/codeql-triage-poll.sh` and keeping `dev/audit/harnesses/r12_outside_why_now.py`) and produces tree `29670d570ce59bfd0b180698725e05ce73657d8d`, byte-identical to `ae1be9a1a5625b8e26bf8c814eec446c51745d99^{tree}`.
   - `dev/archive/README.md` retains both this branch's updated `dev/programme/register/audit-2026-09.md` link and main's `rulings-spent-2026-12.md` entry.
   - `tests/closures.json` `closures` keys preserve every side's update (`arch_score.py`, `class_ratchet.py`, `entities.py` from the branch; `backtest.py`, `edge.py`, `optimality.py`, `stress.py`, `validate.py` from main).
   - Zero diff between `origin/main` and `ae1be9a1a5625b8e26bf8c814eec446c51745d99` on `custom_components/` (including `manifest.json`, version `11.3.1`), `VERSION` (`11.3.1`), `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `*_budgets.json`. Zero diff between `33a9a0e73d92` and `ae1be9a1a562` on `tools/`.
   - `git merge-tree --write-tree origin/main HEAD` exits 0 (no conflicts).

## Evidence verified

- `origin/ciproxy/batch-tools-33a9a0e7` (`629f9573cd24964a514939b7494edced5107cef6`, `logs/000.log`-`006.log`): `fold_ledger check rc=0` (`0 violation(s)`), `policy_restore rc=0`, 4/5 `wave-script` sub-steps `rc=0` (`agreement` 0 divergent / 0 unregistered, 253/253 probes held, bug-class register 0 violations), and 1 expected `rc=1` driving deleted `.claude/workflows/web-decomp-stage.js` against the base's restored driver (`0bba75592750`).
- `origin/ciproxy/batch-tools-33a9a0e7-cont` (`a6508395eb915aa6a3e66c8f6fc894b5e56b14f1`): summary `RESULT.md` reports `structure`, `check_scopes`, `arch_score`, `prepr_self_test`, `class_ratchet`, `typing_ruler`, `comment_ratchet` all `rc=0` on `33a9a0e73d92`.
- `origin/ciproxy/batch-tools-predict-null-33a9a0e7` (`3c003d5ea6ea5ae2d2196a2c31ea9e2995606763`): full stdout confirms `python3 tools/pr/ci_predict.py --self-test` exited 0 (`0 failed`) on `33a9a0e73d92`.
- Independent checks run at `ae1be9a1a5625b8e26bf8c814eec446c51745d99` (`ev/check-scopes.txt`, `ev/checks.txt`): `check_scopes.py --repo . --ref HEAD` (`rc=0`, `tracked=23744 in_universe=2175 excluded=21569 unclassified=0`, 0 uncited harnesses), `rules_sync.mjs --check` (`rc=0`), `fold_ledger.py check` (`rc=0`, `0 violation(s)`), `selftest_scope.py static` (`rc=0`, `144 gated step(s), 0 problem(s)`).

## Findings

None.

Note: stale-probe: `tools/ci/selftest_closures.json` keeps deleted `tools/audit/seat/codeql-triage-poll.sh` in `beatd.probes` (retained from `334371f242ba` during `805bd3c81fae`, although `caae0c237afc` had dropped it); `selftest_scope.py static` exits 0 and `beatd.probes` already holds other absent paths (e.g. `tools/audit/seat/r10_disinfection_setpoint_mutants.py`), so drop on the next re-record.
Note: evidence-gap: `ciproxy/batch-tools-33a9a0e7-cont` (`a6508395`) commits a summary `RESULT.md` without raw step logs, and all three `ciproxy` branches ran on `33a9a0e73d92` (prior to the mechanical merge of `d8f38327b872`, which leaves `tools/` and `custom_components/` unchanged).
Note: unrun-local: `tests/structure.py` timed out at 60 s (`rc=124`) and `selftest_scope.py precheck --base origin/main` timed out while tracing `self-tests-outside-seat` under `strace` (both `launch` checks passed OK); neither failed.

## Still owed before the merge

- The `wave-script` step stays red until the merge because the base driver still loads deleted `.claude/workflows/web-decomp-stage.js` (same expected red carried from `caae0c237afc`).
- CI gate / closures check at `ae1be9a1a5625b8e26bf8c814eec446c51745d99` and the owner's approving review for code-owned paths.
