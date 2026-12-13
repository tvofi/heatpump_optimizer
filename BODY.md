R11-OUTSIDE-SETTINGS-FIND: an outside request by joonas141 on #4244 (comment 7650663069), built to the approved design `design.md` at 8896db90f2e5529c6dfee2e0fdf01a5baf0d0cc6 (`Design review: approve`, design-verdict/r11-outside-settings-find 70a1be71b276). Credit for the request: joonas141, #4244; the release note owes the same credit. R1, find any setting without knowing its page: a new first-menu page, **Find a setting**. R2, read every current setting as text and copy it: a new first-menu page, **All settings as text**. Writing settings back from text is not built (design decision 4).

What the diff does:
- `custom_components/heatpump_optimizer/settings_index.py` (new) owns the cross-page view of the options. `index` walks each page's own schema: `config_flow._page_schema`, handed in with `_OPTION_PAGES`. The module never imports `config_flow` at runtime; one `TYPE_CHECKING` import types the steps' flow. A page with no registry row renders only the after-save choice there, so it lists nothing. `index` returns one `Setting` per field the page shows for this install, with its translated page title, section name, label and description, and its value, redacted. `find_step` and `text_step` build the two flow steps, which `HeatPumpOptimizerOptionsFlow` holds as two attributes.
- Values: the stored value, else the default the page pre-fills, else empty. The design held a from-default flag beside each value. Nothing reads it, and its three `CONST_SWAP` mutants survived, so it is not built. A probe suggestion is never taken. Each value goes out through `diagnostics.redacted`, the download's three passes, now one module-level name that `async_get_config_entry_diagnostics` calls too. The private set holds the entry's data and options, the printed map itself, and the two `hass.config` coordinates.
- `translated_menu` and `load_translations` move from `config_flow.py` into the new module: one translation loader for both menus, the initial flow's two menus and the index. This is the structure payment the design names.
- Strings: two `init.menu_options` rows, two `options.step` entries and one `options.error` row, in `strings.json` and all six translations.
- Docs: `docs/configuration.md` gets a section per page, a first-menu table row per page, and the page counts; README, architecture and setup get the page count, and the architecture map and HA boundary get the module.

Departures from the approved design, raised here for the reviewer:
1. A find submit always shows a menu of the matching pages, a pick included, and the menu row opens the page. The design opened a single match directly. Direct opening needs the find step to call a step looked up by name (`getattr(flow, f"async_step_{step}")()`). `tools/audit/archscore/score.py --diff` read that as `dS +0.0000 WORSENS (inadmissible: reflective_writes 10->11; computed_attr_access 27->28)`. With the menu, the flow manager routes the row as it routes the two menus, and the score reads `NULL`. Cost: one more click when one page matches. Lost: `type(flow).__dict__[...]` and a hand-built step table. Both re-spell the same computed dispatch.
2. The pre-fill page's two registry rows (`modbus_prefill_prefix`, `prefill_offer`) are indexed. The design's list put the pre-fill among the pages that contribute nothing. Its first form renders `_page_schema("modbus_prefill")` beside the device pick (`_prefill_phase_one`), so the design's own rule ("listed if and only if the page shows it") lists them. The device pick is transient and not listed. The generic test subtracts exactly `config_flow._PREFILL_DEVICE` on that page.
3. `settings_index` imports `config_flow.HeatPumpOptimizerOptionsFlow` under `TYPE_CHECKING` to type the two steps' flow. The design said it never imports `config_flow`, and at runtime it does not. `tests/typing_ruler.py`'s pinned mypy census read 6 errors in the module with the flow untyped: 5 `no-any-return` and 1 `typeddict-item`. A `Protocol` for the flow cleared them but added 2 `name_kept_members` (`tests/structure.py`, at zero headroom). The type-only import reads 0 errors and moves no structure row.

