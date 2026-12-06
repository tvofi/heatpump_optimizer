R11-D12-card-chart-parts: D12 survey pass 3 gaps P3-G4 and P3-G5 (`handoff-body/r11-d12-survey-p3` at 66fcb7282b64), and the group's Carry 0 (pass-3 carry D4). Production is one file, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.

**P3-G4, the recorded past of a channel the plan does not have.** `HistorySource.absorb` logs `dhw_power` (0 kW off hot water) from every action row carrying `power_kw`, which `HeatPumpActionSensor` always publishes, so on an install without hot water a pan into the past drew a DHW slot series and every past hover named "DHW heating". The overlays are now merged through `pastOfPlan(past, planFc)`: each recorded point keeps only the `HISTORY_FIELDS` the install's own published plan of that kind carries a value for. No DHW plan, no past DHW field. The same mechanism on the zones axis is closed with it: a lower-floor probe beside a single-zone plan (no `upper`/`lower` values in its forecast) drew a past lower-floor trace (chart_parts `part=zones invented_history=1` at the base, plant `level two_zone_mode=off [reference]`); and a solar sensor publishing no horizon draws no past irradiance. The gate is read at the merge, every render. The finder's arm gated `absorb`: at fetch time, so a DHW plan published after the first fetch, or withdrawn, is judged against a stale plan, and the `seen` set keeps a skipped row from ever being logged; and the hot-water field only, leaving the zones seam open. Rejected also: a field allow-list keyed on `setup_topology` (a second copy of what the published plan already states).

**P3-G5, a suffix scan for a sensor this install may not create.** `PlanSource.statEntity`, when the derivation from this card's own plan sensor found nothing, took the first `sensor.*<suffix>` in the state table with no shape check. For the tank probe (`_dhw_temperature`), which `DHWEntityMixin` leaves uncreated or registry-disabled without hot water or without a probe, that read a foreign thermometer, or a second optimizer entry's, as this tank, and `overlayDhwDisplay` drew it as the tank point and tooltip row. `DERIVE_ONLY_SUFFIXES` names the `statEntity` suffixes whose sensor exists only with an optional part: the tank probe, the hot-water setpoint advisor (`DHWEntityMixin`) and the mixing-valve recommendation (`_MixingValveGate`). For them `statEntity` returns null where the derivation finds nothing, the rule `HistorySource.entityIds` already keeps for both probes. Every other suffix keeps the hand-rename scan (pinned: "D12 P3-G5: a hand-renamed headline sensor is still found by the suffix scan"). Rejected: a shape check on the scan hit (a tank thermometer has none a foreign one lacks, as `HistorySource.entityIds` states), and a separate reader for the probe beside `statNumber` (a second resolution path; the guard in `statEntity` covers every caller).

**Carry 0, the step in progress.** `defaultWindow` opened at now, and `buildSeries` drops every point before the window's start, so the plan step that began before now vanished once now passed its start. The window now opens at the start of the published step that contains now (`t <= now < t + PLAN_STEP_MS`, read from the published series, so no alignment is assumed); a clock on a step boundary, or past every published step, opens exactly as before. The history live edge (`dw.start`) moves with it: the recorded past ends at the step boundary and `cut` keeps the forecast's in-progress step. `editFloor` (`max(windowStart, snap(now))`) is unchanged in effect: it already read `snap(now)` whenever the window opened before now, as in a pan into the past.

