Closes #4459, closes #4460, closes #4461, closes #4428.

Round 12 Wave 1 group `R12-SEAM-blueprints` (`ADR-R12-011`, starting `#4459` from READY prework `prework/r12/4459` without `PREWORK.md`). All four findings reproduced at base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:

- **#4459 (`D17-k3-9`)**: `blueprints/automation/notify_on_manual_plan.yaml` and the matching `docs/automations.md` example gain a second condition requiring either no previous state or a changed `manual_override.expires_at`. Safety-released slot updates (`coordinator._record_manual_release`) still update `released_space` without firing repeated notifications; a replacing override with a new expiry notifies again.
- **#4460 (`D17-k3-10`)**: `blueprints/automation/notifications.yaml` Monthly receipt guards the wood-not-counted sentence on `data.saving_includes_wood and data.saving_wood_cost == 'not_counted'` instead of `data.saving_sek is not none and data.saving_includes_wood` (which was unreachable because `ledger.py` nulls `saving_sek` on the same unpriced flag that sets `saving_wood_cost = 'not_counted'`). The updated source pin and Jinja2 render check live in `tests/entities.py`.
- **#4461 (`D17-k3-11`)**: `blueprints/automation/notifications.yaml` Input gone stale branches on `age is none` (future sensor stamp from `inputs.py` fail-closed check) to render `"reports a time ahead of the clock"` instead of piping `None` into `round(0)`, and uses `age | round(0, default='?')` on the elapsed branch so non-numeric inputs do not raise.
- **#4428 (`D4-k2-C4`)**: `headroom_sensor` (`charge_ev_from_grid_headroom.yaml`), `price_sensor` (`economy_mode_on_price_peak.yaml`), `plan_sensor` (`notify_on_manual_plan.yaml`), and `wood_sensor` (`notify_wood_cheaper_window.yaml`) wrap their entity selector in Home Assistant's non-deprecated `filter:` mapping with `integration: heatpump_optimizer` and the existing `domain`.

Alternatives not taken:
- For `#4459`: requiring `from_state.attributes.get('manual_override') is none` would drop notifications when a new override replaces an active one; publishing absolute timestamps for released slots would still change the attribute as slots release and would move goldens; adding a separate `expires_at`-only sensor attribute expands production surface for what one template condition expresses.
- For `#4460`: guarding on `data.saving_includes_wood` alone would emit the not-counted sentence on a priced wood month whose `saving_sek` is null (`old_basis` or `below_meter_floor`) or on an entry with no savings row.
- For `#4461`: using `round(0, default='?')` alone would report `"has not updated for ? min"` for a future timestamp rather than stating the stamp is ahead of the clock.
- For `#4428`: top-level `integration:`/`domain:` keys on the `entity` selector are deprecated in Home Assistant in favor of `filter:`.

Keying `#4459` on `expires_at` sends one notification when two replacing overrides share an identical `expires_at`, since the rendered message is identical.

No production Python files were edited (`custom_components/` is untouched), so `tests/structure.py` budgets, goldens, `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` are unchanged. `tests/closures.json` records the two new data reads (`blueprints/automation/notify_on_manual_plan.yaml` and `docs/automations.md`) in `tests/manual_plan.py`'s closure via `./tests/derive_closures.sh --single tests/manual_plan.py`.

## Head

`43b2927bd2d6e715a05211fda53596559c99c8cf` is the measured code head. It adds one commit to `b49ec7e46e57ee66934f531773fc1bb387e54b25`: one line of `tests/entities.py`, so the `#4428` selector census iterates `integration.PLATFORM_LIST` instead of `const.PLATFORMS`. Measured at 2026-12-23T02:34Z with `origin/main` at `c2f41ca8ac`. The figures below this section that name another head were taken at that head and were not re-taken, except those under `## Red checks`.

`b49ec7e46e57ee66934f531773fc1bb387e54b25` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4847.md`. The authored code head is `6826d78110c81f7308c605da6511089b8976361c`.

`fc4752cdfc4dec577ec1131d70ac08d92ae05689` merges origin/main `7aaeca63f4` into the authored code head `6826d78110c81f7308c605da6511089b8976361c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`6826d78110c81f7308c605da6511089b8976361c`

Measured against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` at `2026-12-21T18:24:13Z`. Commits: `b3be224bf2` (failing tests first), `95a38c2baf` (fixes), `b5f7ff328c` (split one receipt comment sentence under the 40-word comment ratchet), `6826d78110` (`tests/closures.json` entry for `tests/manual_plan.py`).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --list --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --cmd true` exited 0 with empty output (the production diff is YAML and Markdown), so every mutant is hand-owed.

