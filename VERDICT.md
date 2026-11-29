Fix review: merge dfcccf2825de98366427486e9beae89e3b49ce43

bus-nonce: 1ec9cb4fababf63b1089f314855d2a14
pending-ci: gate

Round: second. The prior verdict was `blocked 22fe4b9e65 mutation-vacuous`. Delta `22fe4b9e65..dfcccf2825`: `tests/config_flow_steps.py` (+13/-1, the shown-option check) and the bot's ledger pin `grid_fee.py/peak_window_shown.RETURN_DEL.c828efc7.json`. No production line moved, so the delta does not widen the review. I still re-ran the full mutation set at this head.

## Prior finding

- The prior block is resolved. Mutant M3 (`grid_fee.py:118` `shown = str(int(minutes)) if minutes.is_integer() else ""` -> `shown = str(stored)`) is now killed: `2 of 756 checks FAILED`, `FAIL a stored window 15.0 shows the option '15' [shown '60']` and `FAIL a stored window '15.0' shows the option '15' [shown '60']` (`ev/mutants.txt`).

## Evidence

- Head `tests/config_flow_steps.py` (PYTHONPATH=tests/hastub): `ALL 756 checks PASSED`, rc 0 (`ev/head_config_flow_steps.txt`). This matches the body's 756.
- Mutation proof (my driver `ev/mut.sh`, each mutant over the whole script at this head, `ev/mutants.txt`): 7 mutants, 7 KILLED, 0 survivors.
  - M1 `_whole` -> `finite_float`: 1 FAIL `the migration stores the window as the whole number ... [stored 60.0]`.
  - M2 grid row back to `str(cur.get(...))`: 12 FAIL.
  - M3 (prior survivor): 2 FAIL, as above.
  - M5 `CONF_HOLIDAY_DAY_END_HOUR` row back to weekday-only: FAIL naming `holiday_day_end_hour: (21, 22, 22)`.
  - M6 `CONF_COMFORT_TEMP_DAY_WEEKEND` row back to weekday-only: FAIL naming `comfort_temp_day_weekend: (20.5, 21.0, 21.0)`.
  - M7 `nightly_ha.option_resubmit` posts the stored value again: FAIL `every options page's shown schema accepts the a5 resubmit`.
  - M8 renderer drops the `in PEAK_WINDOW_OPTIONS` fallback: 4 FAIL (45, True).
  - The other six Comfort rows were not re-mutated at this head. The prior round killed all eight, and those lines are unchanged since then.
- Null control: the head's `tests/config_flow_steps.py` and `tests/nightly_ha.py` over the merge-base production gives `15 of 756 checks FAILED`. All 15 fail in the two new sections: 14 grid, 1 Comfort naming all eight rows (`ev/null_control_base.txt`). The body's `7 of 744` was taken at `b34a7a2386` before the shown-option and Comfort checks existed, which is consistent with these 15.
- Figures at this head (`ev/figures.txt`): `tests/structure.py` `STRUCTURE RATCHET PASSED`, `module_excess_loc 21598 <= 21598`; `tests/closure.py select --files <the five files>` `MODE: SCOPED -- 29 script(s) run, 6 scoped out.`; `tests/env_drift.py --claims-only` `claims hygiene: origin/main ok`.
- Step 5: the three-dot diff touches no `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/` claim file, budget file or `tests/closures.json`.
- Step 14: the one ledger file added is the bot's `--pin-killed` record of `peak_window_shown RETURN_DEL`. The new production line earns it, and deleting that return kills (body, and M8/M2 at this head).
- Merge: `git merge-tree --write-tree origin/main dfcccf2825` exits 0 (tree `f25c3908a0`), so it merges cleanly.
- Head: the body names `dfcccf2825de98366427486e9beae89e3b49ce43`, the head I measured (`ev/HEAD.txt`).
- Class (step 6): the prior round enumerated all 12 `_Computed` rows of `_OPTION_FIELDS`, and each reads its stored key first. No production line moved since then, so the enumeration stands.
- Not re-derived: the nightly run ids quoted in the body (45091355082 through 46208530028), the real-HA 2026.9.3 `SelectSelector` measurements, and the `select_census.py` "1 of 19 select rows" census (scratch, not committed).
- Governance: `dev/governance/roles/` is unchanged between the merge base and origin/main.
- CI: `merge_train.py classify dfcccf2825 --pr 3968` printed `WAIT dfcccf2825de98366427486e9beae89e3b49ce43 pending: gate red: none` at every poll for about 30 minutes. No required check had concluded red. The review is complete, hence `pending-ci: gate`. The review_packet's `introduced-red: unreadable` signal (instrument-self-tests in progress at render) is left to classify.

## Findings

- Follow-up: the body's class census (`select_census.py`, 1 of 19 select rows on a `number_repairs`-defaulted key) is a scratch instrument and is not committed. A later seat cannot re-run it (fix-review step 9). This is paperwork, not a block. The `_Computed`-row enumeration that the class actually rests on was re-derived by hand in round one.
  Carry: dismissed: paperwork on a hotfix whose committed section pins every enumerated row; the census is a body figure, not the fix's harness
