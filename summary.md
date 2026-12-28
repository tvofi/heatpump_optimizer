# R12-TEXT-verify-dev summary

nonce: `354713b69ce57f8ae6fa10657f74bb3b`
job: `r12-post1500-w2-text-verify-dev`
kind: `fixer`
group: `R12-TEXT-verify-dev`
pr_target: `batch-v-dev`

## Refs

- Base `origin/main` merged at start: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`
- Starting handoff ref `refs/heads/handoff/r12-batch-u-r3`: `2abde70f2c5017ade494749929a86b136db18d6d`
- Merge commit: `6d049f9c86` (`Merge remote-tracking branch 'origin/main' into HEAD`, clean)
- Later `origin/main` observed at push time: `0e416f880c488d0d67600b2907b38a4f490a7830` (PR #4982 `fix/r12-batch-u-r3`; `git merge-tree --write-tree origin/main HEAD` exit 0, `MERGE_TREE_CLEAN`)
- Code branch pushed: `refs/heads/handoff/r12-batch-v-dev` at `d6ea9fadadcdf37b094ebe553cf8f590c3857d58`
- Summary orphan branch: `refs/heads/probe/text-verify-dev-354713b6`

## Scope and changes

Commit `d6ea9fadadcdf37b094ebe553cf8f590c3857d58` (`8 files changed, 27 insertions(+), 28 deletions(-)`):

1. `tests/README.md` (gate lock section): named both machine-measuring scripts (`tests/stress.py` and `tests/harness_headers.py`) per `tests/gate_lock.py` `MACHINE_MEASURING` and `dev/governance/rules/gate-scoping.md`.
2. `tests/README.md` (`closures` section): added `MACHINERY_IDLE` stand-down on product-only PRs and light pushes alongside `DOCS_ONLY_FAST` (`Fast arm`), matching `.github/workflows/tests.yml`.
3. `tests/README.md` (`ci-autofix` citation): replaced `.cursor/rules/ci-autofix.mdc` as canonical policy with `dev/governance/rules/ci-autofix.md` (noting `.cursor/rules/ci-autofix.mdc` is generated).
4. `tests/README.md` (`UNWIRED TEST` paragraph): updated `replay.py` to describe both `.github/workflows/nightly.yml`'s `slow` job and `.github/workflows/tests.yml`'s unrequired, scoped `replay` job (gated by `tests/closure.py` `replay_reach`), including `tools/replay/install_replay.py --self-test`.
5. `.claude/workflows/web-fragments.md` (lines 30 and 47) and synced copies `.claude/workflows/web-fix-wave.js`, `.claude/workflows/web-stamp.js`, `.claude/workflows/web-triage.js`: aligned `GATE` fragment with `tests/gate_lock.py` `MACHINE_MEASURING` (adding `tests/harness_headers.py` alongside `tests/stress.py`, addressing `R12-TEXT-dev-docs` carry `D6-s5-82`).
6. `tests/entities.py`: updated `R12-OWNER-INSTALL-REPLAY` comment to state the two-tree replay is run by hand while `--self-test` runs in `.github/workflows/tests.yml`'s scoped `replay` job (matching `2abde70f2c` and `tests/closure.py` `replay_reach`).
7. `tests/run.sh`: updated `replay.py` `UNWIRED TEST` exclusion comment to note both nightly `slow` and the scoped unrequired PR `replay` job.
8. `.github/workflows/tests.yml`: replaced stale literal `all 53 scenarios` comment in `fast` with `every scenario` (`tests/golden.py` currently has 50 `SCENARIOS` + 6 `coordinator_scenarios()` = 56; 57 JSON files in `tests/golden/`).

Untouched forbidden paths (`git diff --name-only origin/main...HEAD -- custom_components/ VERSION RELEASE_NOTES.md "*_budgets.json"`): empty.

## Roster and parent-group checks

- `dev/programme/rosters/wave-r12-groups.json` `R12-TEXT-verify-dev`: primary files `tests/README.md`, `docs/CONTRIBUTING.md`; parent groups `R12-TEXT-comments-tests`, `R12-TEXT-comments-tooling`, `R12-TEXT-dev-docs`, `R12-TEXT-tests-readme`, `R12-TEXT-tools-stable` (95 unique files across the five groups; 134 lines extracted from `7f2d990df5:dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md`).
- `docs/CONTRIBUTING.md`: verified against `tools/pr/outside.py` (`Rules.refused`, `Rules.free`, `Rules.classify`, `HEAD_REF`), `tools/audit/seat/bus.sh` (`VERDICT.md`, `ev/`, `review-commit`), `tools/policy/budget_raise_gate.py` (`AGENT_DECLARED`), `tools/pr/codeql_scope.py` (`ANALYZED_PREFIXES`), and `tools/ci/prelude.py` (`PRODUCTION_PREFIXES`, `PRODUCTION_FILES`, `LIGHT_SKIP_LEGS`). No edits required.
- `R12-TEXT-dev-docs` carries checked:
  - `HANDOVER.md` `--orch-root`: present in `dev/programme/HANDOVER.md`.
  - Decision `0018` instance-date row: updated in `dev/governance/decisions/0018-objective-function.md` (`fold_ledger.py yield` dates instances from git history plus `_round_baselines`).
  - Decisions `0005` and `0006`: both carry `status: superseded`.
  - Seven dead `CODEOWNERS` patterns: none remain in `.github/CODEOWNERS`.
  - `D6-s5-82` (`web-fragments.md` gate lease): lines 51-52 already named `harness_headers.py`; lines 30 and 47 missed it and are corrected here (with `web-fix-wave.js`, `web-stamp.js`, `web-triage.js` synced).
- `tests/README.md` live checks: `tests/ha_contract.py` `DIVERGENT` count = 7 (already command-derived); `tests/golden.py` = 50 `SCENARIOS`, 6 `coordinator_scenarios()`, 57 JSON files (already command-derived); `tests/stress.py` `sweep_combinations()` = 54, `edges` = 17; `tests/validate.py` `run()` = 22; `tests/validate.py`, `tests/edge.py`, `tests/plan_view.py` module docstrings all empty; `tests/golden.py` defaults to `drift` / `env_drift.py --all`; `tests/card.mjs` checks `card_claimed_drift.txt` `claims-for:`; `tests/setup_qa_render.mjs` writes `../setup-qa/` and fails on empty SVG.

## Text ledger counts

- `python3 tools/audit/text_ledger.py --self-test`: `text_ledger self-test: 30 checks, 0 failed`
- `python3 tools/audit/text_ledger.py units --dim D6 tests/README.md docs/CONTRIBUTING.md`: 198 units (`tests/README.md`: 147, `docs/CONTRIBUTING.md`: 51)
- `python3 tools/audit/text_ledger.py units --dim D5 tests/entities.py tests/run.sh`: 2275 units (`tests/entities.py`: 2175, `tests/run.sh`: 100)

## Verification results

- `node tools/policy/brief_lint.mjs`: exit 0 (`BRIEF_LINT_RC=0`)
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`, `POLICY_LINT_RC=0`)
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`BUDGETS_OK`); `tests/README.md` 438/800 lines, 6636/6686 tokens; `.claude/workflows/web-fragments.md` 151/168 lines, 2387/2427 tokens; corpus ~71427 tokens (cap 71488 +band 500 = 71988)
- `node tools/policy/fragments_sync.mjs`: `FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 3 script(s)`
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py`: exit 0 (`RESULT base=0a62438dcd9d files=262 long_units_base=1909 long_units_head=1908`, `comment_ratchet: OK`)
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`)
- `bash -n tests/run.sh`: exit 0 (`RUN_SH_SYNTAX_OK`)
- `tests/entities.py` README regex checks (direct): `stress OK: True True`, `validate OK: True`, `golden OK: True`
- `PYTHONPATH=tests/hastub python3 -u tests/doc_claims.py` (with five BLAS thread vars pinned to `1`): 483 `ok`, 0 `FAIL` lines printed through `check_one_home()` (including `check_comment_length`, `check_mechanism_defaults`, `CONTRIBUTING.md` orphan-link null control) and `docs/setup.md` `si_block_drift` null controls; timed out at the 600s command limit inside `check_supported_installs()`'s 22-install solver loop (7/22 installs completed) under concurrent CPU contention on the host. Non-solve assertions of `check_supported_installs()` run separately: `si_unnamed_gates: []`, `si_unreferenced: []`. Full CI gate `doc_claims.py` remains to confirm end-to-end completion.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-batch-v-dev --commits HEAD --over origin/main --strict`: exit 0 (`REF_PRIVACY_OK`)
