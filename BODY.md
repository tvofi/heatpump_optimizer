R11-SEAM-product-text (critical path): after this round's behaviour groups merged, every user-facing string says what the code does. Placeholders match across languages, and each language uses one copy style. The text ledger verifies it. The diff covers seven findings (D4-s2-02 is merged into D10-s2-03) and the group's four roster carries. This body describes only this diff; its figures were taken against merge base 7eec6bb935 unless a line names `3f27f27d60`, the merge base since the bot's `ci: merge main` (dcbc73664e).

Refs #3780 #3798 #3746 #3747. The roster row lists these four under `issues` and none under `fixes`, so this PR closes none of them. After this diff, #3780 and #3798 have no remainder in this group's scope apart from the two `## Forward-carry` items. #3746 and #3747 list findings outside this group.

What changed:
- D6-s6-01, `translations/de.json`: a German text that quoted a label now quotes the label a German screen shows. Thirteen texts quoted an English label or an older German one, for example „Mold Floor Breach“, „Model Restart Advisor“, „Optimizer active“, „Restore learned snapshot“, „Lower floor (modelled)“ and „Gelernte Momentaufnahme wiederherstellen“. In sv, the lift quote now carries "(ingen shuntventil)".
- D4-s3-06: config and options page titles are sentence case in strings.json, en and sv. That is six en titles and three sv titles, for example "Temperature settings" and "Termisk modell & optimering". The matching headings in `docs/configuration.md` and `docs/setup.md` changed with them.
- D4-s3-07: each language has one quote style. de uses „…“ (29 straight-quoted spans rewritten). en and sv use straight quotes (8 and 6 typographic spans rewritten), and so does the card's en/sv STRINGS (3 each). The blueprint `economy_mode_on_price_peak.yaml` writes "1.5 °C" and "15 °C" instead of a bare "C".
- D6-s2-01, carry strings-1324-charge-kept: the `dhw_hysteresis_entity` help in all four catalogues and in `docs/configuration.md` now says a charge *already under way* at the current step is kept. Since #3863, `dhw_start.drop_unstartable` keeps a first-step run only while `charge_running`.
- D4-s2-51: `config_flow.async_step_user` no longer passes `description_placeholders={"tibber_info": ...}`. None of the three languages' text rendered it.
- Carry 0 (ce7e3bb7): the card's `reasons.dhw_window` and `reasons.dhw_preheat` labels say what `classify_dhw_steps` decides: a charge inside or outside a hot water window. The old labels made a claim about the present ("needed now") or about price ("while electricity is cheap"). en/sv/de, with `tests/card.mjs`'s three expectations.
- Carry 2 (e1337980), #3798: no refusal splices English into a translated message.
  - `DHWWindowError` carries `reason` and `token`, and `ManualPlanError` carries `reason` and the caller's own values.
  - `services.py` raises `windows_<reason>` (6 keys, `{token}`), `manual_plan_<reason>` (7 keys), `quiet_windows_overlap_hot_water`/`_silent` (`{window}`, `{other}`, `{day}`, from `quiet_windows.Overlap`), and `simulate_plan_invalid_wood_slots`/`_wood_fuel_not_ready` (`wood_fuel.WOOD_SLOT_ERRORS`).
  - Nine of the twelve keys with an `{error}` slot are gone. Seven are replaced by the keys above: `apply_schedule_invalid_dhw_windows`, `set_thermal_params_invalid_dhw_windows`, `simulate_plan_invalid_windows`, the three `*_invalid_quiet_windows` keys and `manual_plan_invalid_slots`. `simulate_plan_failed` and `diagnose_interval_failed` lose the slot.
  - The coordinator's three update-cycle keys keep it: `update_failed`, `tibber_auth_failed` and `tibber_fetch_failed`. `tests/features.py` pins that a core step's error reaches the user ("a core step raising becomes UpdateFailed, in the entity layer's own language"), and the carry named services.py's sites, not these (`## Forward-carry`).
  - The worker's own text in `diagnose_interval` (service and button) now goes to a WARNING log line. `tests/worker_deadlines.py` expects the refusal's placeholders to be `{"entry_ids": "e1"}`.
  - `_simulate_refused` words a what-if refusal outside `handle_simulate_plan`, which keeps that handler under the cc-15 count.
  - Each English fallback states only what its catalogue message states, which `tests/entities.py`'s fallback rule requires.
  - The two new WARNING lines join `tests/entities.py`'s reasoned per-call list (`_R10_LOG_ALLOWED_BY_REASON`, one each), which the N-log-flood barrier requires.
  - `tests/doc_claims.py`'s exception census reads a reason-built key (`f"windows_{reason}"`) as a glob that every catalogue must match, and reads both arms of a conditional key. Before, it read the four reason-built sites as `<services.py:N>` and refused them.
- D10-s2-03 (D4-s2-02), D6-s4-02, and D6-s2-01's other rows: already closed at the merge base by the behaviour groups (`## Figures`). This PR adds pins rather than fixes.
- Carry 1 (3b245251, `APPLY_CLOCK_SKEW_MS` upper side): already pinned on main by 1dba0f90a2, "a run starting two steps before the window is sent (#3636)". The review's mutant is killed (`## Mutation proof`).

Pins:
- `tests/entities.py`, "R11-SEAM-product-text: the shipped copy" (before R11-OWNER-LEGAL-STRINGS) checks:
  - placeholder parity of each translation against strings.json;
  - no English label quoted in a de or sv text;
  - sentence-case titles (en, sv, strings.json);
  - one quote style per language, with a rule required for every `SHIPPED_LANGS` member;
  - no bare "15 C";
  - every literal `description_placeholders` key rendered by its step's text.
  Each rule carries a planted null control.
- Also in `tests/entities.py`:
  - R11-PRODUCT-TEXT-PINS holds the card labels to the narrative's claim detector.
  - It drives `drop_unstartable` under and without a charge under way, and holds the hysteresis help to the result.
  - The fallback rule now reads a key built from a template (`_ut_keys`, every catalogue key the template can name; a template that names none is a finding) and a refusal a helper returns. A null control covers this.
- `tests/features_surface.py`, a new span "R11-SEAM-product-text: a refusal carries no English text (#3798)", checks:
  - a census of every `DHWWindowError` and `ManualPlanError` raise against all four catalogues' placeholders;
  - the wood keys;
  - no translation placeholder read from an except-bound name other than via `.placeholders`, `.token` or `.reason`;
  - no `{error}` slot except the coordinator's three. The exemption must equal the keys `coordinator.py` passes `error=` to through `_raise_update_failed`/`_raise_auth_failed`, so it cannot grow quietly.
  It sits there, not in `tests/features.py`, because of the R11-OWNER-FEATURES-SPLIT freeze (`features_freeze.py --check`: HOLDS; `tests/features.py` stays at 106452 lines).