D12 combination matrix (design section 5). Every row is driven in `tests/config_flow_steps.py`, under the sections marked `#4244`:
- Generic row, every install x every page: `options_settings_index_generic` drives each of the 22 registry pages on 30 installs. Those are the 5 `golden.coordinator_scenarios()` configs, the 22 installs of `tools/audit/enumerate.py d12-installs --installs` (E, F, F less each axis, E plus each axis, E at each control level), two-zone with the lower-floor sensor absent and mapped (orchestrator NOTE 3), and `bare_options`. On each, the page's index keys equal the keys the driven page renders, the text has one line per entry, the find options are the entries in order, and nothing raises.
- Layout, buffer, valve, combi, cooling, hot water on or off, wood, zones, indoor sensor, room list, control levels: each is an axis of those 22 installs, read by the generic row.
- `when` predicates: `options_settings_index_predicates` flips each of the 7 (`wood_furnace_on`, `_single_zone`, `_power_switch`, `_water_space_setpoint`, the mode-entity lambda, `_heat_curve_persistent`, `day_overrides_enabled`). Each predicate's rows are in the index, the text and the find options when it is true, and in none of them when it is false. The census asserts its own precondition: the union of the flipped predicates equals `{row.when for row in _OPTION_FIELDS}`.
- Each optional entity present / absent: `options_settings_index_optional_slots` covers all 55 keys of `HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS`, each stored as `None` and as `sensor.probe_<key>` on the base install. A slot its page shows is listed in the index and the text both ways: empty when absent, the entity id when mapped. A slot its page hides is listed neither way. `options_all_settings` adds a slot whose page shows a probe suggestion (`house_supply_temp_entity` behind a buffer probe); it reads empty.
- Solar point, stored or absent with home coordinates of 6+ characters and shorter: `options_settings_index_private`. The solar line reads `**REDACTED**` in each case. Neither coordinate is in the text or any find option label. A planted second line carrying the long latitude is redacted.
- Language: `options_settings_index_languages`. In en, da, de, fi, nb and sv, each label, page title and section is that catalogue's, and the new init row is in the menu. A missing leaf falls back to the key. A failed load still renders and is logged with its traceback (`options_settings_text_layout`). The new user-facing strings (two `init.menu_options` rows, two `options.step` entries, one `options.error` row) are in `strings.json` and all six files under `translations/`. `tests/entities.py`'s key-identity check across catalogues ran green in the Linux recording, and `tests/card.mjs`, which reads `init.menu_options` per language (verdict note N1), printed `ALL CARD CHECKS PASSED`.
- Text layout: `options_settings_text_layout` checks one heading per page, behind "Advanced settings" on the advanced menu, and one per section, in order. A non-ASCII value prints unescaped.
- No setup data: `bare_options` is one of the 28 installs.

## Head

