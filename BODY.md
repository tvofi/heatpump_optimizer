R11-OWNER-COMFORT-HOLIDAY-BAND (owner report, live install, 2026-12-17). Options -> Comfort, minimum 18 -> 19.5 over a stored holiday pair night 18 / day 19.5 returned `{'holiday_comfort_temp_night': 'comfort_outside_band'}`. That error was keyed to a field inside the collapsed `holiday` section, so the save failed with no visible message.

Two causes, two repairs:

1. `comfort_band._pair_violations` bounded the holiday pair from below by the everyday `min_temperature`. A holiday is a deliberate setback, so `violations()` now calls the holiday pair with `floored=False`.
   Rule per pair, at the head:
   - weekday: `min <= day <= max`, `night <= day`, `min <= night` while `min <= COMFORT_TEMP_NIGHT_SELECTOR_MAX`, `night <= max`, `start < end`. Unchanged.
   - weekend (`*_weekend`): the same rules, floored by `min_temperature`. Unchanged, because a weekend is everyday comfort.
   - holiday (`holiday_comfort_temp_*`): `day <= max`, `night <= max`, `night <= day`, `start < end`, plus its own selector limits. The everyday minimum no longer bounds it from below.
   - away (`away_temperature`): never a `comfort_band` input. Its own selector bounds it to 5-21 °C. It stays unchanged, and a test now pins that it saves below the minimum.
2. Any form error keyed to a field inside a `section()` was invisible. Home Assistant's `ha-form` renders an error only beside the top-level item that error names: `getError = (obj, item) => obj[item.name]`, and `ha-form-expandable` passes no `error` to its inner `ha-form` (home-assistant/frontend `dev`, `src/components/ha-form/ha-form.ts` blob `b902f1de95fffa6f33194bb56665e3eebea03c5e`, and `ha-form-expandable.ts`). So the problem was never only the collapse: an error in the first, expanded `band` section was invisible too. The new `config_flow._surface_section_errors`, called from the one `_StoredValuesAlwaysFit.async_show_form` wrapper every form passes through, expands each section that holds a refused field. It also keys that field's first code by the section's name, beside the field's own key. This also covers the stored-value-widening errors that wrapper adds.

## Head

`e1a30dd68260cb62f6091533fb1b0ea1d64ab8a4` merges the authored code head `77794819fc6a2cda150e1a724172f1595d4c640c`.

`afda67b80722b14c819aeaacc81c495c749a8e07`, merging `origin/main` (`092cc2ea82`) into the previous handoff `128a157ae3`. update_pr had refused that head with `CONFLICT ... tests/entities.py`.

Repair at this head: the merge, with the claim merge driver installed (`python3 tests/env_drift.py --install-merge-driver`). Git merged `tests/entities.py` without a textual conflict. Read back, `git diff origin/main HEAD -- tests/entities.py` shows only this PR's 46 added and 1 changed lines, so both sides' blocks are present. The ratchet gate reads `no tests/ or production comment or docstring gains a sentence over 40 words`.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd 'python3 tests/config_flow_steps.py'`:

    PROOF custom_components/heatpump_optimizer/comfort_band.py:194 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/comfort_band.py:333 CONST_SWAP: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/comfort_band.py:183 CMP_BOUND: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/comfort_band.py:194 CMP_BOUND: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:842 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:843 CONST_SWAP: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:844 CALL_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:846 RETURN_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:902 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/comfort_band.py:150 CONST_SWAP: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/comfort_band.py:183 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:3012 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/config_flow.py:3701 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

The fix reverted file by file (base copy over the head, `tests/config_flow_steps.py` run):
- `comfort_band.py` at base: `FAIL raising the minimum above the holiday night temperature saves (R11-OWNER-COMFORT-HOLIDAY-BAND) [form {'holiday_comfort_temp_night': 'comfort_outside_band', 'holiday': 'comfort_outside_band'}]`.
- `config_flow.py` at base: `FAIL a holiday above the ceiling is refused, and its section renders expanded with the code on it [{'holiday_comfort_temp_day': 'comfort_outside_band'} {'band': False, 'schedule': True, 'weekend': True, 'holiday': True, 'mold': True}]`, the night-above-day twin, and the two exact-dict checks.

## Null control

An install with no holiday keys behaves as before. Two checks show it:
- `options_comfort_holiday_setback`: "null control: with no holiday configured the same raise saves and stores no holiday key".
- `features_plan.py`'s existing "null control: a consistent band, and absent weekend and holiday pairs, raise no variant and no numbers" passes unchanged.

`_pair_violations` returns before any rule when no key of the pair is in the candidate or stored options. That guard is untouched, so an unconfigured holiday never reaches `floored`. The weekday and weekend rules are unchanged; the weekend floor is still refused below the edge and saved on it.

A form with no error, or no section holding one, keeps its own schema object: `_surface_section_errors` returns `(schema, errors)` when nothing was lifted. The existing check "an in-range page keeps its own schema object" passes. Goldens: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`.

## D12 matrix

The band is entry-wide; no D12 axis enters `comfort_band` or the section surfacing. The axes the entry points reach: hot water on/off × `two_zone_mode` off/on, each with holiday day 19.5 (setback, expect saved, no repair) and 23.5 (above ceiling, expect a contradiction). `tests/entities.py` check "a holiday setback below the minimum passes apply_schedule, the slider and the repair audit on every hot-water and zone row; ..." drives all 8 rows:

| DHW | zones | holiday day | apply_schedule | slider | repair issue |
|---|---|---|---|---|---|
| on | off | 19.5 | saves | saves | none |
| on | on | 19.5 | saves | saves | none |
| off | off | 19.5 | saves | saves | none |
| off | on | 19.5 | saves | saves | none |
| on/off | off/on | 23.5 | saves (refuses only what it introduces) | refused | raised |

No holiday configured is the null-control row above. Buffer, secondary heat, mixing valve, emitters, cooling and optional sensors: unreached. `comfort_band` reads none of their keys, and `_surface_section_errors` reads only the rendered schema.

## Figures

- Comment ratchet, run at each head by `cd <worktree> && PYTHONPATH=tests:tests/hastub python3 -c 'import comment_ratchet\nfor n,p,d in comment_ratchet.gate("origin/main"): print(p,n,d)'`, base `99d5cea938fc`:
  - head `3b0f4a0d43`: `ok` (long_units_head 2258).
  - null control, PR head `3c37b3d742`: `FAIL ... REFUSE tests/entities.py: long units 405 -> 406; new: "R11-OWNER-COMFORT-HOLIDAY-BAND: a holiday pair is a setback below the everyday minimum, so ..."`.
- Comment-only diff: `python3 -c` comparing `ast.dump(ast.parse(...))` of `tests/entities.py` at `3c37b3d742` and at `3b0f4a0d43` printed `AST-IDENTICAL`. A changed statement would have printed `AST-DIFFERS`. `git diff --stat 3c37b3d742 3b0f4a0d43` reads `tests/entities.py | 9 +++++----`, one file.
- `python3 tests/structure.py`: `module_excess_loc` 21600 -> 21599 recorded; `class_excess_loc` 16547 <= 16547. Rule: each module's lines beyond `MODULE_LOC_LIMIT`, summed.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 959 checks PASSED` at the head.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3136 ENTITY CHECKS PASSED` at the head; base `ALL 3135 ENTITY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 354 FEATURE CHECKS (PLAN SEAM) PASSED`. `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED`.
- Section-error seams, enumerated by rule: every `section()` constructor in `config_flow.py` (`grep -n "section(" custom_components/heatpump_optimizer/config_flow.py`). Each rendered form reaches HA through `_StoredValuesAlwaysFit.async_show_form`, which both flow classes inherit, so every section on every page is closed by the one wrapper. The setup screen's `_user_sensors_sections` is closed the same way.

## Architecture score

dS +0.0000. Payments tried for the +23 module lines `_surface_section_errors` cost:
- the deleted `_band_errors` pass-through, which was taken: one owner (`comfort_band`) and no wrapper.
- a 3-line docstring.

`_page_schema`/`_page` were first changed instead. That cost a class line (`class_excess_loc` +1) and covered registry pages only, so it was replaced by the wrapper, which covers every form.

## Unpinned sites

none: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 11 pinned, 0 left unpinned`; the four `_pair_violations` pins whose base lines the `floored` rule rewrote (`BOOLOP`/`CMP_BOUND` 4b2871d8, `CMP_BOUND`/`GUARD_OFF` fff830d9) are replaced by those re-driven pins.

## Red checks

- `tests / coverage-ratchet`: red at `d7441b3546` (job log: `Unable to download artifact(s): Artifact not found for name: coverage-json`). The upstream coverage job published no artifact at that head, so the ratchet had nothing to read; no line of this diff is reached. Not caused by this PR; the ratchet re-runs at this head.
- `tests / fast (3.14)`: red at `3c37b3d742` (shard 4/4, job log `FAILED python3 tests/doc_claims.py`), the comment ratchet's REFUSE of the sentence this PR added. Caused by this PR, and fixed at this head by the comment split; see Figures for the ratchet at both heads. Cheaper detector: `comment_ratchet.gate` runs in seconds and already exists; the previous head checked by hand instead (Friction).

## Merge proof

`tools/pr/prepr.sh` scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto`) at this head: `clean    no refusal`, and `CI PREDICT: no closures, fast, governance or instrument red predicted against 092cc2ea82ff`. The full `tests/entities.py` run at this head had not finished when the seat handed off, so CI is the authority for it. Null control for the merge read-back: a dropped main block would show as a removed line in `git diff origin/main HEAD -- tests/entities.py`, which shows one changed line only.

## Forward-carry

none

## Friction

- seat-identity: contradiction: the seat's role text says `git config user.name hpo-fixer`, while the brief's standing terms say `tvofi`. The commits carry `hpo-fixer` / `70032254+tvofi@users.noreply.github.com`, the seat text's pinning. Carry: dismissed: the email is the same, and the seat text is the later and more specific instruction.
- doc-claims-sentence-check: cost: the previous head's hand check of the 40-word rule missed one sentence over 40 words, which CI refused. This head runs the rule directly instead of the full `tests/doc_claims.py`: `PYTHONPATH=tests:tests/hastub python3 -c 'import comment_ratchet; ...gate("origin/main")'`, see Figures. That call takes seconds, while the full script ran past 30 minutes here. Carry: dismissed: the direct gate call is the cheaper detector and already exists.
- topic: contradiction: the per-PR task names the hand-off topic `r11-owner-holiday-band-4339-cmt`, while the seat's output section and the dispatch ref name `r11-holiday-band-4339-cmt`. This seat pushed under `r11-holiday-band-4339-cmt`. Carry: dismissed: the output section names the only refs this seat may write

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


