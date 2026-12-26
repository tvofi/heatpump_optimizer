Fix review: merge 76bdc70197dc919e1489dde94bd73622c3a6bcfd
pending-ci: gate

Round: 1 (pre-PR handoff review of `refs/heads/handoff/r12-gov-selftest-refusals` at `76bdc70197dc919e1489dde94bd73622c3a6bcfd`; body `4094d640e3587052c1942366f9aea7e85b13b95f:BODY.md`).
Merge-base vs `refs/remotes/origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`): `0bba75592750000e6ef6c349aba9be5db8cb853a`. Diff: 16 files, +684/-31. Role-contract diff since merge-base: empty.

## Checks run

- `python3 -I tools/audit/seat/selftest_mutants.py`: `SUMMARY: 35/35 killed; survivors/err=[]`. Every mutant's `rc` and `fails` matches `BODY.md` verbatim (including `plan_audit_instrument_mismatch` `rc=1 fails=0`).
- `python3 -I tools/audit/seat/selftest_mutants.py --null`: 11/11 unmutated target self-tests `rc=0 fails=0`.
- `python3 -I tools/audit/seat/selftest_mutants.py --self-test`: `103 checks, 0 failed`.
- `python3 -I tools/audit/seat/scorecard.py --self-test`: `scorecard self-test: ok (with mutants)` (including `C window` and `C window lower`).
- `python3 -I tools/audit/seat/r10_deeplink_mutants.py --self-test`: `626 checks, 0 failed`. AST audit of all 67 `X*` plants confirms every paired plant matches `X_CLOSES_PAT` and every non-paired plant matches `^X\d+_` (0 unmatched); `X_CLOSES_RED` holds only `X31LT1_aliases_are_what_close_LT1`, matching its existing comment at line 642.
- Live `r10_deeplink_mutants.py` `RD8_insert_adjacent_html_built_href_driven_residual`: `rc=1 fails=2` (`every place that builds markup is listed`: `unlisted attachAdvisorInbox`), `bad=[]`.
- `python3 tools/ci/selftest_scope.py static`: `144 gated step(s), 0 problem(s)`. `tests/closures.json` adds `tools/audit/seat/selftest_mutants.py` under `inert_reads` of `tests/class_ratchet.py` and `tests/entities.py`; `tools/ci/selftest_closures.json` updates `mutant-driver-anchors` `run_sha` and `files`.
- `git merge-tree --write-tree d8f38327b87267b91f14ac81d5583ce166e986e0 76bdc70197dc919e1489dde94bd73622c3a6bcfd`: exit 0, `LEDGER-MERGE: resolved tests/closures.json`, tree `14ec79f8c316af5220811848b4d8892354089ac8`.
- `python3 tests/structure.py`: all 25 metrics pass (`<=` budgets). See note below on local ambiguous `origin/main`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`.
- `python3 -I dev/audit/harnesses/mutant_guard.py --check`: `529 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`.
- `python3 -I tools/audit/seat/ref_privacy.py`: `body-lines` on branch diff and `BODY.md` both exit 0; `guard --strict` on commit `76bdc70197dc919e1489dde94bd73622c3a6bcfd` exits 0.
- Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`): untouched. No `custom_components/` edits.

## Findings (notes, non-blocking)

Note: harness-crash-as-kill: `plan_audit_instrument_mismatch` in `tools/audit/seat/selftest_mutants.py` exits `rc=1` with `fails=0` because the minimal fixtures `{"instrument": "aaaa1111aaaa"}` / `{"instrument": "bbbb2222bbbb"}` in `tools/audit/seat/plan_audit.py` crash with `KeyError` on missing `"structure"` in `compare_snapshots` when the guard is neutered, rather than emitting a `FAIL` line; `BODY.md` reports `fails=1, 1, 0`, and unmutated it returns `1` with `HOLDOUT FAIL instrument:`.
Carry: none (optional hygiene: use full minimal snapshot dicts in `plan_audit.py` `self_test` so the mutant yields an assertion `FAIL`).

Note: partial-coverage-4623: `tools/audit/seat/agy_compact_done.sh` adds the three arms named in #4623's Suggested fix (missing `corpus.txt`, missing `hooks` dir, dead standing daemon), while relay log age, `HPO_SKIP_SYNC_CHECK`, and `HPO_SKIP_OVERLAYS_CHECK` remain unexercised in `run_self_test`.
Carry: none (optional follow-up if coverage of relay log, sync, and overlays refusals is wanted).

Note: stale-comment: `tests/card.mjs:14897` still reads `(RD8, green)` even though #4935's `every place that builds markup is listed` check now catches `RD8` in `attachAdvisorInbox` (confirmed live: `rc=1 fails=2`).
Carry: none (comment hygiene in `tests/card.mjs:14897`).

Note: live-x-subset: `r10_deeplink_mutants.py --self-test` (`626 checks, 0 failed`) and static AST classification of all 67 `X*` plants passed, and `RD8` was confirmed red live (~500s per `node tests/card.mjs` run under VM load 5.45); the paired `X*` plants were not all run live in this review (`BODY.md` claims `--self-test` only).
Carry: none (run paired `X*` plants in CI or on an unloaded host if full live confirmation is wanted).

Note: local-ref-ambiguity: `tests/structure.py` printed `FAIL recorded_at 381da76e7e8f is not an ancestor of origin/main` solely because this environment had a stale local `refs/heads/origin/main` (`80bd02f88e8a`) alongside `refs/remotes/origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`); `git merge-base --is-ancestor 381da76e7e8f d8f38327b87267b91f14ac81d5583ce166e986e0` exits 0, and all 25 structure metrics passed.
Carry: none (review environment artifact).

Note: scorecard-selftest-scope: `tools/ci/selftest_closures.json` adds `tools/audit/seat/scorecard.py` under `mutant-driver-anchors` without `tools/audit/seat/scorecard_selftest.py`, matching what `governance.yml` executes (`selftest_mutants.py --self-test` only checks `scorecard.py` anchors and does not invoke `scorecard_selftest.py`).
Carry: none (informational).

## Verdict

RESULT verdict=merge head=76bdc70197dc919e1489dde94bd73622c3a6bcfd mutants=35/35 null=11/11 selftest=103/103 r10_selftest=626/626 rd8=red scope=0 policy_lint=0 merge_tree=0
