Fix review: merge 202f187b323526914196ce4e3b62a8c036929e1b
pending-ci: gate

Round 3 delta review (`466c209d7bbad880f294b413228b90b6304adb7b..202f187b323526914196ce4e3b62a8c036929e1b`, 3 files, +48/-5). Merge base `959b258ff49d51b2a8e3d45f9c74910b8077b85f`; clean `git merge-tree --write-tree` against `refs/remotes/origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0` (tree `74bf9c0c0d3ba7ef25d74f265ba5a03b32fe3698`, exit 0); `dev/governance/roles/` unchanged since merge base. No file under `custom_components/` changes.

## Blocking

None.

## Prior round findings status

1. **Blocking 1 from `cfeb4254` (`--propose-cause --group` matched siblings by `resume.pr` instead of landing commit):** Resolved.
   - `main()` in `tools/audit/seat/loop_ledger.py:785-790` resolves `head` via `git rev-parse --verify <head>^{commit}`, builds `merges = {head: _pr_of(git_subject(a.repo)(head) or "")}` even when `_pr_of(...)` is `None`, and includes every group in `own[n]` matching `(head and landing(g, merges) == head) or (pr and (g.get("resume") or {}).get("pr") == pr)`.
   - `tools/audit/seat/instruments/loop_ledger.py.md:82` is updated to document matching by merge commit (or non-null `resume.pr`).
   - Verified live against round-12 roster `e75b5f13d8094d5d2b3a01c07bddf268d2e8efd4` and register `f35866216b9a8532dc3d6e95ff0f1c2031cbe96d`:
     - `451b4804ef` (`#4915`): `landed` holds all 7 siblings (`R12-SEAM-actuation-step`, `R12-EVAL-REGRET-INSTALLS`, `R12-SEAM-plan-breach-surface`, `R12-SEAM-climate-state`, `R12-SEAM-learners-admission-F`, `R12-SEAM-entry-config-F`, `R12-HARN-D15-REPLAY`). `--propose-cause 451b4804ef^1 451b4804ef --group R12-SEAM-plan-breach-surface` (`resume.pr` 4879) exits 0 with `cause: null`, `candidates: []`, `lines: 0`, `why: "another group of the same merge owns custom_components/heatpump_optimizer/coordinator.py, docs/configuration.md, tests/features.py; the lines cannot be told apart"` (466c209d read 361 lines).
     - `b3809bfe1a` (`#4845`): `landed` holds all 3 siblings (`R12-SEAM-inputs-freshness` `4855`, `R12-SEAM-learners-dhw` `4845`, `R12-SEAM-actuation-release` `4907`). `R12-SEAM-inputs-freshness` and `R12-SEAM-actuation-release` return `cause: null`, `lines: 0` (refused as multi-bug groups).
     - `0a77906484` (non-PR merge subject, `merges = {head: None}`): `landed` holds both siblings (`R12-SEAM-card-visual-F` `None`, `R12-OWNER-PROCESS-FLOW-CARD` `None`). Its only changed file is `tests/entities.py`, so `R12-OWNER-PROCESS-FLOW-CARD` returns `"the fix removes or replaces no line of its own files"` and `R12-SEAM-card-visual-F` refuses as multi-bug; the new `batch-c` self-test exercises non-PR batch merge shared-file refusal directly.
     - Solo group: `9b062fa4b4` (`#4867`, `R12-OWNER-PROCESS-FLOW-OVERHAUL`) resolves `landed=['R12-OWNER-PROCESS-FLOW-OVERHAUL']` and exits 0 with `{"cause": "#4821", "candidates": ["#4359", "#4799", "#4821", "#4828"], "lines": 321}`; the self-test confirms solo group proposes `#2`.
   - New `MUTANTS` entries (`main: shared landing` and `main: non-pr merge landing`) are both killed by `loop_ledger.py --self-test`.
2. **`cfeb4254` Note `regex-hardening` (`_CONFIRM` allowed `..` segments):** Resolved.
   - `tools/audit/seat/roster_lib.py:1119-1120` adds `(?!.*\.\.)` at the start of `_CONFIRM`.
   - Verified directly: rejects `reviewer:verdict/../handoff/x@abcdef1`, `reviewer:probe/a..b@abcdef1`, `rca:R10..bad`, and trailing newline; accepts `reviewer:probe/v1.0@abcdef1`, `reviewer:refs/heads/review/r1.2@abcdef1`, and `rca:R10-N-log-flood`.
   - Targeted mutant removing `(?!.*\.\.)` killed by `roster_lib.py --self-test` (`141 checks, 1 failed`, `FAIL bug: a verdict, probe or review ref confirms; a ref the fixer pushes, or no sha, does not`).
   - No unintended regression in `roster_lib.py` (+4/-3 lines: negative lookahead and two self-test assertions).

## Notes