Against `tests/manual_plan.py` (`#4459`, run in full on a detached worktree at `6826d78110`):
- M1 (`notify_on_manual_plan.yaml` condition reverted, `docs/automations.md` kept): jinja2 `rc=1 | 2 of 162 manual plan checks FAILED`; no jinja2 `rc=1 | 1 of 161 manual plan checks FAILED`.
- M2 (both `notify_on_manual_plan.yaml` and `docs/automations.md` conditions reverted): jinja2 `rc=1 | 1 of 162 manual plan checks FAILED`; no jinja2 `rc=0 | ALL 161 manual plan checks PASSED` (disclosed under `## Unpinned sites`).
- M3 (`docs/automations.md` condition reverted only): no jinja2 `rc=1 | 1 of 161 manual plan checks FAILED`.
- M4 (`!=` changed to `==` in `notify_on_manual_plan.yaml`): jinja2 `rc=1 | 2 of 162 manual plan checks FAILED`; no jinja2 `rc=1 | 1 of 161 manual plan checks FAILED`.

Against the exact blueprint check block extracted from `tests/entities.py` (`#4460`, `#4461`, `#4428`; full `tests/entities.py` hit the 600 s shell timeout under shared load, though all six checks also printed `ok` inside the full run):
- Unmutated head: jinja2 `rc=0 | ALL 6 entities blueprint slice checks PASSED`; no jinja2 `rc=0 | ALL 4 entities blueprint slice checks PASSED`.
- M5 (`#4460` reverted to `elif data.saving_sek is not none and data.saving_includes_wood`): jinja2 `rc=1 | 2 of 6 entities blueprint slice checks FAILED`; no jinja2 `rc=1 | 1 of 4 entities blueprint slice checks FAILED`.
- M6 (`#4460` weakened to `elif data.saving_includes_wood`): jinja2 `rc=1 | 2 of 6 entities blueprint slice checks FAILED`; no jinja2 `rc=1 | 1 of 4 entities blueprint slice checks FAILED`.
- M7 (`#4461` reverted to bare `data.age_minutes | round(0)`): jinja2 `rc=1 | 2 of 6 entities blueprint slice checks FAILED`; no jinja2 `rc=1 | 1 of 4 entities blueprint slice checks FAILED`.
- M8 (`#4461` dropped `, default='?'`): jinja2 `rc=1 | 2 of 6 entities blueprint slice checks FAILED`; no jinja2 `rc=1 | 1 of 4 entities blueprint slice checks FAILED`.
- M9 (`#4461` flipped `if age is none` to `if age is not none`): jinja2 `rc=1 | 2 of 6 entities blueprint slice checks FAILED`.
- M10 (`#4428` dropped `integration: heatpump_optimizer` from `charge_ev_from_grid_headroom.yaml`): `rc=1 | 1 of 4 entities blueprint slice checks FAILED` (`unfiltered=['charge_ev_from_grid_headroom.yaml:headroom_sensor']`).
- M11 (`#4428` dropped `integration: heatpump_optimizer` from `economy_mode_on_price_peak.yaml`): `rc=1 | 1 of 4 entities blueprint slice checks FAILED` (`unfiltered=['economy_mode_on_price_peak.yaml:price_sensor']`).
- M12 (`#4428` dropped `integration: heatpump_optimizer` from `notify_on_manual_plan.yaml`): `rc=1 | 1 of 4 entities blueprint slice checks FAILED` (`unfiltered=['notify_on_manual_plan.yaml:plan_sensor']`).
- M13 (`#4428` dropped `integration: heatpump_optimizer` from `notify_wood_cheaper_window.yaml`): `rc=1 | 1 of 4 entities blueprint slice checks FAILED` (`unfiltered=['notify_wood_cheaper_window.yaml:wood_sensor']`).

## Unpinned sites

CI's fast lane installs no `jinja2` (`tests/requirements-ci.txt`), matching `tests/wood_advisor.py`. Without `jinja2`, `M2` (reverting both `notify_on_manual_plan.yaml` and `docs/automations.md` conditions together) passes `tests/manual_plan.py` (`ALL 161 manual plan checks PASSED`). With `jinja2`, `M2` is killed (`1 of 162 manual plan checks FAILED`). Adding `jinja2` to CI's requirements is outside this seam.

## Null control