- `tests/features.py`: `_ET_KEYS`/`_SVC_KEYS` and the driven service checks name the new keys.
- Finder harness ports, both reading a key built from a reason code:
  - `dev/audit/rounds/round11/D10/s2/exc_translations.py` judges such a key on every catalogue key it names.
  - `dev/audit/rounds/round11/D6/s6/ledger.py` counts an exception key as raised when an f-string template matches it.
  - D6-s6's facts/checks were ported earlier to this tree's signatures (`_prefill_schema`, the widget call, conditional entities, `arbiter_record.log_steps`, f-string attributes). Its heat-curve regex now reads `\(ECL110\)|Für Danfoss-ECL110`: that regex matches 3 at 92d38ecb and 0 at this head.
- Structure: `class_excess_loc` 16995 -> 16992 and `module_excess_loc` 21671 -> 21668 are re-recorded downward (`git diff 7eec6bb935...3015b840ef -- tests/structure_budgets.json`; corrected from the figures review b8ea3ca6 found wrong). The bot's merge of main took main's table and dropped the `class_excess_loc` -3; `79f51041e9` re-records it against merge base `3f27f27d60`: `PYTHONPATH=tests/hastub python3 tests/structure.py` reads `class_excess_loc=16992` at `3f27f27d60` and `16989` at this head, and `STRUCTURE RATCHET PASSED` after the record. `module_excess_loc` reads 21667 in main's table, unmoved by this delta. The cause is the three lines of the dead placeholder; the commit says so.