Combination matrix, the D12 axes this change reaches (DHW, the tank probe, a foreign sensor with the probe's suffix, the view; through `pastOfPlan` also the zones and the irradiance sensor). Every row is a check in `tests/card.mjs`, "D12 P3-G5 matrix (<row>), live: ..." and "..., history: own tank past only, DHW slots only with DHW" (16 checks):

| DHW | tank probe | foreign `sensor.vp_dhw_temperature` | live tank reading | history pan: past tank / past DHW slots / foreign asked |
|---|---|---|---|---|
| present | mapped | absent | 49.5 (own) | own / yes / no |
| present | mapped | present | 49.5 (own) | own / yes / no |
| present | absent | absent | none | none / yes / no |
| present | absent | present | none | none / yes / no |
| absent | mapped (user-enabled, unavailable) | absent | none | none / none / no |
| absent | mapped (user-enabled, unavailable) | present | none | none / none / no |
| absent | absent | absent | none | none / none / no |
| absent | absent | present | none | none / none / no |

Further rows, each its own check: no DHW plan with DHW-heating history ("D12 P3-G4: a no-DHW install's recorded past draws no DHW slot step", "... and no past hover on it names DHW heating, as the DHW install's does"); zones {single, two} beside a lower-floor probe ("... a single-zone plan's recorded past draws no lower-floor trace, a two-zone plan's does"); the irradiance sensor {horizon, none} ("... a solar sensor with no published horizon draws no recorded irradiance"); the hot-water and valve advisors {own, absent} each beside a second entry's ("D12 P3-G5: the dhw advisor is this install's own or none", "... the valve advisor ..."); the clock {on a boundary, 1, 7, 14 minutes into a step, past every step} (the four "carry D4" checks). The recorded-past test block's default install, which has both probes, now publishes a two-zone plan: its "each past point is the value its own sensor held" check drew a lower-floor past beside a single-zone plan, the gap above.

Axes not reached: buffer, secondary heat, the mixing valve beyond its advisor's resolution, control surface, emitters and cooling enter neither `pastOfPlan`, `statEntity`'s scan nor `defaultWindow`; the harness reads each part's live and history rendering, and every part but DHW and zones is identical at both ends (`## Null control`).

## Head

bcdf1fc88bbd566db3117e08a0c2b40ba582ce53, merge base 4ef23b9b357b33eca3eb6579e20842faab287f6d (origin/main at the cut, unmoved at 2026-12-06T14:57Z UTC; `git merge-tree --write-tree origin/main HEAD` exit 0). 344e232b42 commits the finder's harness and the carry probe; bfd9f9583e and 4a52674021 the failing tests; the fix and its repairs follow (a4dd4c90ed to bcdf1fc88b).

## Mutation proof

`mutant_run.py --list --diff 4ef23b9b35...HEAD` draws no mutant (no `.py` line is added), so every card line is mutated by spec. The killing check is narrowed to this group's new checks, so a mutant counts as killed only for the reason its fix states, and the instrument's inert control (an appended `#` line, which does not parse as JavaScript) prints no such line: `python3 tools/audit/seat/mutant_run.py --probe --diff 4ef23b9b35...HEAD --spec <spec> --timeout 600 --cmd "sh -c '! node \"\$0\" <plandata> 2>&1 | grep -q \"^  FAIL  \(D12 P3\|carry D4\)\"' tests/card.mjs"`. Specs mutants_card_a.json (sha1 832a9c9d27) and mutants_card_b.json (sha1 44f4ab6b1f) at 35fe24b5e4, and mutants_card_c.json (sha1 0e3cb23341) at the head for the one line bcdf1fc88b rewrote:

- `PROOF REVERT_DHW: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`pastOfPlan(hist.dhw, rawDhw)` back to `hist.dhw`, the P3-G4 fix reverted)
- `PROOF REVERT_SPACE: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`hist.space`, the zones row reverted)
- `PROOF REVERT_SOLAR: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`hist.solar`)
- `PROOF FILTER_OFF: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` and `PROOF NULL_COUNTS: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (at the head: `pastOfPlan`'s field filter removed; a null plan value counted as carried)
- `PROOF GUARD_DEL: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (`if (DERIVE_ONLY_SUFFIXES.has(suffix)) return null;` deleted, the P3-G5 fix reverted)
- `PROOF TANK_MEMBER: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit`, `PROOF DHW_ADVISOR_MEMBER: ...` and `PROOF VALVE_MEMBER: ...`, the same line each (each suffix dropped from `DERIVE_ONLY_SUFFIXES`)
- `PROOF WINDOW_LOOP_DEL: killed by tests/card.mjs, which the diff changed; green on the head and on an inert edit` (the `defaultWindow` loop deleted, Carry 0 reverted) and `PROOF WINDOW_CMP_BOUND: ...`, the same line (`now < t + PLAN_STEP_MS` to `<=`)

Each also prints `ADVISORY <name> rule C: the mutant edits no line the diff added`: the instrument reads its added-line set from the `.py` diff only, and every mutant above edits a line this diff adds.

Which checks each mutant turns red, by hand (handmut.py, sha1 0cf24f3b19: one `git archive` copy per mutant, `node tests/card.mjs` in it; its inert control appends a `//` line and passes, `SURVIVED INERT rc=0 fails=0`; specs mutants.json, sha1 04815c1f79, at 6522517a16, and mutants3.json, sha1 34ac12f370, at 8d13c6d1a0): REVERT_DHW 6, the two no-DHW checks and the four DHW-absent history rows; REVERT_SPACE and REVERT_SOLAR 1 each, their own row; FILTER_OFF 8; NULL_COUNTS 1, the single-zone check; GUARD_DEL 4, the two probe-absent foreign-present live rows and the two advisor checks; TANK_MEMBER those two rows; each advisor member its own check alone; WINDOW_LOOP_DEL the two mid-step "carry D4" checks; WINDOW_CMP_BOUND 5, "carry D4: on the next step boundary it opens at now (null control)" among them.

Survivors, each removed rather than kept: deleting `if (!kept.length) continue;` in `pastOfPlan` survived (`buildSeries` reads a field a partial point lacks as no evidence, so dropping an emptied point was unobservable), and the line is gone at 35fe24b5e4; `_lower_floor_temperature`, in the set at a4dd4c90ed, is asked for by no `statEntity` caller, and is gone at 6522517a16. No `.py` line is added, so `tests / mutation` draws nothing and no site is unpinned.

Failing test first: the new checks run against the merge base's card (a detached worktree at 4ef23b9b35 holding the head's `tests/card.mjs` as of 931145c171): `13 CARD CHECK(S) FAILED`, each a new check (the two no-DHW checks, the single-zone check, six matrix rows, the two advisor checks, two mid-step "carry D4" checks); the other matrix rows hold at the base, as the table says they should (a mapped probe, or no foreign sensor, never reached the scan). The irradiance check, added after, is red on REVERT_SOLAR. At the head: `ALL CARD CHECKS PASSED`.