- `#4459` mild house (`released_space` `[0, 0, 0, 0, 0, 0, 0, 0]`): `bp_manualspam.py` reports `notifications_mild=1` at both base and head.
- `#4460` priced wood house (`estimated_note=1` at both base and head) and no-wood house (`nowood_any_wood_note=0` at both base and head). In `tests/entities.py`, a priced wood event with `saving_sek=None` and an unpriced event with `saving_wood_cost` omitted both render neither wood sentence.
- `#4461` sensor 8 h old over the 360-min limit: `events_old=1`, `rendered_old=1` at both base and head (`The indoor_temp_entity input has not updated for 480 min (limit 360 min).`).
- `#4428` foreign-domain inputs (`charge_ev_from_grid_headroom.yaml:charger_switch`, `notifications.yaml:notify_entity`, `notify_wood_cheaper_window.yaml:notify_device`) remain unfiltered and uncounted; `entity_default_unknown=0` and `entity_default_domain_mismatch=0` at both base and head.

## Figures

Failing tests first (at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` with test edits only):
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py` (with `jinja2` on `PYTHONPATH`): `1 of 162 manual plan checks FAILED` (`notified at transitions [0, 1, 2, 3] of 5`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` (with `jinja2` on `PYTHONPATH`): 5 blueprint `FAIL` lines (`#4460` source pin and render, `#4461` source pin and render on `None` and `'unknown'`, `#4428` 4 unfiltered selectors) before the 600 s cap.

Finder harnesses, base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` vs head `95a38c2baf` (identical production tree to `6826d78110`):
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/C/blueprints.py` (sha1 `f7c367bd1e22df14261eaa9cf528195814fac68a`, `refs/heads/r12pre/find/D4-k2`): `integration_entity_selectors_unfiltered=4` -> `0`; `integration_entities_registered=84`, `inputs_total=26`, `entity_default_unknown=0`, `entity_default_domain_mismatch=0` at both ends.
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_manualspam.py` (sha1 `a197937a49198f933a6936c710014c9c07ff0346`, `refs/heads/r12pre/find/D17-k3`): `notifications_cold=8`, `notifications_mild=1`, `solves=8` -> `notifications_cold=1`, `notifications_mild=1`, `solves=8`; `cold released_space count per solve: [76, 72, 72, 72, 72, 70, 68, 66]`.
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_stalenull.py` (sha1 `b906628bef8b5d2d32623b02eb48ed3be022b922`, `refs/heads/r12pre/find/D17-k3`): `events_old=1 rendered_old=1 events_ahead=1 rendered_ahead=0` -> `events_old=1 rendered_old=1 events_ahead=1 rendered_ahead=1` (ahead message: `The indoor_temp_entity input reports a time ahead of the clock (limit 360 min).`).
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_woodnote.py` (sha1 `17276c093f6e0024654d7111709b9906e6017e05`, `refs/heads/r12pre/find/D17-k3`): base `not_counted_note=0 estimated_note=1 nowood_any_wood_note=0`; head exits `AssertionError: guard text moved` at line 65 because the old buggy guard was removed. Companion `bp_woodnote_companion.py` (sha1 `907acbaf756570c7aff2e245fac9a8c73120110e`, identical except removing line 65): base `not_counted_note=0 estimated_note=1 nowood_any_wood_note=0` -> head `not_counted_note=1 estimated_note=1 nowood_any_wood_note=0` (`The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.`).
- `PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_refs.py` (sha1 `68f284da33cd12016aef492157edb963841b7c22`, `refs/heads/r12pre/find/D17-k3`): `references_checked=37 unresolved=0` -> `references_checked=33 unresolved=0` (4 selectors moved from top-level `domain:` to `filter: {integration, domain}`, which `bp_refs.py` line 218 does not descend into; `ev_on_off_on=1 economy_set_mode=1 wood_daily_sends=1 wood_replan_attribute_changes=11 wood_followups_sent=1 notify_events_render=1 quiet_hours=1` unchanged).

Seam enumeration:
- Attribute triggers (`grep -rn -B3 "^\s*attribute:" blueprints/; grep -n "attribute: " docs/*.md README.md`): `notify_on_manual_plan.yaml` (`manual_override`, closed here), `docs/automations.md` (`manual_override`, closed here), `notify_wood_cheaper_window.yaml` (`cheaper_windows`, already guarded and tested in `tests/wood_advisor.py`).
- Receipt wood guards (`grep -rn "saving_wood_cost\|saving_includes_wood\|saving_sek" blueprints/`): `notifications.yaml` lines 119, 120, 124 (stated-saving branches), line 126 (closed here).
- `round(` and `as_timestamp(` (`grep -rn "round(\|as_timestamp(" blueprints/`): `notifications.yaml` line 118 (`total_sek`, always `float` from `ledger.billed_total`), lines 120 and 122 (guarded by `is not none`), line 144 (`as_timestamp(data.at)` from schedule step time), lines 168 and 171 (`max_age_minutes`, non-None when `problem == 'stale'` in `inputs._age_gate`), line 170 (`age_minutes`, closed here), line 184 (`plan_stale` `age_minutes`, non-None because `coordinator._plan_is_stale` requires `age is not None`); `notify_wood_cheaper_window.yaml` lines 98-99, 103, 106, 134-138 (`windows`/`lighting_start`/`lighting_end` guarded by `or []` / `if t else ''` / `is not none`).
- Entity selectors (`grep -rn -B4 -A5 "entity:" blueprints/`): 4 integration-default selectors (`headroom_sensor`, `price_sensor`, `plan_sensor`, `wood_sensor`, all closed here), 2 foreign-domain entity selectors (`charger_switch`, `notify_entity`, intentionally unfiltered).

Domain enumeration (`#4461` `data.age_minutes`, size 4): `None` -> ahead-of-clock branch; `0.0` -> `0 min`; `480.0` -> `480 min`; `'unknown'` -> `? min` without raising.

Scoped gate (`python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.`):
- `tests/manual_plan.py`: `ALL 162 manual plan checks PASSED` (with `jinja2`), `ALL 161 manual plan checks PASSED` (without `jinja2`).
- `tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `tests/wood_advisor.py`: `ALL 39 wood-advisor checks PASSED` (with `jinja2`).
- `tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`.
- `tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`.
- `tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `tests/class_ratchet.py`: `classes=14 controls_run=11 void=2 failed=0`.
- `tests/layout.py`: `layout self-test: ok`.
- `tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`.
- `tests/closure.py check --partial`: `closure: committed closures cover every file this run touched`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)`.
- `node tools/policy/brief_lint.mjs`: exited 0.
- `git merge-tree --write-tree origin/main HEAD`: exited 0 (`55df47d80ae1b0a23eda43d7f42cdfb91c95b15b`).

## Red checks

- `tests / fast (3.14, 2/4)` at `b49ec7e46e57ee66934f531773fc1bb387e54b25` (job 158210730552): `tests/entities.py` raised `AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'` in this PR's new `#4428` census, and `gate` failed with it. Fixed at the head above.
  - Cause: the branch was cut from `8178ae9f`, where `const.PLATFORMS` existed. Main removed it in `0fb23b7499` (#4674). The merge `fc4752cdfc` had no textual conflict, so the new reader kept a name main no longer has. `integration.PLATFORM_LIST` is the list the integration forwards to Home Assistant and the one the file's other platform censuses iterate. Restoring the constant was not taken: `tests/entities.py` asserts it stays absent.
  - Cheaper detector: state (d), a precondition changed under a sound process. The cheapest detector found is `tests/entities.py` itself on the merged tree, which is the check that went red; no countermeasure is built here.
  - Mutation: with that one line reverted, the census's section and the sections it depends on exit 1 with the same `AttributeError`. With `integration: heatpump_optimizer` dropped from `charge_ev_from_grid_headroom.yaml` (M10), they exit 1 with `1 of 1213 ENTITY CHECKS FAILED`, naming `headroom_sensor`. Null control: unmutated, with `jinja2` installed, `ALL 1215 ENTITY CHECKS PASSED` (31 of 70 sections; the two extra checks are the `jinja2` render checks).
  - Re-run at the head above, all exit 0: `tests/entities.py` in full (`ALL 3256 ENTITY CHECKS PASSED`), `tests/case_select.py run tests/features.py --sample` (`ALL 6488 FEATURE CHECKS PASSED`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`, so the red in the next entry did not recur), and `class_ratchet.py`, `manual_plan.py`, `doc_claims.py`, `md_tables.mjs`, `plan_view.py`, `card.mjs`, `wood_advisor.py`, `layout.py`, `structure.py`, `closure.py selftest` and `env_drift.py --claims-only origin/main`. `prepr.sh` ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: `rc=0`.
  - The other shards of that run at `b49ec7e46e`: 1/4 and 4/4 passed. 3/4, `closures` and `coverage` were cancelled before they finished, so they have no verdict.
- `tests/harness_headers.py`: `1 of 112 HARNESS HEADER CHECKS FAILED` — `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (`cpu=258.8s against 240s (50% of its 480s bound)`) under shared host load average 5.13–6.44; this diff touches no harness or production Python file, and no cheaper detector exists for a CPU-bound timing threshold.
- `tests/entities.py` and `tests/features.py`: both hit the 600 s shell command timeout under shared host load. In `tests/entities.py`, all six blueprint checks printed `ok` before the timeout; in `tests/features.py`, the standalone UX-4 slice checks (`events/keys`, `inputs`) returned `True`. That entry describes `6826d78110`; the full re-run above supersedes it.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