- Measured outside `## Figures`, because the instrument is this PR's own rule and has no in-tree command at the merge base. The `tests/features_surface.py` #3798 rules were sliced and run over both trees:
  - `{error}` slots across the four catalogues: 48 -> 12 (12 keys -> the coordinator's 3);
  - translated-error placeholders read from an except-bound name: 5 -> 0 (button.py 273; services.py 463, 805, 1142, 1289).
  - D6-s4-02 was closed at the merge base by the behaviour groups. The finder's rows read B1 0, B2 1 and B12 11 there, and the code now keeps one charge back, which the text states.
  - D6-s2-01: at the merge base, `probes.py` reads all five strings.json rows true. The sixth row, the hysteresis help, is the carry fixed above.

## Head

`cc64126855bca33f09864fa629fe2fb229aa61ed` merges `origin/main` `0f8d28a7c2` (#4150) into `07ee7319e8a9ce93e73f822f736c819e88095e99`, and is the head for re-review. The pull request read `DIRTY` at `07ee7319e8` (`mergeable_state`), and `git merge-tree --write-tree --name-only origin/main 07ee7319e8` named one conflicted path, `tests/features_surface.py`. Merge base `0f8d28a7c2`, read at 2026-12-07T05:37Z.

Resolution: both sides added a section before the script's closing `sys.exit(R.close(...))`. This head's "R11-SEAM-product-text: a refusal carries no English text (#3798)" section is kept first, then main's "R11-MUTPIN-name-match" section, each unchanged. Null control for "both sides are preserved": the sorted changed-line set of `git diff 176712a655 07ee7319e8 -- tests/features_surface.py` (this PR against its old base) and of `git diff origin/main cc64126855 -- tests/features_surface.py` hash equal (md5 `b8699229…`), and so do `git diff 176712a655 origin/main` and `git diff 07ee7319e8 cc64126855` on that file (main's side); a resolution dropping or doubling either section changes those hashes. No other path conflicted, and no claim file, `VERSION` or `RELEASE_NOTES.md` heading moved in this delta.

Local runs at `cc64126855`, `PYTHONPATH=tests/hastub`: `tests/features_surface.py` prints `ALL 543 FEATURE CHECKS (surface) PASSED`; `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tests/closure.py select --diff 07ee7319e8` reads `MODE: FULL` (main's own `tools/ci/selftest_closures.json` change in the merge delta); `--diff 0f8d28a7c2` (this PR against its new base) reads `MODE: SCOPED -- 35 script(s) run, 5 scoped out`. CI runs the rest and decides.

The record of the earlier heads follows unchanged.

`e280c2483b67a8ecdb0ef14e3b99add33210e9ff` is the head for re-review. It is two merges of `origin/main` onto this PR's previous head `dd646e6ca284219374b08615dde742eb1282248c`. The merge train skipped `dd646e6c` because main had moved past `f6ac703681` and the PR stopped merging cleanly.
- `5ec7d05c92` merges `origin/main` `e273fc9d0d` into `dd646e6c`. It resolves the conflicts listed below.
- `e280c2483b` merges `origin/main` `50280679d7` (#4111, #3907) into `5ec7d05c92`, with no textual conflict. The `ledgermerge` driver resolved `tests/structure_budgets.json` and `tests/closures.json`; without the driver, GitHub's merge could not combine them, which is what `ci_predict.py` refused at `5ec7d05c92`. Against `50280679d7`, no structure metric rises and no key is added or dropped. Two are lower: `class_excess_loc` 16987 -> 16984 and `module_excess_loc` 21669 -> 21666.

The merge base is `50280679d7`.

Delta from `dd646e6c`: these two merge commits and no other commit. Main's own changes come in unchanged. Four paths conflicted, resolved as follows:
- `custom_components/heatpump_optimizer/translations/de.json`, `boost_invalid_duration`: this PR changed the quotes to „{value}“ (D4-s3-07), and main reworded the message ("ein Boost oder eine Sperre dauert") and added `boost_all_needs_block` and `block_length_needs_all` after it. The resolution takes main's wording and both new keys, with this PR's „…“ quotes. `grep -c '\\"' translations/de.json` reads 0 at `dd646e6c` and at this head.
- `tests/features.py`, `_ET_KEYS`: this PR's lines (the wood keys; `simulate_plan_failed` and `diagnose_interval_failed` without `{error}`; `simulate_plan_invalid_windows` and `set_thermal_params_invalid_dhw_windows` removed). Main had joined the two `restore_learned_snapshot_*` entries onto one line, and that join is kept. Main's `boost_all_needs_block`/`block_length_needs_all` entry is outside the hunk and comes in unchanged.
- `tests/features_actuation.py`: both sides added a section at the end of the file. This PR's "the diagnose button's refusal carries no worker text (#3798)" comes first, then main's "R11-MUTPIN-pump-arbiter" section, both unchanged, followed by the shared `sys.exit(R.close(...))`.
- `tests/structure_budgets.json`: the `ledgermerge` driver resolved it without a conflict. Against main's table, no metric rises, no key is added and no key is dropped. Two are lower: `class_excess_loc` 16992 -> 16989 and `module_excess_loc` 21669 -> 21666, which is this PR's re-record. `python3 tests/structure.py` at this head prints `STRUCTURE RATCHET PASSED`.

Null control for "this PR's intent is preserved": for each conflicted file, the sorted set of changed lines in `git diff f6ac703681 dd646e6c -- <f>` (this PR against its old base) is compared with `git diff origin/main 5ec7d05c92 -- <f>` (the first merge against main), and the same comparison holds at `e280c2483b` against `50280679d7`. `tests/features.py` and `tests/features_actuation.py` hash equal (md5 `da47599f…` and `897bc9e6…` on both sides). `de.json` differs in exactly one line pair, the `boost_invalid_duration` line, which now carries main's wording. A resolution that dropped or doubled either side would change these hashes. No claim file, no `VERSION` and no `RELEASE_NOTES.md` heading moved in this delta.

Local runs at `5ec7d05c92` (the second merge adds no conflicted path and only main's own changes) with `PYTHONPATH=tests/hastub`. `python3 tests/closure.py select --diff e273fc9d0d` reads `MODE: SCOPED -- 35 script(s) run, 5 scoped out`, and of those this run covered the ones the conflicted files and the PR's own pins reach:
- `tests/features_actuation.py`: `ALL 109 FEATURE CHECKS (ACTUATION SEAM) PASSED`. That is 106 at `35d743ccd5` plus main's three arbiter checks, and this PR's #3798 button check reads ok.
- `tests/features_surface.py`: `ALL 536 FEATURE CHECKS (surface) PASSED`.
- `tests/doc_claims.py`: `ALL 450 checks PASSED`.
- `tests/manual_plan.py`: `ALL 132 manual plan checks PASSED`.
- `tests/guard_pins.py`: `ALL 458 GUARD PIN CHECKS PASSED`.
- `tests/config_flow_steps.py`: `ALL 765 checks PASSED`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 -m py_compile tests/features.py tests/features_actuation.py`: ok.
- `tests/card.mjs` (after `tests/plan_view.py`): with node's default heap, it ran 1450 `ok` checks with no FAIL, then aborted with `JavaScript heap out of memory` at 2 GB (load average 60+). With `NODE_OPTIONS=--max-old-space-size=8192` it prints `ALL CARD CHECKS PASSED` (1549 `ok`). `tests/entities.py` (exclusive lease) was stopped after 82 minutes because the machine was swapping, and was not re-run. CI runs it and decides.

`tests/features.py`, whose `_ET_KEYS` hunk conflicted, was not run in full locally because it runs for more than an hour at this load. Its changed-line set against main equals this PR's own (the null control above), and CI runs it. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` on this body at `5ec7d05c92`: rc=0, `CI PREDICT: no closures, fast, governance or instrument red predicted`, `PR-BODY: 0 error(s)`. The run was scoped this is a merge-only delta under the hotfix-scoped prepr ruling, and the merge changed no closure: `tests/closures.json` was resolved without a conflict.

## Mutation proof

### Review b8ea3ca6's block, mutant by mutant

The killing span is the new rows after "apply_manual_plan refuses a slot ending before it starts ..." in `tests/features_surface.py`: each other `manual_plan_<reason>` the service reaches (`invalid_slot`, `invalid_datetime` as text and as a non-text value, `slots_overlap`, `expiry_not_future`, `slot_beyond_window`) driven through `apply_manual_plan` and compared, key **and** placeholder values, with the call's own input; and `simulate_plan_no_prices` through `simulate_plan` on the span's planned entry with `_prices` cleared. Slot times carry an explicit `+00:00` offset, so the parsed slot's `isoformat()` is the caller's own string; the overlap and beyond-window rows send two slots, so naming the other slot is wrong.

`python3 tools/audit/seat/mutant_run.py --probe --diff 3f27f27d60...HEAD --spec <the reviewer's four mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` at `35d743ccd5`:
- `PROOF mp_overlap_next_start: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. Fails on "apply_manual_plan refuses two overlapping slots as manual_plan_slots_overlap, filled with the call's own values (#3798)" [got `next_start` `2030-06-01T10:00:00+00:00`, want `2030-06-01T11:00:00+00:00`].
- `PROOF mp_beyond_window_first_slot: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. Fails on "apply_manual_plan refuses a second slot past the window as manual_plan_slot_beyond_window, filled with the call's own values (#3798)" [got the in-window slot's start, want the slot 22 h out].
- `PROOF mp_nonstr_value_blank: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. Fails on "apply_manual_plan refuses a start that is not text as manual_plan_invalid_datetime, filled with the call's own values (#3798)" [got `{'value': ''}`, want `{'value': '1030'}`].
- `PROOF svc_no_prices_as_no_plan: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. Fails on "simulate_plan with a plan but no prices is refused as simulate_plan_no_prices (#3798)" [`plan=True got ('simulate_plan_no_plan', {'entry_ids': 'test_entry'})`]. A fast gated script now kills it, so `tests/features.py:28608`'s kill is no longer the only one.

`slots_not_a_list` has no row: `SERVICE_SCHEMA_APPLY_MANUAL_PLAN` reads the slots as `vol.Any(None, [dict])`, so a non-list never reaches the rule through `apply_manual_plan`, and its raise passes no placeholder, so no value can be wrong; its reason is pinned by the raise census (`manual_plan_reason_unkeyed`, `## Mutation proof`'s earlier rounds). `bed802ccc5` drove it through `parse_channel` instead, and that import of `heatpump_optimizer.manual_plan` made `dev/audit/harnesses/features_freeze.py` read the span's home as `tests/features_actuation.py`: `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: REFUSED (1 refusal(s))` at `79f51041e9` and `FEATURES FREEZE: HOLDS (0 refusal(s))` at `35d743ccd5`, which removes the row (`tests/entities.py`'s freeze check and its copy null control failed on that refusal at `79f51041e9`).

Each mutant was also applied alone in a detached worktree and the script run whole: every one read `1 of 534 FEATURE CHECKS (surface) FAILED` at `bed802ccc5`, that one check being the row named above. Null control: the reviewer's `null_comment` (a comment added above `_simulate_refused`) read `ALL 534 FEATURE CHECKS (surface) PASSED` there; this head reads `ALL 533 FEATURE CHECKS (surface) PASSED`, and `features_surface.py` at `dcbc73664e` reads `ALL 526 ...`, the seven new rows being the difference. The four mutants survived that file (review b8ea3ca6, `ev/mutants.txt`), which is the control that these rows, not an older check, kill them.

### Review f1576f0f's survivors, and every line revert of the diff

Each mutant below was applied by itself to the working tree at this head and restored after; the driver is the reviewer's own `evidence/drive.py` from `review/4104` (named mutants) and a line-number driver over `vacuous_probe.py --spec-out` (line reverts), each running the in-tree scripts `PYTHONPATH=tests/hastub python3 tests/features_surface.py` and `tests/features_actuation.py`. The killing check is the new span tail "R11-SEAM-product-text: a refusal carries no English text (#3798)": each window reason, overlap kind, wood code, manual-plan rule and diagnose failure driven through its service (the button through `DiagnoseIntervalButton.async_press`) and read for its translation key **and its placeholder values**.

The reviewer's five, each failing on the mutated line for the reason the fix states:
- `dhw_schedule.py:183` `reason="invalid_minute"` -> `"invalid_hour"`: `KILLED` on "apply_schedule refuses dhw_windows '06:75-07:00' as windows_invalid_minute, filled with the user's own token (#3798) [got ('windows_invalid_hour', {'token': '06:75'})]".
- `dhw_schedule.py:189` `token=token` -> `token=f"Invalid hour in '{token}'"`: `KILLED` on "apply_schedule refuses dhw_windows '25-99' as windows_invalid_hour ... [got ('windows_invalid_hour', {'token': "Invalid hour in '25'"})]".
- `quiet_windows.py:683` `("silent", ...)` -> `("hot_water", ...)`: `KILLED` on "an off window overlapping only a silent window is refused with the silent wording and the day's selector token [got ('quiet_windows_overlap_hot_water', ...)]".
- `quiet_windows.py:689` `format_day_selector([day])` -> `_DAY_NAMES[day]`: `KILLED` on the same check and its hot-water sibling (`{day}` reads "Tuesday", not "Tu").
- `services.py:490` `if error in WOOD_SLOT_ERRORS` -> `if False`: `KILLED` on both "simulate_plan with wood slots (... no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready / simulate_plan_invalid_wood_slots [got ('simulate_plan_failed', ...)]".
- The reviewer's `coord_detail_dropped` (`coordinator.py` `**err.detail` dropped): `KILLED` in `features_surface.py` too, on "simulate_plan refuses dhw_windows '25-99' as windows_invalid_hour [got ('KeyError', "'error_reason'")]".
- Null: the reviewer's comment-only `null_comment` mutant `SURVIVED`; the unmutated head reads `ALL 526 FEATURE CHECKS (surface) PASSED` and `ALL 102 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

`vacuous_probe.py` rule C, each production line the diff edits one-for-one, restored to its base text:
- Re-anchored at `f18a66a35e`: main's merges moved nine of these lines, same text (old -> new: coordinator.py 10960 -> 10957; services.py 432 -> 436, 866 -> 894, 950 -> 978, 958 -> 986, 1286 -> 1314, 1287 -> 1315, 1414 -> 1442, 1417 -> 1445). Re-run at `f18a66a35e`, `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <the nine reverts vacuous_probe.py --spec-out wrote, widened to one unique line pair at services.py:1445> --cmd 'python3 tests/features_surface.py'`: all nine `KILLED`, null control `SURVIVED NULL`. The kill reasons below were read at the earlier heads they name.
- `button.py:274 LINE_REVERT`: `KILLED` by `tests/features_actuation.py` on "the diagnose button refuses a worker failure as diagnose_interval_failed with no worker text in its placeholders or its English fallback (#3798)".
- `button.py:277 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "no translated error fills a placeholder from an exception's text (#3798)".
- `coordinator.py:10957 LINE_REVERT` (`:10961` before the bot merge moved it one line; `async_simulate`'s `return {"error": str(err), "rate_limited": False, **err.detail}`): `KILLED` by `tests/features_surface.py` on "simulate_plan refuses dhw_windows '25-99' as windows_invalid_hour, filled with the user's own token (#3798)"; re-run at `bed802ccc5`: `PROOF custom_components/heatpump_optimizer/coordinator.py:10960 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`.
- `dhw_schedule.py:395 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "an off window overlapping only a silent window is refused with the silent wording and the day's selector token (#1910, #3798)".
- `quiet_windows.py:654 LINE_REVERT`: `SURVIVED`, equivalent: a return annotation (`-> Overlap | None` back to `-> str | None`) under `from __future__ import annotations` (quiet_windows.py, line 50), never evaluated at run time; the `Overlap` it returns is pinned by the overlap checks above.
- `services.py:436 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "an off window overlapping a hot-water window is refused with the hot-water wording and the day's selector token (#1910, #3798)".
- `services.py:894 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "set_thermal_parameters refuses quiet_off_windows '25-99' as windows_invalid_hour, filled with the user's own token (#3798)".
- `services.py:978 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "simulate_plan refuses quiet_silent_windows '25-99' as windows_invalid_hour, filled with the user's own token (#3798)".
- `services.py:986 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)".
- `services.py:1314 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "apply_manual_plan refuses a slot ending before it starts with its rule's own key, filled with the slot's own times (#3798)".
- `services.py:1315 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "no translated error fills a placeholder from an exception's text (#3798)".
- `services.py:1442 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "the diagnose_interval action refuses a worker failure as diagnose_interval_failed with no worker text in its placeholders or its English fallback (#3798)".
- `services.py:1445 LINE_REVERT`: `KILLED` by `tests/features_surface.py` on "the diagnose_interval action refuses a worker failure as diagnose_interval_failed with no worker text in its placeholders or its English fallback (#3798)".
- `wood_fuel.py:349 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.
- `wood_fuel.py:352 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.
- `wood_fuel.py:356 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.
- `wood_fuel.py:360 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.
- `wood_fuel.py:412 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.
- `wood_fuel.py:414 LINE_REVERT`: `SURVIVED`, equivalent: the base text returns the literal the head's constant holds (`INVALID_WOOD_SLOTS == 'invalid_wood_slots'` and `WOOD_FUEL_NOT_READY == 'wood_fuel_not_ready'` both print `True` at this head; null: `INVALID_WOOD_SLOTS == 'wood_fuel_not_ready'` prints `False`), so no program can tell the two apart. The constants exist so `services.py` keys a refusal on the same names (`WOOD_SLOT_ERRORS`), which the wood checks above pin.

Five of those kills are not the edit's own rule failing, and are recorded as such: `services.py:432`, `:866` and `:950` restore an argument `_refuse_quiet` no longer takes (a `TypeError`), `dhw_schedule.py:395` a name the head renamed (a `NameError`), and `services.py:958` the error string where `_simulate_refused` now takes the whole answer (a `TypeError`). Their edits' rules are pinned by value instead: each service's window refusal is `windows_<reason>` with its token (the 6 + 3 window checks), and a refused what-if keeps its own key and placeholders (the wood and `dhw_windows` checks).

The diagnose kills are read from `tests/features_surface.py` and `tests/features_actuation.py`, not `tests/worker_deadlines.py`: that file defines `run(R, ...)` for `tests/features.py` and, run on its own, exits 0 having checked nothing.

Fix reverted: production at the merge base with these tests stops `tests/features_surface.py` at import (`ImportError: WOOD_SLOT_ERRORS`, the reviewer's `evidence/fix-reverted-features_surface.txt`); each line revert above is the per-line form of that control, failing on a check, not an import.

### Earlier rounds

Driver: `../mutants.py`, which applies each mutant in a separate worktree at this head and runs this PR's new checks sliced verbatim from `tests/entities.py` and `tests/features_surface.py` (`../slices.py`). The full scripts are the gate.

- de `windows_invalid_hour` `{token}` -> `{tokens}`: `KILLED de_placeholder_renamed` on "de.json: every text names the same {placeholders} as strings.json (a renamed or dropped one renders raw or emp..."
- en "Temperature settings" -> "Temperature Settings": `KILLED en_title_restored` on "en: every title is sentence case (D4-s3-06) 1: ['config.step.temperature.title: Temperature Settings']..."
- sv "Termisk modell & optimering" -> "Termisk Modell & optimering": `KILLED sv_title_restored` on "sv: every title is sentence case (D4-s3-06) 1: ['config.step.thermal.title: Termisk Modell & optimering']..."
- de „Untergeschoss (modelliert)“ -> straight quotes: `KILLED de_straight_quote` on "de: every quotation uses the language's one quote style (D4-s3-07) 1: ['de.json:issues.lower_floor_modelled.de..."
- en `windows_invalid_time` quotes -> “…”: `KILLED en_typographic_quote` on "en: every quotation uses the language's one quote style (D4-s3-07) 1: ['en.json:exceptions.windows_invalid_tim..."
- de „Untergeschoss (modelliert)“ -> „Lower floor (modelled)“: `KILLED de_english_label_back` on "de.json quotes no English label in place of its own (D6-s6-01) 1: ['issues.lower_floor_modelled.description: L..."
- `description_placeholders={"tibber_info": ...}` back on the user step: `KILLED tibber_info_readded` on "every literal description placeholder config_flow passes is shown by its step's text 2 read; unrendered: ['use..."
- card en `reasons.dhw_window` -> "Hot water needed now": `KILLED card_dhw_window_label_now` on "no card dhw_preheat label claims a price and no dhw_window label claims the present, in any language claiming:..."
- card de `reasons.dhw_preheat` -> "Speicher laden, solange Strom günstig ist": `KILLED card_dhw_preheat_label_cheap` on "no card dhw_preheat label claims a price and no dhw_window label claims the present, in any language claiming:..."
- sv hysteresis help -> the replaced "kan redan pågå" sentence: `KILLED hysteresis_may_run` on "no hysteresis help says a first-step charge only may be running ['sv.json']..."
- `drop_unstartable` keeps a first-step run with none under way: `KILLED drop_keeps_none_running` on "a first-step charge under way is kept on a tank above its start temperature, and dropped when none is under wa..."
- `reason="slots_not_a_list"` -> `"slots_not_list"`: `KILLED manual_plan_reason_unkeyed` on "every window and manual-plan refusal names a reason each catalogue words with exactly the values the raise pas..."
- `expiry_not_future` raise passes an extra `now=`: `KILLED manual_plan_placeholder_extra` on "every window and manual-plan refusal names a reason each catalogue words with exactly the values the raise pas..."
- `reason="empty_range"` -> `"same_time"`: `KILLED window_reason_unkeyed` on "every window and manual-plan refusal names a reason each catalogue words with exactly the values the raise pas..."
- manual-plan refusal placeholders `{**err.placeholders, "error": str(err)}`: `KILLED str_err_spliced` on "no translated error fills a placeholder from an exception's text (#3798) {'services.py': [1287]}..."
- window refusal fallback -> `"Invalid hot water windows: ..."`: `KILLED windows_fallback_old_text` on "every raise that passes a translation key falls back to English its catalogue message states (anchor: at least..."
- diagnose button fallback regains `: {err}`: `KILLED diagnose_fallback_err_back` on "every raise that passes a translation key falls back to English its catalogue message states (anchor: at least..."
- strings.json `simulate_plan_failed` regains ": {error}": `KILLED error_slot_back` on "de.json: every text names the same {placeholders} as strings.json (a renamed or dropped one renders raw or emp..."
- `tibber_fetch_failed` raised without `error=` (the exemption no longer matches the coordinator): `KILLED cause_kept_widened` on "no exception message keeps an {error} slot for English text but the coordinator's three update-cycle causes (#..."
- `WOOD_FUEL_NOT_READY` -> `"wood_not_ready"`: `KILLED wood_key_dropped` on "each wood refusal the what-if answers with is a simulate_plan key of its own ('invalid_wood_slots', 'wood_not_..."
- `_absent_keys` treats every glob as present: `KILLED` on "a raised f-string key is present only when the catalogue has a key it matches..."
- `_key_shapes` reads an f-string as its literal prefix: `KILLED` on "strings.json has an exceptions entry for every raised key" (and en/de/sv, and the census's clean-module null control)

The card's clock-skew allowance (carry 3b245251): `APPLY_CLOCK_SKEW_MS = 2 * PLAN_STEP_MS` -> `node tests/card.mjs` (after `tests/plan_view.py`) reads `FAIL  a run starting two steps before the window is sent (#3636)`. The unmutated card passes `ALL CARD CHECKS PASSED`, so the carry is done on main by 1dba0f90a2 and this PR adds nothing for it.

## Null control

- `slices.py` on the unmutated head reads `fails 0`, and the driver prints `NULL: True` after the last mutant.
- Each rule has its planted control in the test itself:
  - a renamed de placeholder is drift;
  - a quoted „Restore learned snapshot“ is an English label;
  - "Temperature Settings" is title case and "Heat Pump Optimizer setup (DHW, Nord Pool)" is not;
  - `<span class="cheaper">` is markup, not a quote;
  - `user.tibber_info` is unrendered;
  - the card's replaced labels and the three replaced hysteresis sentences are read as claims;
  - `str(err)` and a bare `err` are exception reads and `err.placeholders` is not;
  - an unkeyed reason and an extra placeholder are unworded;
  - `f"nowhere_{reason}"` names no key.
- The finder harnesses' own perturbations move: `exc_translations.py --perturb` reads bad=2 at both ends (0 unperturbed).

## Figures

Each command was run at the merge base (`basewt`) and at this head with the head's copy of the harness. Counts are contention-immune.
- D6-s6-01, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D6/s6/ledger.py`: `false_plus_stale` 13 -> 0 (`true` 1119 -> 1135; at `bed802ccc5`, merge base `3f27f27d60`, `RESULT true=1135`, `false=0`, `stale=0`; corrected from 1132, which review b8ea3ca6 found wrong).
- D4-s3-06/07, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D4/s3/m3_text.py`:
  - `en_title_case_titles` 6 -> 0, `sv_title_case_titles` 3 -> 0;
  - `de_straight_spans` 31 -> 2, `en_typographic_spans` 8 -> 0, `sv_typographic_spans` 6 -> 0;
  - `mixed_languages` 3 -> 1, `en_degree_without_sign` 2 -> 0.
  The residual 2 are `class=\"cheaper\"`/`class=\"dearer\"` attributes in two de card strings, which are HTML, not copy (the finder's own `de_quotes` perturbation also leaves 2).
- D4-s2-51, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D4/leads/dead_placeholder.py`: `unrendered` 3 -> 0.
- D10-s2-03, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D10/s2/exc_translations.py`: `bad` 0 -> 0 (`sites` 44 -> 39). Unported, the harness reads 4 at this head, all "non-literal key" on the reason-built keys. The port reads them, and the features_surface census pins each key's placeholders.
- D4-s2-02, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D4/s2/services_icons.py`: `exception_strings_missing` 0 -> 0, `exception_placeholders_unsupplied` 0 -> 0.

### D12 combination matrix

The axes this diff's behaviour reaches are the D12 ones a refusal or a label branches on: hot water (DHW windows stored, set by the call, or none; a charge under way or not), secondary heat (wood slots with wood fuel configured or not), and the quiet windows (silent, off). Every row is driven at this head; the command is `PYTHONPATH=tests/hastub python3 <script>`.

| row | behaviour | test |
|---|---|---|
| no hot-water window stored, off window over a silent window | `quiet_windows_overlap_silent`, `{day}` = "Tu" | features_surface.py, silent-kind check |
| hot-water window set by the call, off window over it | `quiet_windows_overlap_hot_water`, `{day}` = "We" | features_surface.py; features.py's driven overlap check |
| hot-water spec malformed, each of the 6 rules | `windows_<reason>`, `{token}` = the broken part | features_surface.py, 6 checks |
| quiet spec malformed, through each of apply_schedule, set_thermal_parameters, simulate_plan | `windows_invalid_hour`, `{token}` = "25" | features_surface.py; features.py |
| hot-water spec malformed in a what-if (judged by the coordinator) | `windows_invalid_hour`, `{token}` = "25" | features_surface.py |
| wood slots, no wood fuel configured | `simulate_plan_wood_fuel_not_ready` | features_surface.py, through the service after a real solve |
| wood slots of 0 l | `simulate_plan_invalid_wood_slots` | features_surface.py; features.py `_g9_zero` (wood configured, coordinator) |
| wood configured, valid slots | the what-if prices wood, no refusal | features.py `_g9` checks (unchanged) |
| no wood slots in the what-if | no wood key; other refusals keep their own keys | features_surface.py window checks |
| a hot-water charge under way at the first step, and none | kept, and judged against the start temperature; the hysteresis help says so | entities.py R11-PRODUCT-TEXT-PINS (`drop_unstartable`) |
| card hot-water reason labels, en/sv/de | say what `classify_dhw_steps` decides | entities.py; card.mjs |
| a manual plan breaking each of its 7 rules (control surface: the plan the user arranges) | `manual_plan_<reason>`, filled with the call's own slot, value, times, expiry or window hours | features_surface.py, 7 driven rows (the list rule is refused by the service schema first) |
| a what-if on a planned install with no prices | `simulate_plan_no_prices`, `{entry_ids}` | features_surface.py; features.py |
| the diagnose worker down, action and button | `diagnose_interval_failed`, no worker text | features_surface.py; features_actuation.py |

Not reached: buffer, mixing valve, emitters, zones, cooling and the control surface. The diff changes no branch on them; the two-zone and one-zone field refusals are unchanged keys and their features.py checks stand. Null control: installs not setting these keys keep their goldens byte-identical; `git diff 7eec6bb935...HEAD -- tests/golden/` is empty (command: `[ -z "$(git diff 7eec6bb935...HEAD -- tests/golden/)" ]`, exit 0; it would print the moved fixtures otherwise).

## Unpinned sites

This delta (`dcbc73664e..bed802ccc5`) adds no production line, so it adds no site. At `906ea2f3c4`, CI's `tests / mutation` drew 4 already-pinned sites and killed all 4 (review f1576f0f, `evidence/mutation-lane-tail.txt`). This delta adds no production line, so it adds no site; the line reverts of every edited production line are measured in `## Mutation proof`. The record below is of `d9e068d217`.

At `d9e068d217` none of these was driven: `mutation-pins` refused on `tests/entities.py`'s red baseline (`## Red checks`, `tests / mutation`). The dispositions below stand as expectations until that run at this head.

`tools/pr/ci_predict.py` names 13 sites the diff adds without a ledger pin. Twelve are unchanged lines whose function was renamed or moved, or whose site hash shifted. This PR deletes their 13 stale pins under `tests/mutation_ledger/killed_by/`. Each was killed before as named, and `mutation-autofix` pins it afresh. The thirteenth is a new line. None was driven locally: `tests/features.py` alone outran a 3600 s timeout at load 30-48.
- `custom_components/heatpump_optimizer/coordinator.py:10969 RETURN_DEL` (`async_simulate`, `return {"error": str(err), "rate_limited": False}`): was `54d1fe9f~2`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:151 GUARD_OFF` (`format_day_selector`, was `_format_day_selector`, `if len(days) == 7:`): was `557d90ae`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:154 GUARD_OFF` (`if ordered == [0, 1, 2, 3, 4]:`): was `709e45f5`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:156 GUARD_OFF` (`if ordered == [5, 6]:`): was `7671c457`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:166 BOOLOP` (`if run is not None and len(ordered) >= 3:`): was `b6c11da7`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:166 CMP_BOUND` (same line): was `b6c11da7`, killed by `tests/guard_pins.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:166 GUARD_OFF` (same line): was `b6c11da7`, killed by `tests/guard_pins.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:168 RETURN_DEL` (the `",".join(...)` return): was `b73eba62`, killed by `tests/guard_pins.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/quiet_windows.py:685 GUARD_OFF` (`overlap_problem`, `if _overlaps(window, other):`): was `8a6c7642` and `8a6c7642~2`, killed by `tests/features.py` and `tests/manual_plan.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/services.py:464 GUARD_OFF` (`_simulate_refused`, which took the line out of `handle_simulate_plan`, `if error.startswith("invalid_windows:"):`): was `a3984df5`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/services.py:469 GUARD_OFF` (`if error == "no_plan":`): was `d91a14d4`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/services.py:478 GUARD_OFF` (`if error == "no_prices":`): was `c59ef218`, killed by `tests/features.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/quiet_windows.py:647 RETURN_DEL` (new, `Overlap.__str__`): unmeasured. A deleted return makes `__str__` return None, so `str(overlap)` raises a TypeError in `tests/features.py`'s driven overlap check (`"05:00" in str(overlap)`). The kill is expected but not measured; `mutation-autofix` pins it if it is killed, and otherwise lists it as a survivor.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 53ff7caacbe4b5e1806c0df61f4209735a83f596` at fc0684e9f5 reads `Architecture score: dS +0.0000 NULL`. At dde4304df7 it read +0.0006 (`coord_footprint` 2476 -> 2475); putting the coordinator's three keys back to the base returned that line.

## Red checks

Reds at `07ee7319e8` (the head before this merge), read from its `check-runs` (`gh api repos/tvofi/heatpump_optimizer/commits/07ee7319e8a9ce93e73f822f736c819e88095e99/check-runs`). `python3 tools/audit/seat/merge_train.py owed-reds` prints `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`; neither red below is in that set, and every one of those five is green at this head in CI run 47728498566.
- `gate` (job 146336921415, the `CI edit` run 47728498869): `FAIL run(s) [47728498566] at this head are still being judged; their gate decides`. It ran at 01:41 UTC while the `CI code` run 47728498566 was in flight; that run's own `gate` (job 146382744994) concluded `success` at 03:51 UTC. A race between the two runs, not caused by this diff; no code change. Its failed jobs were re-run (`rerun-failed-jobs` on run 47728498869; queued, job 146423472560, at the handoff); the new head `cc64126855` draws its own runs. No cheaper detector exists: the refusal is the gate waiting for the run it defers to.
- `tests / nightly-status` (job 146378372200): `NIGHTLY FAILED: slow failed 1 night ago`, scheduled Nightly run 47590023953 on `main` at `3f27f27`; the in-flight scheduled Nightly 47725304194 on `main` at `a470a20d6e` has its `slow` job failed as well. Main-owned: it grades `main`, not this diff; the orchestrator owns the `slow` lane. The job was re-run (job 146423487139, queued at the handoff); it reads the last concluded Nightly on `main`, so it stays red until that lane is fixed on `main`.

The record of the earlier heads follows unchanged.

- `tests / fast (3.14, 2/4)` (job 146268091665, CI run 47706497068), red at `414e39f278`, and `gate` with it: `1 of 2925 ENTITY CHECKS FAILED`, `FAIL sv: every quotation uses the language's one quote style (D4-s3-07)` on the flow_meter_entity text. Fixed in `f18a66a35e` (`## Head`). Failing test first, `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/entities.py --sample`: at `414e39f278` it prints that FAIL line; at `f18a66a35e` it prints `ok   sv: every quotation uses the language's one quote style (D4-s3-07)`. Totals: `1 of 2925 ENTITY CHECKS FAILED` at `414e39f278`, `ALL 2925 ENTITY CHECKS PASSED` at `f18a66a35e`. Also at `f18a66a35e`: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` on this body: rc=0, `CI PREDICT: no closures, fast, governance or instrument red predicted`, `PR-BODY: 0 error(s)`. Root-cause trigger: the cheaper detector is a merge-main re-run of `tests/entities.py`, which only CI performs on a bot merge; the cheapest detector that saw the meeting of #4108's text and this PR's rule is the gate that caught it, so no countermeasure is built.
- `tests / nightly-status`: reads main's nightly status; not in `merge_train.py owed-reds` and main-owned, so not this PR's to repair.

- Local only, unconfirmed; CI decides: the local `tests/entities.py` run at `5ec7d05c92` logged one FAIL, `a3:roster` ("1 registered, 84 in the committed collect() roster"), before it was stopped. This delta changes no entity registration, and the cause is not established.

Since the last handoff (`git rev-list` over this branch's commits, each one's `check-runs` read; `policy_lint.mjs --pr-body`'s red history lists the same names):
- `tests / closures`, red at `49869ffbbb` (the merge of `565149cf7c`): `UNDER-SCOPED: tests/features_actuation.py really reads 13 file(s) the committed closure does not list`. The commit `565149cf7c` added a driven button check to `tests/features_actuation.py`, widening what it imports, and its seat ran prepr with `PREPR_SKIP_CLOSURES=1` (owner ruling: prepr runs scoped; closures-autofix repairs this red), so the closure was not re-derived locally. `closures-autofix` re-recorded it in `803b7b558d` (`ci: re-record closures`), where `tests / closures` is green, as at `3015b840ef`. The cheaper detector exists: prepr's closures step, which the owner ruling turns off in favour of the autofix (`ci-autofix.md`); no new countermeasure. This delta imports only modules already in `tests/features_surface.py`'s committed closure (`const.py`, `manual_plan.py`, read from `tests/closures.json`), and prepr's `ci predict` step at `35d743ccd5` reads "no closures, fast, governance or instrument red predicted against 3f27f27d600a".
- `governance / instrument-self-tests`, red at `dcbc73664e` (the bot's merge of main), in the `body_push.sh` and trace-record self-tests: not in `merge_train.py owed-reds`, and this diff touches no path under `tools/` or `.github/` (`git diff --name-only 3f27f27d60...HEAD | grep -c '^tools/\|^\.github/'` prints 0), so no step the diff's scope selects is red.
- Local runs at `35d743ccd5`: `python3 tests/closure.py select --diff dcbc73664e` reads `MODE: SCOPED -- 4 script(s) run, 36 scoped out` (with the body file moved out of the tree), naming `tests/doc_claims.py` (`ALL 450 checks PASSED`, at `79f51041e9`; this delta's later commit touches only `tests/features_surface.py`), `tests/entities.py` (`ALL 2923 ENTITY CHECKS PASSED`; at `79f51041e9` it read `2 of 2923 ENTITY CHECKS FAILED`, both the freeze refusal `## Mutation proof` names), `tests/features_surface.py` (`ALL 533 FEATURE CHECKS (surface) PASSED`) and `tests/structure.py` (`STRUCTURE RATCHET PASSED`); also `tests/manual_plan.py` (`ALL 132 manual plan checks PASSED`) and `tests/features_actuation.py` (`ALL 106 FEATURE CHECKS (ACTUATION SEAM) PASSED`) at `bed802ccc5`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at `35d743ccd5`: rc=0.

At `906ea2f3c4`, the head this delta builds on, the reviewer's classify read `GREEN 906ea2f3c48e77e3ce27dc8b7e92282b531a9695 pending: none red: none` (review f1576f0f, `evidence/classify-2.txt`), so no red in `merge_train.py owed-reds` is owed an answer. The record below is of `d9e068d217`, an earlier head, and is kept as it was.


The required checks red at `d9e068d217`, each with its cause and where it is answered. `gate` aggregates them.
- `tests / fast (3.14, 1/4)`: `tests/entities.py` stopped at import with `OSError: [Errno 7] Argument list too long: 'node'`. `_pt_card_tables`, added by this PR, passed the card's `STRINGS` table to `node -e` as one argument of 159616 bytes. Linux caps one argument at 131072 bytes (`MAX_ARG_STRLEN`). macOS has no per-argument cap, so the local runs on macOS could not see it. Fixed in `a73b9ffda9`: the script goes to `node -` on stdin. Evidence: at this head, `PYTHONPATH=tests/hastub python3 tests/entities.py` reads 2921 of 2922 checks ok (the run took 3000 s at load 26-54); the one FAIL is the late-writing-descendant timing check, the load-sensitive check noted below, which reads nothing this diff touches, and every R11-SEAM-product-text rule reads ok. Run as `node -e` and as `node -` on stdin, the table parses to equal JSON (3 languages: de, en, sv). The cheaper detector is a Linux run of the script before the handoff, and no seat on macOS has one. A static check that refuses a file-sized `-e` argument would be a tooling change, which the freeze leaves to the round-end proposal triage.
- `tests / coverage-ratchet`: `config_flow.py` 99.90 % against its 100 % record, and `__init__.py` 90.91 % and `climate.py` 93.84 % under the 95 % floor. The `tests / coverage` job ran `tests/entities.py exit=1 wall=59s`, so every check after its import-time crash went unrun, and the lines only those checks reach went uncovered. This PR deletes three lines from `config_flow.py` and adds none to the other two modules, so it can lower no line's coverage there. No repair beyond the one above; CI re-measures it at this head.
- `tests / mutation`: `MUTATION TABLE REFUSED`, 12 added unpinned sites (`## Unpinned sites`). The three `mutation-pins` shards drove nothing: each read "the baseline is already red in tests/entities.py, so no mutant's verdict means anything", with the same `OSError`. `mutation-autofix` then read `skip-not-allowed`, the loop guard on a `ci: pin killed mutants` head. With `tests/entities.py` repaired, the shards drive these sites at this head and `mutation-autofix` pins each kill (`ci-autofix.md`). Unmeasured until that run; a site it does not kill is named as a survivor and owed by this group.
- `tests / briefs`: `dev/programme/carries/carry-1645.json` carry 0: "tests/doc_claims.py:479: 'check_simulate_plan_fields' not found near tests/doc_claims.py:479; found at 2 places". This PR's `import fnmatch` moved `tests/doc_claims.py` down one line. The carry's two pins now read `:480` and `:571`, the same offsets from `check_initial_setup_menu` and `check_simulate_plan_fields` as at the merge base. Evidence: `node tools/policy/brief_lint.mjs dev/programme/carries/carry-1645.json` reads `TOTAL: 0 error(s)` at this head. With the old file at this head it reads `TOTAL: 1 error(s)`, the CI line. The cheaper detector is that same command, which `prepr.sh` step 3f runs only when a pinned path changed, and `tests/doc_claims.py` is not one.
- `pr-contract / pr-contract`: the body did not name the four reds above. This section names them.

Local runs from the previous handoff, at `9600de31dc` and before:
- At `9600de31dc`, these passed: features_freeze (HOLDS), the structure ratchet, features_surface 511, doc_claims 450, worker_deadlines, manual_plan 132, guard_pins 444, config_flow_steps 765 and card.mjs.
- `tests/features.py` ran 5508 checks at load 30-48 with no FAIL, then hit the local 3600 s timeout. It passed all 6461 at f831daf89a, before the merge.
- At 9fca1d6546, features_actuation 101, features_plan 107, debug_collect 194, validate and md_tables passed.
- The two `tests/entities.py` timing checks ("a measured script's late-writing descendant is waited for, not recorded as nodata" and its retry twin) failed once at load 60-135, and they read nothing this diff touches.
- The local prepr refused on pinned graders for `release.yml`. The merge base's prepr reader causes that refusal, and main has since fixed it.
- This diff deletes 13 stale `tests/mutation_ledger/killed_by` pins (`## Unpinned sites`).
- One prepr run at `9600de31dc` predicted a `governance / wave-script` red. Its only line was the agreement lane's first-step output ("25 covered ..., 0 missing"), and the lane printed no `RESULT` line. Run again at `9600de31dc` against 37086c73d8, `tools/pr/ci_predict.py --base origin/main` predicts no red. The lane itself (`tools/policy/agreement_py.py`, then `tools/policy/agreement.mjs --py-json`) ends `RESULT divergent=0 unregistered=0 dead=0 refused=0` and `AGREEMENT ok`.

## Forward-carry

- `system_identification_not_armed` still fills `{reason}` from `sysid.arm_refusal`'s English text (a fifth splice, outside the eight sites carry e1337980 named). Carry: R11-CLOSEOUT-CLEANUP
- The coordinator's `update_failed`, `tibber_auth_failed` and `tibber_fetch_failed` still put an English cause (`str(err)`, Tibber's reason) into sv and de messages. Removing it contradicts the `tests/features.py` pin "a core step raising becomes UpdateFailed, in the entity layer's own language", which wants the cause in front of the user. Choosing between the two needs a decision this PR cannot take. Carry: R11-CLOSEOUT-CLEANUP
- R11-OWNER-LANGUAGES: a new language cannot ship without its own quote-style rule. `tests/entities.py` requires `set(_PT_STYLE_BAD) == set(SHIPPED_LANGS)`, and its English-label and sentence-case rules take a language-keyed table. Carry: R11-OWNER-LANGUAGES
- Carry 4 (0240ce36): the buffer node is still named a tank where `is_store` is false, in `render_text_summary`'s tank line (topology.py), the card's `places.buffer_tank` label and the buffer-temperature slot label. Not done here: this head is under review for the mutation block alone, and the card's buffer label is the file R11-D12-card-buffer-label has in flight under the same `buffer.is_store` rule, so a second edit of it here would collide with that group's diff. Carry: R11-CLOSEOUT-CLEANUP

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



