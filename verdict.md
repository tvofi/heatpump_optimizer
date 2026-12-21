Fix review: merge dd71e4f8f8eba18753474269814b07e097e9d040

bus-nonce: 121fca2144f14f2ee194b8b828c9f439

## Round and Scope

Round 2 delta review of #4784 at `dd71e4f8f8eba18753474269814b07e097e9d040`, after the Round 1 merge verdict on `e8f6db470ff34b8ac58833668230878272b0ac0b` (`refs/heads/probe/rev-4784-7ae6b722`, commit `91116c20bf70ff24f697151b262c2b67f0bac8cf`).

- Base reviewed against: `origin/main` `7cb371d3e16b1708619134def3f7dd8a3f43db62` (already includes #4333 and #4359).
- Live `refs/heads/main` moved during this run to `3cffcd6fe660f9a292776903811f17895b4abdef` (PR #4791, `nightly-ha` floor debug button settle, touching `tests/entities.py`, `tests/nightly_ha.py`, `tools/audit/seat/nightly_ha_local.sh`, `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/nightly_ha_local.sh.md`, and `dev/programme/delivery/4791.md`). `git merge-tree --write-tree 3cffcd6fe660f9a292776903811f17895b4abdef dd71e4f8f8eba18753474269814b07e097e9d040` exits `0` (`83090e3d474e2bc702939f5d44360de943745789`, `ev/merge-tree-live-main.txt`).
- Live `refs/pull/4784/head` re-read at return: unchanged at `dd71e4f8f8eba18753474269814b07e097e9d040` (`ev/HEAD.txt`).
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty (`ev/roles-diff.txt`, 0 lines).

## Delta and Three-Dot Diff

- First-parent commits `e8f6db470ff34b8ac58833668230878272b0ac0b..dd71e4f8f8eba18753474269814b07e097e9d040` (`ev/delta-log.txt`):
  1. `9cae25bd1af92f33b3e926f48cbf9e042c52b89c` (`ci: pin killed mutants`): adds 35 `tests/mutation_ledger/killed_by/` files (210 insertions).
  2. `dd71e4f8f8eba18753474269814b07e097e9d040`: merges `f69aeb170b674199549a0a15ae644079ecbb083f` (which merges `origin/main` `7cb371d3e16b1708619134def3f7dd8a3f43db62` into `9cae25bd1af92f33b3e926f48cbf9e042c52b89c`). `git diff f69aeb170b674199549a0a15ae644079ecbb083f dd71e4f8f8eba18753474269814b07e097e9d040` is empty (`ev/invariant-counts.txt`).
- Three-dot diff `origin/main...dd71e4f8f8eba18753474269814b07e097e9d040` (identical to two-dot diff against `7cb371d3e16b1708619134def3f7dd8a3f43db62` because `origin/main` is an ancestor of `dd71e4f8`): **15 files changed, 77 insertions(+), 34 deletions(-)** (`ev/three-dot-stat.txt`, `ev/three-dot.diff`):
  - `custom_components/heatpump_optimizer/services.py` (`+1/-1`, line 1666 string literal inside `handle_suggest_settings` removing `, or leave it empty to go back.`)
  - `custom_components/heatpump_optimizer/strings.json` and 6 translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) (`+1/-1` each, `exceptions.assistant_bad_format.message` only; `config.error.assistant_bad_format` keeps the clause; `options.error.assistant_bad_format` never had it)
  - `dev/programme/delivery/4784.md` (`+1`)
  - `docs/configuration.md` (`+3/-4`), `docs/dashboard-card.md` (`+10/-7`), `docs/how-it-works.md` (`+3/-3`)
  - `tests/assistant.py` (`+18`), `tests/closures.json` (`+5`, adds `da`/`de`/`fi`/`nb`/`sv` translation files to `tests/assistant.py`'s closure), `tests/config_flow_steps.py` (`+29/-12`, imports `room_source`, renames `DHW_FORM_ANSWERS` to `DHW_SCREEN_ANSWERS` at all 11 sites, adds first-pick and active-slot kind-change checks)
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: 0 diff lines.
- `tests/golden_claims.json` and `tests/card_drift_claims.json`: 0 diff lines vs `origin/main`.
- No budget raises (`tests/structure_budgets.json`: 0 diff lines vs `origin/main`).
- `git diff --check 7cb371d3e16b1708619134def3f7dd8a3f43db62 dd71e4f8f8eba18753474269814b07e097e9d040`: clean (no conflict markers or whitespace errors).

## Conflict-Resolution Verification (`9cae25bd1a` x `7cb371d3e16b`)

`git merge-tree --write-tree 9cae25bd1af92f33b3e926f48cbf9e042c52b89c 7cb371d3e16b1708619134def3f7dd8a3f43db62` (`ev/merge-conflict-check.txt`) flagged the following paths; every resolution in `dd71e4f8f8eba18753474269814b07e097e9d040` is clean:

- `tests/structure_budgets.json`: `LEDGER-MERGE` resolved cleanly in merge-tree, and `dd71e4f8` matches `origin/main` `7cb371d3e16b` byte-for-byte (`class_excess_loc: 16437`, `module_excess_loc: 21584`, `recorded_at: 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34`), preserving `origin/main`'s 3-line reduction relative to `9cae25bd1a` (`16440` / `21587`).
- `tests/mutation_ledger/killed_by/flow_lift.py/*` (3 add/add conflicts) and all 35 files added in `9cae25bd1a`: 32 of 35 files are identical across `9cae25bd1a`, `7cb371d3e16b`, and `dd71e4f8`; the 3 add/add conflicts (`ChargeOffset.as_dict.RETURN_DEL.924ece17.json`, `CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json`, `coupling_sample.GUARD_OFF.3b4d6a66.json`) match `origin/main` `7cb371d3e16b` identically (updated `failed=2` counts on the first two; `tests/features_model.py` instead of `tests/structure.py` on `coupling_sample.GUARD_OFF.3b4d6a66`). Total diff of `tests/mutation_ledger/` vs `7cb371d3e16b`: 0 lines.
- `tests/config_flow_steps.py`: `origin/main` renamed `DHW_ANSWERS` to `DHW_FORM_ANSWERS`; #4784 renamed it to `DHW_SCREEN_ANSWERS`. Resolution keeps `DHW_SCREEN_ANSWERS` at all 11 sites, zero `DHW_FORM_ANSWERS` leftovers, zero `DHW_ANSWERS` collisions in `tests/` (only the mutation-ledger `old` quote for `process_plant.py`), preserves the `room_source` import alongside `setup_slots` and `topology`, and keeps both new assertions in `options_room_source_steps` with zero dropped checks.
- `tests/closures.json`: `LEDGER-MERGE` refused automatic merge because both sides edited it differently; resolution keeps `origin/main`'s full `closures` and `inert_reads` intact and adds only the 5 non-English translation files (`da`, `de`, `fi`, `nb`, `sv`) to `closures["tests/assistant.py"]`. No entry from `9cae25bd1a` lost relative to `origin/main`.
- `custom_components/heatpump_optimizer/services.py`: auto-merged cleanly; diff vs `origin/main` is only the single line-1666 error message edit.
- `dev/audit/rounds/round4/D6/claims.{md,json}`: resolved cleanly to match `origin/main` (0 diff lines).

## Docs-vs-Code and Mutation-Proof Carryover

- `git diff 9cae25bd1a dd71e4f8` on all #4784-owned files (`services.py`, `strings.json`, `translations/`, `dev/programme/delivery/4784.md`, `docs/`, `tests/assistant.py`, `tests/config_flow_steps.py`) is 0 lines, and `git diff e8f6db47 dd71e4f8` on `services.py`, `strings.json`, `translations/`, `tests/assistant.py`, `tests/config_flow_steps.py`, and `docs/` is 0 lines.
- `_room_source_preset_fill` (`config_flow.py:535-548`) is unchanged between `e8f6db47` and `dd71e4f8` and still uses `if was_active or key not in cleaned:`.
- Spot-checked directly at `dd71e4f8`: `valve_store.coupling_flux_kw` (`valve_store.py:58-77`) bounds against `charging_outlet_c(buf_c, offset_k, ceiling_c) - wood_c` and `WOOD_TANK_MAX_TEMP`; `heatpump-optimizer-card.js` `processHeaderSvg` (line 18487) draws one dashed `<rect>`; `processViewHtml` (lines 18752-18753) appends `process.typical` when coupling template or any part is `typical`; `processStored` (lines 18719-18740) returns `null` without return sensor or a store with volume; `processTilesHtml` (line 18702) omits COP without electrical power or when `qLabel === "assumed"`; `plumbingHtml` (line 19230) returns `""` unless `isAdmin` and `topo.plant`, called only in the process branch (line 21351).
- Round 1 mutation proofs M1-M4 on `e8f6db47` carry cleanly because none of the mutated production lines or killing tests moved between `e8f6db47` and `dd71e4f8`.

## Independent Verification Results (detached worktree at `dd71e4f8f8eba18753474269814b07e097e9d040`)

- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: `ALL 174 assistant checks PASSED` (`rc=0`, `ev/assistant.log`)
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1041 checks PASSED` (`rc=0`, `ev/config_flow_steps.log`)
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED` (`rc=0`, `ev/doc_claims.log`)
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`rc=0`, `ev/no_copies.log`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`, `ev/structure.log`)
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (`rc=0`, `ev/env_drift_claims.log`; ran standalone after the initial batched shell call hit its 10-minute cap right after printing `ok`)
- `node tests/md_tables.mjs`: `doc_files_checked=8`, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0` (`rc=0`, `ev/md_tables.log`)
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL` (`rc=0`, `ev/arch_score.log`)
- `python3 tools/audit/carry_audit.py check --body ev/pr-4784-body.md`: `CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)` (`rc=0`, `ev/carry-audit.txt`)
- `node tools/policy/policy_lint.mjs --pr-body ev/pr-4784-body.md --head dd71e4f8f8eba18753474269814b07e097e9d040`: `PR-BODY: 0 error(s)` (`rc=0`, `ev/policy-lint-head.txt`; `red-history` skipped due to token env var name, so commit check-runs were walked directly via `gh api`)

## CI Status and Red Checks at `dd71e4f8f8eba18753474269814b07e097e9d040`

- Live check-runs (`ev/check-runs.txt`): `gate` `success`; all 22 `owed-reds` contexts (`ev/owed-reds.txt`, with `tests / fast (3.14, 1/4..4/4)`) are `success`, including `tests / closures`, `tests / coverage`, `tests / coverage-ratchet`, `tests / mutation`, `governance / instrument-self-tests`, `governance / wave-script`, `pr-contract / pr-contract`, `budget-raise-gate / budget-raise-gate`, and `arch-score / arch-score`.
- Only failure: non-required `tests / nightly-status` (`156750360197`), reading last `workflow_dispatch` `50715060230` (`2026-12-21T02:33:15Z`, `head_sha` `924c213a2d6e03600657d61062733cbbe2b3d385`, failing jobs `mutation-ledger-plan`, `nightly-ha (floor)`, `mutation-nightly`). Verified via `gh api`; push-event `nightly.yml` run `50785971737` on `7cb371d3e16b1708619134def3f7dd8a3f43db62` concluded `success`. Answered in PR body `## Red checks`.

## Non-Blocking Paperwork Notes (Card C5)

Note: stale-body: PR body paragraph 1 (`origin/main is 8eca9cb3`, `after: #4359`), line 5 ("13 files" vs 15 files three-dot including `dev/programme/delivery/4784.md` and `tests/closures.json`), line 47 (stale `ffd0e8d3281a` merge line), `## Figures` (`tests/doc_claims.py` reports 475 vs 476 at `dd71e4f8`), and `## Raise justification` / `## Architecture score` / `## Unpinned sites` / `## Red checks` (still quote pre-merge #4333/#4359 values `16409->16440`, `21492->21587`, `dS -0.0017`, 131 unpinned sites, and predicted reds, all of which are now merged on `origin/main` and green at `dd71e4f8`, where `arch-score` is `dS +0.0000 NULL`). Carry: dismissed: pre-merge stacked narrative superseded by merge of origin/main 7cb371d3e16b; verified clean and green at dd71e4f8
Note: stale-body: PR body `## Mutation proof` and `## Unpinned sites` cite `services.py:1665` (`raise ServiceValidationError(`); the changed string literal line is `services.py:1666`. Carry: dismissed: one-line citation offset only; mutant behavior verified in Round 1 and unchanged at dd71e4f8
Note: stale-body: PR body `## Red checks` does not list the historical `pr-contract / pr-contract` failure on superseded intermediate commit `9cae25bd1a` (`156615812169`), which cleared at `dd71e4f8`. Carry: dismissed: superseded intermediate commit; pr-contract is success at dd71e4f8
Note: live-main-moved: `refs/heads/main` advanced from `7cb371d3e16b` to `3cffcd6fe660` (#4791) during review; `git merge-tree --write-tree 3cffcd6fe660 dd71e4f8` exits 0 with no overlap on #4784's 15 files. Carry: dismissed: clean merge-tree against 3cffcd6fe660 with disjoint paths
