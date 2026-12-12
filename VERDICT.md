Fix review: blocked baf63fdd72f97469e6109c52872f5d55dc10794a code-defect: settings_index.index raises KeyError on both new pages when a redacted value is a substring of an option key

bus-nonce: 003ed7d47391af16407f83ca111921ac

Round: first review of #4256 (no earlier reviewed head).

## Block

- `custom_components/heatpump_optimizer/settings_index.py:163-164`: `index` sends `{"settings": [{key: value}, ...]}` through `diagnostics.redacted`, whose value pass (`_without_values`) rewrites mapping **keys** as well as values. It then reads each value back by its original key, `shown[i][s.key]`. When a private value (an entry name, a token or a coordinate of at least `LEAK_MIN_CHARS` = 6 characters) is a substring of an option key, that key comes back as `**REDACTED**...`, and the lookup raises `KeyError`. **Find a setting** and **All settings as text** then both fail to open for that install. This is reproduced at this head with the entry name set to `comfort`, `pump_power` or `heat_pump`, giving `KeyError('comfort_temp_day')`, `KeyError('heat_pump_power_entity')` and `KeyError('heat_pump_switch_entity')`. The control is the body's own `Villa Kallioniemi`, which renders on both pages (`ev/probe_output.txt`). The entry name is free text that the user types (`config_flow.py:1324`), so the generic row's "nothing raises" claim has an axis that its 30 installs do not cover: none of them sets a name.
- The redaction is correct. The defect is only in reading the value back. One fix that was checked: reading each line's value by position (`next(iter(shown[i].values()))`). This clears all three names and keeps `tests/config_flow_steps.py` at `ALL 873 checks PASSED`. That was a trial edit, reverted and not pushed. Any fix needs a check that drives an entry name that is a substring of a key through both steps, and that check must fail at this head.

## Findings

- Survivor of a reviewer mutant: `settings_index.py:113` `if stored not in (None, "", [], {}):` -> `if stored is not None:` leaves `tests/config_flow_steps.py` at `ALL 873 checks PASSED`. The branch where an empty stored value falls back to the pre-filled default is untested. Either pin it with a check, or delete the branch if a stored empty value is what the page shows. Carry: R11-OUTSIDE-SETTINGS-FIND

## Evidence

- Head reviewed: `baf63fdd72f97469e6109c52872f5d55dc10794a`, the PR's live head (REST `pulls/4256`). Role files are unchanged on main since the merge base.
- `git merge-tree --write-tree origin/main baf63fdd72f97469e6109c52872f5d55dc10794a`: rc 0, `LEDGER-MERGE: resolved tests/closures.json`. No conflict.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at the head: `ALL 873 checks PASSED`, 22 s. This matches the body's post-merge figure.
- Round note probe: `vacuous_probe.py --head baf63fdd72f97469e6109c52872f5d55dc10794a`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`.
- Reviewer mutant M2 (drop `s.description` from `matches`): KILLED, `1 of 873 checks FAILED`. Reviewer mutant M1: survived (see Findings).
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (three-dot diff is empty). `claimed_drift.txt` adds exactly one `config_flow` claim, matching the body's `env_drift.py --all` account. `card_claimed_drift.txt` is untouched. `env_drift.py` was not re-run by this seat.
- CI: `merge_train.py classify baf63fdd72f97469e6109c52872f5d55dc10794a --pr 4256` printed `WAIT baf63fdd72f97469e6109c52872f5d55dc10794a pending: gate red: none` at each read. The block is on code, so it does not depend on CI.
- Not re-derived by this seat: the body's archscore, structure, closure, typing and D6 figures, and the 89-mutant driver run. This verdict does not rest on any of them.
- The probe is the reviewer's own instrument (`ev/probe_name_key.py`), not a finder's harness. This PR has no finder harness (an outside request).