## Null control

- The finder's harness at both ends: the `RESULT part=` lines for wood, pv, buffer, freq, cooling and rooms are identical at the base and the head under `--arm none` and `--arm registry` (`diff` of the six lines, each arm); DHW present renders live on 203 of 203 and two-zone on 197 of 197 at both ends; `throws=0` at both ends. PV reads `rendered_live=1` of 2 at both ends, the gap pass 3 already carried to the PV seam (Carry: dismissed: carried by the pass-3 survey body, ref handoff-body/r11-d12-survey-p3 at 66fcb7282b64); buffer and freq read 0 of 2 at both ends, because the harness detects them by a tooltip word, not by a series this card draws for them (Carry: dismissed: the harness's detector, no measured gap).
- chart_parts' `foreign_probe_dhw_present` reads 1 at the head under every arm, as at the base under `--arm none`, which adds no foreign sensor: plant `level price_shape=shoulder [reference]` carries 48.5 °C, the detector's foreign value, in its own DHW plan forecast. The companion `foreign_probe_read.mjs` counts the read itself (`statEntity("_dhw_temperature")` resolving to the foreign entity): base 134 no-DHW and 11 DHW plants, head 0 and 0; with `--no-foreign`, 0 and 0 at both ends. The base's 12 is those 11 reads plus the one coincidence.
- The carry D4 probe at offset 0 (the clock on a step boundary): 337 of 337 at both ends.
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`; no golden fixture reads the card and no claim file moves.
- round-11 `card_cells.mjs` over the same dump: `card_fail_plants=0` of 337 at both ends.

## Figures

- the dump: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12/s1/cells.py --quiet --dump <dir> --cell <level> ...` over every `python3 -I tools/audit/enumerate.py d12-cells --repo .` level at the merge base (four shards, merged): 337 plants, sha1 b8fcf0d866d846b2dfe552783d5a2670d839ebb8; `RESULT fail_cells=0` in three shards, one `FAIL level CONF_PRICE_ENTITY=absent [reference-entity] setup raised ConfigEntryNotReady` in the fourth, a run publishing no states
- finder's harness, from the repo root, `HPO_PLANDATA=<plandata> node dev/audit/rounds/round11/D12-survey-p3/chart_parts.mjs <states.json> --arm <arm>` (sha1 01d7a7ff10, Appendix A of BODY.md at 66fcb7282b64 byte for byte, `cmp` clean):
  - base 4ef23b9b35, `--arm none`: `RESULT part=dhw arm=none absent=134 invented=134 invented_live=0 invented_history=134 present=203 rendered_live=203`; `RESULT part=zones arm=none absent=140 invented=1 invented_live=0 invented_history=1 present=197 rendered_live=197`; `RESULT runs=337 throws=0 arm=none`
  - base, `--arm registry`: `RESULT part=dhw arm=registry absent=134 invented=134 invented_live=134 invented_history=134 present=203 rendered_live=203`; `RESULT foreign_probe_dhw_absent=134 foreign_probe_dhw_present=12 arm=registry`
  - base, the finder's perturbations: `--arm gate-dhw-hist` `RESULT part=dhw arm=gate-dhw-hist absent=134 invented=0 invented_live=0 invented_history=0 present=203 rendered_live=203`; `--arm registry-noscan` `RESULT foreign_probe_dhw_absent=0 foreign_probe_dhw_present=1 arm=registry-noscan`
  - head bcdf1fc88b, `--arm none`: `RESULT part=dhw arm=none absent=134 invented=0 invented_live=0 invented_history=0 present=203 rendered_live=203`; `RESULT part=zones arm=none absent=140 invented=0 invented_live=0 invented_history=0 present=197 rendered_live=197`; `RESULT runs=337 throws=0 arm=none`
  - head, `--arm registry`: `RESULT part=dhw arm=registry absent=134 invented=0 invented_live=0 invented_history=0 present=203 rendered_live=203`; `RESULT foreign_probe_dhw_absent=0 foreign_probe_dhw_present=1 arm=registry` (the 1: `## Null control`)
