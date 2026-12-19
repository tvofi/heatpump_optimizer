Hardening across five small seams, one commit each:

- replay: the Tibber price-sensor refusal states counts; the command-line export lists the candidates on its own exit. The debug bundle records a recorder or build error by its class.
- diagnostics: `const.PRIVATE_ENTITY_ID` also covers `device_tracker`, and the away presence, away return and holiday calendar options join `TO_REDACT` by key (`diagnostics.AWAY_ENTITY_KEYS`).
- replay export: `export._mysql_url` reads a MySQL URL's user and password by SQLAlchemy's grammar before `urlsplit` sees the rest; a non-numeric port exits with a fixed message.
  The options' find-a-setting text (`settings_index`, which prints through the same redaction) now shows those three options' entities redacted.
- open_meteo: requests send the coordinate at `replay_doc.MAX_COORDINATE_DECIMALS` places.
- seat recipes: cloud-setup.sh installs uv from the typing lock's pin and hashes, wheel only; both recipes keep the interpreter's own pip; seat_venv.sh's self-test checks every pip install in both recipes is hash-checked.

## Head

`b5659c9617636d30d313bd2d27d2d91a0c3892ea`, base `dc0facbae733e874449a7733d8f349964c8c68a0`, measured 2026-12-13.

## Mutation proof

- `mutant_run.py --probe --diff dc0facbae7...HEAD --cmd '<tests/replay.py recorder_checks driver> tests/replay.py' --mutant 'tools/replay/export.py:338 LINE_REVERT'` → `PROOF ... killed by tests/replay.py, which the diff changed; green on the head and on an inert edit`
- same, `tools/replay/export.py:323 LINE_REVERT` → `PROOF`
- `mutant_run.py --probe ... --cmd 'python3 tests/debug_collect.py' --mutant 'custom_components/heatpump_optimizer/debugger.py:974 LINE_REVERT'` → `PROOF ... killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- same, `debugger.py:998 LINE_REVERT` → first `SURVIVED`; the history-query check was added, then `PROOF`.
- `mutant_run.py --probe --diff dc0facbae7...HEAD --cmd 'python3 tests/debug_collect.py' --spec <TO_REDACT without *AWAY_ENTITY_KEYS>` → `PROOF away_key_redaction_reverted: killed by tests/debug_collect.py`
- Hand: the refusal restored to its old text → `tibber_price:refusal_names_no_candidate` red; `_point` back to six places → tests/open_meteo.py red; the pip upgrade restored in seat_venv.sh → its self-test red; const.py's domain rule reverted → tests/entities.py's UX-7 checks red.
- `tests/mutation_table.py --pin-killed --base origin/main` → `PIN KILLED: 1 pinned, 0 left unpinned` (debugger.py:668 RETURN_DEL, killed by tests/debug_collect.py).

## Null control

Each new check is red at the base and green at the head; an install that sets none of the affected options reads the same before and after (`GOLDEN_MODE=drift`: `NO UNCLAIMED DRIFT: 56 scenario(s)`).

## Figures

- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 37 script(s) run, 4 scoped out.`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff dc0facbae7 HEAD`: `Architecture score: dS +0.0000 NULL`.
- `export._mysql_url` input domain: 1124 URLs, 0 mis-split.

## Red checks

`UNDER-SCOPED` (open_meteo.py now imports replay_doc.py): the 12 affected closures re-recorded with `derive_closures.sh --single` (partial merge; tests/card.mjs and tests/card_drift.mjs exit 1 under the Darwin recorder and pass unrecorded); `ci_predict.py --only under-scoped`: no closures red predicted. `tools/pr/prepr.sh` at b5e262ac: `rc=1` on that prediction and the then-unpinned mutation site, pinned since. The node scripts (tests/card.mjs, tests/card_drift.mjs) are CI's.

Merged main `94b29e25` (`4392ec8d`). CI on f9a95306 against main: `tests/config_flow_steps.py`'s optional-slot check expected the raw id for the away options (now `**REDACTED**`, the expectation updated; with the away keys taken back out of `TO_REDACT` it fails 1 of 891); `tests/dst_checks.py`'s open_meteo loader list gains `replay_doc`; four comment sentences split under the 40-word ratchet (`comment_ratchet: OK`). Locally: `ALL 891 checks PASSED`, `doc_claims.py` `ALL 473 checks PASSED`, `features_model.py` rc=0. `tools/pr/prepr.sh` at this head ran with `PREPR_SKIP_CODE=1`; the code lane is CI's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

