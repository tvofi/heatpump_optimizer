Fix review: merge b5659c9617636d30d313bd2d27d2d91a0c3892ea

bus-nonce: f7b975c82d1b69be0db2dd2ab88868c2
Round: 1

Note: root-cause-unrecorded: on `b5659c9617636d30d313bd2d27d2d91a0c3892ea`, `CI edit` (`49208633236`) attempts 1 and 2 failed required check `gate` solely because concurrent `CI code` run `49208633798` was still running (its attempt 1 failed non-required `tests / replay` on `synthetic-dhw-only.json` CPU ratio jitter 2.545 > 2.38 and passed on attempt 2, after which `CI edit` attempt 3 `gate` passed); `## Red checks` omits that earlier rerun `gate`. Carry: dismissed: paperwork only; concurrent CI code run caused the temporary gate hold and no defect remains on the green head.

Note: unverified-figure: `export._mysql_url input domain: 1124 URLs, 0 mis-split` in `## Figures` states no re-derivation command or corpus in the body or tree (`fix-review.md` step 8); independent adversarial edge cases (raw `/`, `#`, `?`, `:`, percent-encoding, absent/empty userinfo, IPv6, invalid/out-of-range ports) were verified directly. Carry: dismissed: paperwork figure only; _mysql_url edge cases verified directly.

## Evidence

- Branch state & clean merge: head `b5659c9617636d30d313bd2d27d2d91a0c3892ea` (merge-base `94b29e25578a916950e934e108498efac0b157bb`, `dev/governance/roles/` diff empty vs `origin/main`). `git merge-tree --write-tree origin/main b5659c9617636d30d313bd2d27d2d91a0c3892ea` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`, tree `2233958c47282af978c30e4351e55af5bb6cb0f0`). `merge_train.py classify --pr 4286` prints `GREEN` for `--stage review` and `--stage verdict`.
- Live CI (head `b5659c9617636d30d313bd2d27d2d91a0c3892ea`): 33 successful, 15 skipped, 0 failing (`gate`, `pr-contract / pr-contract`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `tests / fast (3.14, 1..4/4)` including 3091 entity checks, `tests / closures`, `tests / mutation` re-verifying `debugger.py:668 RETURN_DEL`, `tests / replay`, `tests / typing`, `tests / coverage`, `governance / env-matrix`, `governance / instrument-self-tests`, `hassfest`, `CodeQL`).
- Targeted checks run locally at `b5659c9617636d30d313bd2d27d2d91a0c3892ea`:
  - `tests/open_meteo.py`: passed (forecast & satellite coordinates sent at `replay_doc.MAX_COORDINATE_DECIMALS` = 2 places).
  - `tests/debug_collect.py`: `ALL 196 DEBUG COLLECT CHECKS PASSED` (recorder history & build error classes via `debugger._unread`, Tibber refusal naming no candidates, `binary_sensor` away toggle redacted while `external_heat_entity` control survives).
  - `tests/config_flow_steps.py`: `ALL 891 checks PASSED` (`settings_index` redacts `AWAY_ENTITY_KEYS` while keeping ordinary slots).
  - Targeted `replay` subchecks: `tibber_price_checks` 11/11, `away_toggle_checks` 1/1, `recorder_checks` 32/32 passed; direct `export._mysql_url` / `_mysql` domain checks (raw `/`, `#`, `?`, `:`, percent-encoding, absent/empty userinfo, IPv6, invalid/out-of-range ports) passed.
  - Targeted `dst_checks` loader check, `entities` `_hh_pickers` census, and `settings_index` redaction/over-redaction controls passed.
  - `tools/audit/seat/seat_venv.sh --self-test` (32/32) and `tools/audit/seat/cloud-setup.sh --self-test` (30/30) passed; `.claude/workflows/audit-find.js` no longer installs `jsonschema` by name; all `pip install` sites in both seat recipes use `--require-hashes`.
- Class-open & domain verification: enumerated every `EntitySelector`/`_entity_of` in `config_flow.py` and every `CONF_*_ENTITY`/`ENTITIES` in `const.py` (only `CONF_AWAY_PRESENCE_ENTITY`, `CONF_HOLIDAY_CALENDAR_ENTITY`, and retired `CONF_AWAY_RETURN_ENTITY` hold household/away entities; `PRIVATE_ENTITY_ID` covers `person`, `device_tracker`, `calendar`, and `AWAY_ENTITY_KEYS` redacts all three by key and value); enumerated every `latitude`/`longitude` and `aiohttp` request site (`OpenMeteoSolar._fetch_forecast` and `_fetch_observed` are the only outbound coordinate requests); enumerated every `urlsplit`/`db_url` site (`tools/replay/export.py` alone parses `db_url`).
- Ratchets, claims & architecture: `tests/structure.py` (`STRUCTURE RATCHET PASSED`), `archscore` (`Architecture score: dS +0.0000 NULL`), `tests/mutation_table.py --pin-killed --base 94b29e25578a916950e934e108498efac0b157bb` (0 new unpinned sites; 1 pinned site `debugger.py:_unread.RETURN_DEL.68bfde50`), `tests/env_drift.py --all` (`NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`), `tests/card_drift.mjs` (`identical in all 50 states`), `prepr.sh --version-edit` (`no version edit`), `tests/closure.py select` (`MODE: SCOPED -- 37 script(s) run, 4 scoped out`), `ref_privacy.py --check` (0 refused), `carry_audit.py check` (0 errors).
- Hand-mutants (5 targeted edits, each killed at `rc=1` and restored cleanly with `git diff --quiet`):
  - `replay_doc.py` `choose_price_entity` listing candidates -> killed by `replay.tibber_price_checks`.
  - `debugger.py:998` `_unread(err)` reverted to `{err!r}` -> killed by `tests/debug_collect.py`.
  - `diagnostics.py:116` `TO_REDACT` without `*AWAY_ENTITY_KEYS` -> killed by `tests/debug_collect.py`.
  - `open_meteo.py:431` `_point` reverted to `:.6f` -> killed by `tests/open_meteo.py`.
  - `tools/replay/export.py:323` `_mysql` using `urlsplit(url)` directly -> killed by `replay.recorder_checks`.