- Note: short-sha-commit: Three merged round-12 roster groups (`R12-SEAM-store` `f9d635d981b8`, `R12-INSTR-CLASS-BARRIERS` `11aa1bc382`, `R12-INSTR-STALE-STEP-PRECISION` `6d0241c58f`) store abbreviated `resume.commit` values; all three are solo PR merges with matching non-null `resume.pr`, so `landing()` resolves them today, though a future non-PR batch merge with an abbreviated `resume.commit` would miss `r.get("commit") in merges`.
  Carry: R12-OWNER-BUG-CAUSE
- Note: repo-root: Carried from `cfeb4254`; `generated()` in `tools/audit/seat/loop_ledger.py` reads `GENERATED_PREFIX` from `roster_lib._ROOT / "tools/policy/policy_lint.mjs"` rather than `repo`.
  Carry: R12-OWNER-BUG-CAUSE
- Note: generated-scope: Carried from `cfeb4254`; `generated()` excludes `GENERATED_PREFIX` and `ledgermerge` attributes, not other generated artifacts such as `tests/closures.json`, `tools/ci/selftest_closures.json`, `translations/*.json`, or `docs/img/card/pages.json`.
  Carry: R12-OWNER-BUG-CAUSE
- Note: owner-duty: Carried from `cfeb4254`; no role contract yet assigns confirming the 319 unconfirmed rows or assigning the 51 ungrouped register ids to groups (tvofi approves role-contract changes).
  Carry: R12-OWNER-BUG-CAUSE
- Note: body-gate-sha: `BODY.md` (`8f65962e3a3d427d932592888792682310b9a7a4`) cites scoped gate runs at `5832275325a396893eee91da3d8f4b2f4f441f05` (not present in this clone); CI gate runs at head before merge.
  Carry: dismissed: gate runs at head before merge

## Verified

- `python3 -I tools/audit/seat/loop_ledger.py --self-test`: exit 0, `loop_ledger self-test: 0 failed`, 77 mutants killed (including `main: shared landing` and `main: non-pr merge landing`).
- `python3 -I tools/audit/seat/roster_lib.py --self-test`: exit 0, `roster_lib self-test: 141 checks, 0 failed`.
- `python3 -I tools/audit/seat/roster_edit.py --self-test`: exit 0, `roster_edit self-test: 336 checks, 0 failed`.
- `python3 tests/structure.py`: all 24 structural metrics `ok` against `tests/structure_budgets.json` (unchanged by this branch). The script exited 1 solely because this clone has a stale local branch `refs/heads/origin/main` at `80bd02f88e8a` shadowing `refs/remotes/origin/main` (`d8f38327b872`), so `recorded_at 638ef80fdb1f` failed the `origin/main` ancestry check; verified `638ef80fdb1f` IS an ancestor of `refs/remotes/origin/main` (`d8f38327b872`).
- `node tools/policy/policy_lint.mjs tools/audit/seat/instruments/loop_ledger.py.md`: exit 0, `TOTAL: 0 error(s) across 1 policy file(s)`.
- `BODY.md` (`refs/heads/handoff-body/r12-owner-bug-cause` `8f65962e3a3d427d932592888792682310b9a7a4`): `## Head` matches `202f187b323526914196ce4e3b62a8c036929e1b`.
- Guardrails: full branch diff (`959b258ff49d51b2a8e3d45f9c74910b8077b85f...202f187b323526914196ce4e3b62a8c036929e1b`) touches only `dev/audit/rounds/round12/bug-causes.json`, `tools/audit/seat/instruments/loop_ledger.py.md`, `tools/audit/seat/loop_ledger.py`, `tools/audit/seat/roster_edit.py`, and `tools/audit/seat/roster_lib.py`. `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `custom_components/`, claim files, and `*_budgets.json` are untouched.
- Privacy: `tools/audit/seat/ref_privacy.py body-lines` exited 0 on the full branch diff, the `466c209d..202f187b` delta diff, and `BODY.md`; `ref_privacy.py guard --strict` exited 0 on `202f187b323526914196ce4e3b62a8c036929e1b` over `959b258ff49d51b2a8e3d45f9c74910b8077b85f`.
- `roster_lib._git` returns `CompletedProcess` without raising, so an unresolvable `head` yields `""` safely.

## Not checked

- `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/plan_view.py`, `tests/card.mjs` (deferred to CI gate).
- Live CI check-runs and red history.
- `ref_privacy.py --check` was killed (exit 137) before finishing a full-repo scan; diff, delta, body, and strict guard checks passed.
- `seat_comms.sh` was absent in this environment and the return-ref-only rule barred pushing a separate comms ref.

RESULT batch-merge-shared-refusal=verified (451b4804ef 7/7, b3809bfe1a 3/3, 0a77906484 2/2, solo 9b062fa4b4 #4821/321)
RESULT loop-ledger-mutants-killed=77/77 (including main: shared landing, main: non-pr merge landing)
RESULT confirm-dotdot-mutant-killed=true (141 checks, 1 failed)
RESULT structure-metrics-ok=24/24 (recorded_at 638ef80fdb1f ancestor of refs/remotes/origin/main)