`debc699f2678db4d67f4ff7e12dedccab468b6e0` merges `8171ebd364b0b1c768b5ffc31f57e002ec69531f` into the PR head `6062e934baa57d78db7480a0c6a7f3077feee268` (which carries the bot's `ci: merge main` and `ci: pin killed mutants`); origin/main `884ac91c80` was already in both sides (`git merge origin/main`: `Already up to date`). The two add/add pins `tests/mutation_ledger/killed_by/settings_index.py/_leaves.GUARD_OFF.51288d96.json` and `_raw.RETURN_DEL.12dd5666.json` take 8171ebd3's side (`failed=15`, `failed=3`, the run with more tests); the merge drivers resolved the rest. The re-pin, `python3 tests/mutation_table.py --pin-killed --base origin/main`, first refused the merged ledger on the bot's pin `index.RETURN_DEL.e4126ae4`, which names `settings_index.index`'s old return line that 8171ebd3 rewrote and re-pinned as `b6001f70`; with that orphan deleted it printed `PIN KILLED: nothing to pin` and `the ledger agrees with the deterministic inventory`, rc 0. At this head: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`; `GATE_SCOPE=auto ./tests/run.sh` printed `MODE: SCOPED -- 24 script(s) run, 17 scoped out.` and ran green apart from `tests/golden.py` under strict mode (`55 of 56 GOLDEN SCENARIOS CHANGED`, this host's BLAS: origin/main `884ac91c80` alone printed the same, rc 1), until the 30-minute task limit stopped it inside `tests/entities.py`; that script and the 11 others it had not reached, run alone, each exited 0 (`ALL 3076 ENTITY CHECKS PASSED`, `tests/config_flow_steps.py` `ALL 875 checks PASSED`); `tests/golden.py` in drift mode printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`; the vacuous probe printed `VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0`; scoped `prepr.sh` printed `CI PREDICT: no closures, fast, governance or instrument red predicted against 884ac91c80b4`, rc 0. Measured at that head, origin/main `884ac91c80`, 2026-12-13T02:00Z.

Earlier head: `8171ebd364b0b1c768b5ffc31f57e002ec69531f` merges origin/main twice into `67627f39e28f63a9a48129b33833ea90f2b48c8f`: first `ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3` (main at VERSION 10.4.3), hand-resolving `tests/golden/claimed_drift.txt` (this branch's `config_flow` claim kept under main's `claims-for: 10.4.3`; main's stamp had emptied the list), with `tests/structure_budgets.json` resolved by the ledger driver to main's baseline less this PR's delta (`class_excess_loc` -3, `module_excess_loc` -28); then `884ac91c80b41cb9b7d40d73830bf97e43f94684`, hand-resolving `docs/architecture.md` (the HA-importing module list keeps this branch's `settings_index` and main's `slab_keep`), and regenerates the D6 register row C35 (`dev/audit/rounds/round4/D6/claims.py`), whose ledger-merged copy omitted `settings_index`, which `tests/harness_headers.py` refused as uncommitted output. Measured at that head, origin/main `884ac91c80`, 2026-12-13.

Earlier head: `67627f39e28f63a9a48129b33833ea90f2b48c8f` repairs the first review's block (verdict/4256 at `2474c9dd`): `settings_index.index` reads each redacted value back by position, not by its key, and a check pins `_raw`'s empty-stored-value branch (`settings_index.py:113`). It also merges origin/main `cd983524fb` for a real conflict (below). Measured at that head, origin/main `cd983524fb`, 2026-12-12T22:16Z.

Review repair, what changed and why:
- The defect: `diagnostics.redacted`'s value pass, `_without_values`, rewrites mapping keys as well as values. `index` read each value back by its original key, `shown[i][s.key]`, and it read the list back by the payload key `["settings"]`. An entry name of 6 or more characters that is part of either key renamed it, and both pages raised `KeyError`. The payload-key seam is a second one, beyond the verdict's three names: entry name `settings` raised `KeyError('settings')` at `baf63fdd`.
- The fix: both reads are positional. `(shown,) = redacted(...).values()` takes the one top-level value, and the one value of each single-key line is paired with its `Setting` by order (`zip`). The redaction is unchanged: same passes, same private set, same payload.
- Alternatives and why each lost: (a) redact the values alone, without keys, then pair by index. The key pass (`TO_REDACT`) needs each value under its key to redact a token or a solar line whatever its content, so dropping keys weakens the redaction, which the brief forbids. (b) `next(iter(shown[i].values()))`, the reviewer's trial edit. It fixes the line reads but not the payload key, and it keeps an index loop. (c) `zip(..., strict=True)`. Redaction maps a list one to one (`_without_values` and `async_redact_data` both rebuild lists element by element), so the length check cannot fail, and its `strict=False` mutant survives. The body's earlier pass dropped `strict=True` for the same reason.
- The carry, implemented: a stored `""`, `[]` or `{}` reads the default the page pre-fills, as an unset key does. The check uses `peak_tariff_window_minutes`, one of 4 keys out of 217 where a stored empty value differs from what the page shows (on the others the page's default is the stored value itself). Kept, not deleted: whether a live install stores an empty value was not measured from this seat, and the branch, now pinned, is the page's own rule for one.
- The merge: `git merge-tree --write-tree origin/main HEAD`, with both merge drivers installed, refused `tests/golden/claimed_drift.txt` (`MERGE-CLAIM: refused ... both sides changed claims under different 'claims-for:' stamps`). Resolved by keeping this branch's `config_flow` claim under `claims-for: 10.4.2` (main's `VERSION`). Main's `R11-D12-curve-learner-surface` claim describes main's own diff. `tests/golden/config_flow.json` was re-recorded (`golden.py --record --only config_flow`, float-free) instead of taking the text merge: main removes `learning_features/curve_learning_enabled` where no curve sink exists, so the find page's option list loses that row too. A diff of the text merge against the record finds exactly that one value removed from that one option list. Main's new `when` predicate, `heat_curve.commanded`, joins `_PREDICATE_PAIRS` (`curve sink`), because the census refused it as unflipped (`unflipped 1 of 8`). Its off side sets both ECL110 topics to `""`, because a `None` topic parses to its default, a sink.

Earlier heads:

`baf63fdd72f97469e6109c52872f5d55dc10794a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4256.md`. The authored code head is `7beff1983c7c2d5feaabccd64fb45e11a24618b0`.

`9460f6b6002f0f72018a39dbec58c373f2960f9a` merges origin/main `a583184718` into the authored code head `7beff1983c7c2d5feaabccd64fb45e11a24618b0` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`7beff1983c7c2d5feaabccd64fb45e11a24618b0`, merge base `06ec32cd4eb813ca492a43e1ff22a73c467993b7`, which is origin/main at 2026-12-12T17:40Z.

The branch was cut from `dc0facbae733e874449a7733d8f349964c8c68a0`. The figures below without a later note were measured on the branch's own head `dca2c54f5c82` against that base. At that head, `ci_predict.py --base origin/main` printed `AGREEMENT UNMERGED: HEAD does not merge into 06ec32cd4eb8`: GitHub's driverless merge conflicted on the ledger files, which this clone's merge drivers resolve. So `origin/main` was merged in (`8187833cd0`), and the merge's delta was re-measured at the head above:
- `tests/structure.py` printed `STRUCTURE RATCHET PASSED`.
- `tests/config_flow_steps.py` printed `ALL 873 checks PASSED`.
- `golden.py --record --only config_flow`: main's new option field joins the find page's option list (the first forward-carry, measured).
- `dev/audit/rounds/round4/D6/claims.py` printed `claims_true=123 claims_false=0`, outputs byte-identical.
- `tests/doc_claims.py` printed `ALL 473 checks PASSED`.
- `tests/typing_ruler.py` printed `ALL 9 typing-ruler checks PASSED`.
- `archscore/score.py --diff 06ec32cd4eb8` printed `dS +0.0000 NULL`.
- `ci_predict.py --base origin/main` printed `no closures, fast, governance or instrument red predicted against 06ec32cd4eb8`.
- The vacuous probe and `prepr.sh` were re-run at the head above.

## Mutation proof

Review repair, at `67627f39e28f63a9a48129b33833ea90f2b48c8f`. The killing check is `env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`:
- The new check "an entry name inside a key opens both pages and reads every value back by position" fails at `baf63fdd` with `settings_index.py` restored: `1 of 875 checks FAILED`, `[{'comfort': "KeyError('comfort_temp_day')", 'pump_power': "KeyError('heat_pump_power_entity')", 'heat_pump': "KeyError('heat_pump_switch_entity')", 'settings': "KeyError('settings')"}]`.
- `--list` draws no `LINE_REVERT` (each read changed shape), so the revert was made by hand, one read at a time. Restoring `["settings"]` alone: `1 of 875 checks FAILED`, `{'settings': "KeyError('settings')"}`. Restoring the by-key line read alone: `1 of 875 checks FAILED`, the three option-key names.
- `mutant_run.py --diff baf63fdd...HEAD --cmd <the killing check>` over the repair's drawn mutants (`STMT_DEL` on `:166` and `:167`, `RETURN_DEL` on `:168`) printed no `SURVIVED` line, rc 0.
- The carry: the reviewer's mutant `settings_index.py:113` `if stored not in (None, "", [], {}):` -> `if stored is not None:` is now killed: `1 of 875 checks FAILED`, `a stored empty value reads the pre-filled default, as an unset key does  [unset '60' -> {"''": '', '[]': '[]', '{}': '{}'}]`.

The first pass:

Failing tests first: the nine `#4244` sections of `tests/config_flow_steps.py` import `settings_index`. At the merge base the module does not exist, so the script stops at its import. `--list` draws no `LINE_REVERT` on `settings_index.py`, whose lines are all added, so the design's mutation targets ran by hand as one spec:

`python3 tools/audit/seat/mutant_run.py --probe --diff dc0facbae733...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'`

```
PROOF AFTER_SAVE_LISTED: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF SUGGESTION_TAKEN: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF NO_REDACTION: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF PRIVATE_NO_HOME: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF PRIVATE_NO_PRINTED: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF MATCH_LABEL_ONLY: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF PICK_NOT_DISPATCHED: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF LABEL_NO_FALLBACK: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF STORED_IGNORED: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
```

Each mutant and the check that names it:
- `AFTER_SAVE_LISTED` lists the after-save field (`_leaves`' `elif` becomes `else`). Killed by the generic row.
- `SUGGESTION_TAKEN` takes a marker's `suggested_value` as its value. Killed by "a slot showing a probe suggestion reads empty".
- `NO_REDACTION` prints the raw map.
- `PRIVATE_NO_HOME` and `PRIVATE_NO_PRINTED` each drop one source from the private set. They are killed by the decision-7 perturbation in `options_settings_index_private`, which removes the solar row and plants a default drawn from the home latitude (`home_echo`) and a default under a redacted key copied to an ordinary one (`latitude`, `planted_echo`). The design's long-coordinate row alone did not separate the two: dropping either source passed it, because the solar line's default puts the home coordinates in the printed map.
- `MATCH_LABEL_ONLY` matches labels only.
- `PICK_NOT_DISPATCHED` stops reading a picked `<page>/<key>` as a pick.
- `LABEL_NO_FALLBACK` drops the key fallback for a missing label.
- `STORED_IGNORED` drops the stored value.

The diff's own mutants, `mutant_run.py --diff dc0facbae733...HEAD --path custom_components/heatpump_optimizer/settings_index.py --report-only --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'` at the code of this head: 89 mutants drawn, 1 `SURVIVED` (`settings_index.py:36 GUARD_OFF`, `if TYPE_CHECKING:`). It is equivalent, recorded in `tests/mutation_ledger/survivor_triage/settings_index.py/@module.GUARD_OFF.e1433e05.json` like `currency.py`'s. The first pass over all 106 mutants of `custom_components/` left 16 more survivors, each answered in this diff:
- The unread from-default flag: deleted.
- A page guard `_page_schema` already gives: deleted.
- Two type aliases: inlined.
- `zip(strict=True)`: an index read instead.
- The text headings, a non-ASCII value and the failed-load log: pinned by `options_settings_text_layout`.
- The three `diagnostics.py` lines (`:428` `LINE_REVERT` and `STMT_DEL`, `:431` `RETURN_DEL`): the flow tests never download diagnostics, so they were driven by `tests/debug_collect.py` instead.

`mutant_run.py --spec <4 diagnostics mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/debug_collect.py'` printed `SURVIVED NULL`, `KILLED DIAG_REVERT`, `KILLED DIAG_SOURCES_DEL`, `KILLED DIAG_REDACT_RETURN_DEL`, `KILLED DIAG_SHARED_SOURCES_EMPTY`.

The round note's probe, `vacuous_probe.py --head HEAD --base dc0facbae733 --body <this body>`, named the diff's four `LINE_REVERT`s (rule C). Each was run as a `--spec-out` mutant; the `config_flow.py` three re-ran at their positions after the merge:
- `custom_components/heatpump_optimizer/config_flow.py:2927 LINE_REVERT`: `KILLED`, by `tests/config_flow_steps.py`.
- `custom_components/heatpump_optimizer/config_flow.py:3036 LINE_REVERT`: `KILLED`, by `tests/config_flow_steps.py`.
- `custom_components/heatpump_optimizer/config_flow.py:3556 LINE_REVERT`: `KILLED`, by `tests/config_flow_steps.py`.
- `custom_components/heatpump_optimizer/diagnostics.py:428 LINE_REVERT`: `KILLED`, by `tests/debug_collect.py`.

Probe result at this head: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`

The killing check is green under every kernel: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

## Unpinned sites

At `baf63fdd`, `ci_predict.py --base origin/main` listed 25 added sites with no ledger pin, every one under `custom_components/`. At this head each is pinned in the tree by `mutation_table.py --pin-killed --base origin/main` (`PIN KILLED: 25 pinned, 0 left unpinned`), at the line numbers below. Disposition of each:

- `custom_components/heatpump_optimizer/config_flow.py:3552 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/config_flow.py:3556 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/diagnostics.py:170 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:74 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:90 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:99 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:101 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:103 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:113 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:116 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:118 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:122 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:124 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:155 BOOLOP`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:168 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:187 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:191 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:195 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:206 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:230 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:232 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:234 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:245 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:255 GUARD_OFF`: pinned in this head, `tests/mutation_ledger/killed_by/`
- `custom_components/heatpump_optimizer/settings_index.py:261 RETURN_DEL`: pinned in this head, `tests/mutation_ledger/killed_by/`

## Null control

- An install that never opens either page: no solve fixture reads the options flow. `GOLDEN_MODE=drift` against the merge base: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all dc0facbae733` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc 0. Exactly one fixture moved: `CLAIMED config_flow: 5 leaves moved` (`_menu.init` length 9 vs 11, `_seeded.all_settings` and `_seeded.find_setting` present on one side only, and the plain renders alike). The card claim file is byte-identical: `git diff dc0facbae733...HEAD -- tests/golden/card_claimed_drift.txt` prints nothing.
- Opening, searching and leaving both pages leaves `entry.data` and `entry.options` equal and calls `async_update_entry` zero times (`options_find_setting`, `options_all_settings`).
- Diagnostics: `diagnostics.py` keeps the payload and its keys. The two `redact(...)` calls now go through `redacted(payload, sources)`, the same three passes over the same private set. `tests/debug_collect.py` printed `ALL 194 DEBUG COLLECT CHECKS PASSED`.
- Perturbations the harness moves under (`options_settings_index_perturbed`): a `comfort` row dropped from `_OPTION_FIELDS` leaves the index and the text; one stored value changed (`dhw_setpoint` 52.5) changes exactly one text line, its own.

## Figures

- Review repair, at `84c6caef9d`: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` printed `ALL 875 checks PASSED`. The repair adds 2 checks to the first review's `ALL 873 checks PASSED`.
- Entry-name domain: `dev/audit/harnesses/settings_index_name_corpus.py`, run from the checkout it measures (`PYTHONPATH=tests/hastub python3 <it>`, sha1 `a0c07ca51a490d52f3b851ce081ac08cd11301cf`). Its corpus is generated from the tree: every option key `index` returns, every 6-character window of those keys (`LEAK_MIN_CHARS`), and `settings`. At `67627f39e28f63a9a48129b33833ea90f2b48c8f`: `RESULT names=2102`, `RESULT raised_or_misread=0`, rc 0. At `baf63fdd`, the control: `RESULT names=2106`, `RESULT raised_or_misread=2106`, rc 1. The corpus is 4 larger there because main had not yet removed `curve_learning_enabled`. The null control in the suite: `Villa Kallioniemi`, part of no key, opens both pages at both heads.
- Seams of the class, the rule: every read of a key from `redacted(...)`'s output, `grep -rn "redacted(" custom_components/`. It returns 2 call sites. `settings_index.py:166` holds both reads, now positional (closed in this diff). `diagnostics.py:431` returns the payload without reading a key back (already safe).
- Scoped gate at `84c6caef9d` (the commits after it add the harness, the 25 ledger pins, the harness's closures entry and the four test-side renames; after the renames `tests/config_flow_steps.py` printed `ALL 875 checks PASSED`, `tests/debug_collect.py` `ALL 194 DEBUG COLLECT CHECKS PASSED`, and `tests/entities.py` `ALL 3075 ENTITY CHECKS PASSED`): `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` printed `MODE: SCOPED -- 24 script(s) run, 17 scoped out.` 26 scripts `ok`, 1 `FAILED`: `tests/golden.py` under the gate's `GOLDEN_MODE=strict`, `55 of 56 GOLDEN SCENARIOS CHANGED`. That is this host's BLAS (CLAUDE.md rule 3), not the diff. The control: origin/main `cd983524fb` alone, `GOLDEN_MODE=strict GOLDEN_REF=origin/main python3 tests/golden.py`, also printed `55 of 56 GOLDEN SCENARIOS CHANGED`, rc 1. Drift mode, the next line, is the check that applies here.
- Golden: `PYTHONPATH=tests/hastub python3 tests/golden.py` (drift mode against origin/main) printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc 0, at `84c6caef9d`.
- Structure at `84c6caef9d`: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. No budget moves.
- Ledger: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 25 pinned, 0 left unpinned`, rc 0; the pins are committed, and `ci_predict.py --base origin/main` then printed `no closures, fast, governance or instrument red predicted against cd983524fb22`.
- Vacuous probe at the review-repair commit: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`.
- First pass, flow tests: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` printed `ALL 855 checks PASSED`. The nine sections whose heading names `#4244` hold 31 of those checks: the `ok` lines under each `-- ... (#4244 ...)` heading, up to the next blank line. At the merge base the script stops on `import settings_index`, which is the failing-first state.
- Scope: `python3 tests/closure.py select --diff dc0facbae733` printed `MODE: SCOPED -- 24 script(s) run, 17 scoped out`.
  - 17 of the 24 ran green in the Linux closure recording of this tree (`derive_closures.sh --scripts-from`, each `done ... (exit 0)`), `tests/entities.py` apart (its re-recording below).
  - Run alone: `tests/debug_collect.py` (`ALL 194 DEBUG COLLECT CHECKS PASSED`), `tests/plan_view.py`, `node tests/md_tables.mjs` and `node tests/card_drift.mjs` (each rc 0), and `node tests/card.mjs` (`ALL CARD CHECKS PASSED`).
- `tests/entities.py`: re-recorded alone with `tests/derive_closures.sh --single tests/entities.py` at the pre-merge head, `done tests/entities.py (exit 0)`.
- Closures: `tests/derive_closures.sh --scripts-from <the 19 scripts whose recorded closure names config_flow.py> --record-only --out-dir D`, then `python3 tests/closure.py merge --in-dir D --partial --allow-failures`. After it, 19 closures name `settings_index.py`. The one recording that exited 1, `tests/entities.py`, failed only on the three closure-membership checks the merge repairs: "covers every python file", "the deployment-shape lane's closure is the whole tracked package" and "every tracked file is either measured or deliberately classified". It was then re-recorded alone with `--single`.
- `tools/pr/ci_predict.py --base dc0facbae733` printed `no closures, fast, governance or instrument red predicted`, beside the 25 unpinned sites above. Four stale ledger pins on the moved `_translated_menu` and the old diagnostics closure are deleted by hand, as its `STALE PIN` lines asked.
- Structure: `python3 tests/structure.py` printed `class_excess_loc` 16946 -> 16943 and `module_excess_loc` 21577 -> 21549, re-recorded with `--record`; the reason is in the commit. Payment: `_translated_menu` moved out of `config_flow.py`, and the two menus share one `_menu` body, against two `_P` rows, an import and two step attributes. Every other row is unchanged, `name_kept_members` 38 included.
- Architecture score: `python3 tools/audit/archscore/score.py --diff dc0facbae733` printed `Architecture score: dS +0.0000 NULL`. The direct-open variant printed `WORSENS (inadmissible: reflective_writes 10->11; computed_attr_access 27->28)` (departure 1).
- Typing: `tests/typing_ruler.py` under `/opt/hpo/venv-ha/bin/python` read 0 errors and passed (departure 3).
- Comment ratchet: `tests/comment_ratchet.py`, run by `tests/doc_claims.py`, passed. Two over-40-word sentences in the new module's docstring and one in `tests/nightly_ha.py` were split.
- Round-4 D6 claims harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` printed `claims_true=123 claims_false=0`. The header is unchanged, and its outputs are regenerated in the diff. The diff changes one rule in it: C125 skips a `{value, label}` option, which carries its own translated label. Before the change, that check counted the find page's 216 settings as untranslated selector options.
- Golden: see Null control. `tests/golden/card_claimed_drift.txt` is untouched.

## Red checks

- `tests / closures`: red at `baf63fdd` on `python tests/closure.py no-copies`: `COPY-CLAIMED` for `settings_of` (`tests/config_flow_steps.py`, against main's `entry_config.settings_of`), `_leaves` (`tests/debug_collect.py`), and `_raw` and `_pages` (`tests/entities.py`), the last three against this PR's new `settings_index` helpers. Repaired at this head by renaming the four test-side names: identifiers only, and the production names the ledger pins are keyed on are kept. After the repair, `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` printed `closure: no test file defines a symbol production also defines`. Cheaper detector: that same command, under a second locally. At the earlier head, `ci_predict.py --base origin/main` printed `no closures ... red predicted` while no-copies was red, so the local prediction does not run it. The root cause and the countermeasure belong to a separate seat (`defect-root-cause.md` step 2).
- `tests / mutation`: red at `baf63fdd` on the 25 added sites without a ledger pin. At this head, `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 25 pinned, 0 left unpinned`, and the pins are committed under `tests/mutation_ledger/killed_by/`. Cheaper detector: none to build. `ci_predict.py` names every such site before the handoff.

## Forward-carry

- Implemented in this PR, the first review's finding (verdict/4256 `2474c9dd`, `Carry: R11-OUTSIDE-SETTINGS-FIND`): `settings_index._raw`'s empty-stored-value branch, `if stored not in (None, "", [], {}):`, is pinned by "a stored empty value reads the pre-filled default, as an unset key does", which kills the reviewer's `is not None` mutant (`## Mutation proof`). Carry: dismissed: implemented at this head, nothing left to carry
- The find page's fingerprint in `tests/golden/config_flow.json` (`find_setting` and `_seeded.find_setting`) records its option list. So any later group that adds, renames or hides an options field moves that leaf beside its own page's, under the same `golden.py --record --only config_flow` and the same `config_flow` claim. Carry: R11-D12-clamped-floor
- The first options menu has two more rows (Find a setting, All settings as text) and two new pages. Screenshots of the options menu show them. Carry: R11-DOCS-SCREENSHOTS
- `docs/configuration.md` is English only, while the text page gives labels in the install's language. Carry: dismissed: `docs/` is English by the repository's own scope, and the in-flow text page is the translated view
- Labels follow the server language, not the profile language of the user in the dialog; both menus do the same today. Carry: dismissed: product request, no finding (D12)
- Not measured from this seat (no device): on a phone, in the companion app, whether the text page's block scrolls and selects. If it does not, `docs/configuration.md` names Download diagnostics as the copy route. Carry: R11-OUTSIDE-SETTINGS-FIND (Carry 0 on its roster entry; owner's manual check, a note and not a block)

## Friction

- gate-scoping.md: cost: `tests/derive_closures.sh --scripts-from F` without `--record-only` removes its recordings when any script exits non-zero, then names the two-step remedy. Here 4 of 19 exited non-zero: 3 on reds the recording's own merge repairs, 1 on an unrecorded structure gain. That lost one 50-minute Linux recording; the second pass used `--record-only --out-dir D` and `merge --allow-failures`. Carry: dismissed: the script's own refusal text states the remedy, and the cost was one rerun
- fix-review.md: unclear: the approved design names a direct open of a single match, which `tools/audit/archscore` refuses as a computed `getattr` dispatch. No design step measured the score of the shape it chose. Carry: dismissed: raised in this body as departure 1 for the reviewer

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