- companion, `node dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs <states.json> [--no-foreign]` (sha1 ac3a361b82): base `RESULT foreign_probe_read_dhw_absent=134 foreign_probe_read_dhw_present=11 runs=337 foreign=true`, `--no-foreign` 0 and 0; head `RESULT foreign_probe_read_dhw_absent=0 foreign_probe_read_dhw_present=0 runs=337 foreign=true`, `--no-foreign` 0 and 0
- carry D4 probe, `node dev/audit/rounds/round11/D12-survey-p3/current_step.mjs <states.json> <offset-minutes>` (f9756f76d0's probe unchanged, sha1 9ec6e28146): base offsets 0 / 7 / 14: `current_step_drawn=337` / `0` / `0` of 337; head: 337 / 337 / 337 of 337
- `HPO_PLANDATA=<plandata> node dev/audit/rounds/round11/D12/s1/card_cells.mjs <states.json>`: `RESULT card_fail_plants=0 count` of `card_runs=337` at both ends
- scope: `python3 tests/closure.py select --diff 4ef23b9b35`: `MODE: SCOPED -- 9 script(s) run, 31 scoped out`; the nine run with `GOLDEN_MODE=drift PYTHONPATH=tests/hastub` at 6522517a16, each exit 0 (features.py `ALL 6460 FEATURE CHECKS PASSED`) but doc_claims.py, which refused a comment sentence over 40 words; that and two later ones are split, `ALL 449 checks PASSED` at the head
- at the head: `node tests/card.mjs <plandata>`: `ALL CARD CHECKS PASSED`; `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`; `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tests/card_browser.mjs`: `P9 grid MODE: FULL (HPO_BROWSER_SCOPE=full)`, `ALL BROWSER CHECKS PASSED`, exit 0; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b33eca3eb6579e20842faab287f6d`. At 35fe24b5e4 it read `WORSENS (inadmissible: card_rule_copies 67->68)`: `pastOfPlan` spelled out the null-and-undefined test another card site spells; bcdf1fc88b writes it `!= null`, the same test
- class seams, `grep -n "statNumber(\|statEntity(" custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` at the head: 29 lines, each against its disposition:
  - `:7189` the definition, `:7257-7258` `statNumber` delegating to it: the guard is in this diff
  - `:16772` `statNumber("_dhw_temperature")`, the tank probe: closed in this diff
  - `:10635` and `:10642` (`ADVISOR_SUFFIXES`), `:10715` (`.restart`), `:10830` (`.gap`): the hot-water and valve advisors closed in this diff; the gap and restart advisors are created on every install (sensor.py `async_setup_entry`, registry default on), so the derivation finds them and the scan is reached only for a hand-renamed id, the fallback the docstring keeps
  - `:9734` (`HEADLINE_SUFFIXES`), `:10461` (`savingsUnit`: `_plan_predicted_savings`, `_plan_monthly_savings`), `:10300`, `:10521`, `:10523`, `:10546`, `:10573`, `:10661`, `:11086`, `:16478` (`_plan_optimization_score`, `_plan_predicted_savings`, `_plan_savings_percentage`, `_plan_narrative`, `_plan_monthly_savings`), `:9860`, `:9863`, `:10964`, `:11049` (`_last_optimization`, `_next_optimization`), `:10963`, `:11052`, `:11257` (`HEALTH_STATUS_SUFFIX`), `:10966`, `:11074` (`HEALTH_MODEL_SUFFIX`), `:10965`, `:11093` (`HEALTH_WAITING`: `_plan_monthly_savings`, `_learning_observed_cop`, `_prediction_accuracy`, `_plan_optimization_score`): every one of these sensors is created on every install with its registry default on (sensor.py `async_setup_entry`; none behind `DHWEntityMixin` or `_MixingValveGate`), so the derivation resolves it; already guarded, the scan stays the hand-rename fallback
- `pastOfPlan`'s predicate domain: every `HISTORY_FIELDS` field (9) against {the plan carries a value, the key with nulls only, no key}; the fixture reaches all three (`upper`/`lower` null on every step of its single-zone space plan, `dhw_temp` valued, `ghi` absent under an emptied solar horizon, `dhw_*` absent with no DHW plan), each through a check above

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
