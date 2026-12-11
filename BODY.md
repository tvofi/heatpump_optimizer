R11-D12-peak-guard-lever (D12 survey pass 3, gap P3-G2, at `handoff-body/r11-d12-survey-p3` 66fcb7282b64). The live peak guard has exactly two levers: DHW suppression (`ThermalState.peak_guard_active`, read by the DHW planner) and the displace nudge through `async_publish_current_action`, which reaches only the two ECL110 topics and `CONF_HEAT_CURVE_DISPLACE_ENTITY`. Registration checked only that the guard was enabled and a meter existed, and the options flow offered the row unconditionally, so an install with no hot water and no heat-curve surface latched the guard and published `peak_guard_suppressing` True (coordinator data, `payload.py`, the comfort-at-risk event) while nothing was held back.

**The fix.** One predicate, `power_guard.has_lever(config)`: `dhw_enabled_from_config` (the rule the thermal model's `dhw_enabled` is built from) or any of `CURVE_SURFACE_KEYS` (the ECL110 `/set` and legacy command topics, the heat-curve entity: the keys `heat_curve.publish` writes through, the persistent kind included). It is read in three places, one per surface:

- `GuardState.lever`, set once at construction (`GuardState(lever=has_lever(self._ctx._config))`): a lever-less `GuardState.update` returns False before folding, so the flag never latches and no transition is spawned, whoever calls the handler.
- `GuardState.dormant_reason(meter)`: the setup's two dormant reasons (no meter, no lever); `GuardState.warn_if_dormant(meter)` logs the one that applies, in one warning shaped like the existing dormant one, from `power_guard`'s logger, and the coordinator's setup delegates to it. Registration refuses only a missing meter: a lever-less install still registers the listener, because `_on_power_event` is also the capacity-tariff `PeakTracker`'s only time-weighted feed (`self._peak_tracker.observe(now, kw, tariff, dt_hours=dt_h)`, the #7 fold), whose window mean feeds `billed_peak_kw`, the price build's `threshold_kw` and `_power_headroom`. On that row the listener folds and `GuardState.update` returns False, so nothing latches (blocked review at 25b5054f: the lever gate on registration starved that feed).
- `config_flow`'s two guard rows (`CONF_PEAK_GUARD_ENABLED`, `CONF_PEAK_GUARD_MARGIN_KW`) take `when=power_guard.has_lever`, the registry's existing reveal mechanism: not offered without a lever.

The option text (`strings.json`, `translations/en.json`, `de.json`, `sv.json`, `da.json`, `fi.json`, `nb.json`, `docs/configuration.md`) now names each lever with the condition it acts under and that the row is offered only where one exists; `docs/automations.md`'s `peak_guard_suppressing` field names what the guard holds back and that it is never true on an install with neither.

**Alternatives and why each lost.** (1) Gate registration alone: the survey's harness drives `_on_power_event` directly and still read 1 (measured with only the registration gate applied, an uncommitted step before c005355e29); the flag's truth then rests on a listener never being attached. (2) A `has_lever` branch in the coordinator's setup and handler: it worked, but `tools/audit/archscore/score.py --diff` read `coord_footprint` 2473 -> 2476 (inadmissible), and the decision is the guard's own (`power_guard`'s docstring: "the decision is a pure function"). (3) A new `lever` keyword on `GuardState.update`: breaks the in-tree harness `dev/audit/rounds/round11/D3/s1/probe_5e8d48ef.py`, whose spy fixes `update`'s signature; a field set at construction leaves the signature and every direct `GuardState()` user unchanged (`lever` defaults True). (4) Folding "no lever" into `floor_hold`: a different concept under the same name.

**The enumeration rule** (the brief's), at the head: `grep -n "peak_guard\.\(suppressing\|active\)\|peak_guard_active" custom_components/heatpump_optimizer/*.py` returns 8 lines. Every one reads `GuardState.suppressing` or carries it, so each is closed by the flag never latching without a lever:

| line | reader | disposition |
|---|---|---|
| `coordinator.py:6104` | `peak_guard_active=self._peak_guard.suppressing` into the solve's state (DHW planner) | closed here: the flag cannot latch without a lever |
| `coordinator.py:7472` | the displace nudge in `async_publish_current_action` | closed here: same |
| `coordinator.py:7866` | `peak_guard_suppressing` in the published data (`payload.py`, `notifier.py`'s comfort-at-risk event) | closed here: same; the harness reads this field |
| `coordinator.py:8587` | `ctx.publish(peak_guard_active=...)` on a transition | closed here: a lever-less `update` reports no change |
| `coordinator.py:8614` | `_async_peak_guard_transition`'s docstring | text, no reader |
| `coordinator.py:8618` | the transition's reason | closed here: no transition is spawned |
| `dhw_planner.py:1233` | `getattr(initial_state, "peak_guard_active", False)` | closed here: reads the state above |
| `thermal_model.py:2053` | the `peak_guard_active` field's declaration | definition, no reader |

**D12 combination matrix** (owner order 2026-12-04/05): DHW {absent, present} x curve surface {none, ECL110 set, ECL110 legacy, number offset, persistent} x meter {absent, present} = 20 rows, one check in a new span of `tests/features_actuation.py`, `R11-D12-peak-guard-lever` (`the guard registers wherever a meter exists, lever or not, over all 20 D12 rows`), each row through the real coordinator construction, `_async_setup_peak_guard` and `has_lever`: registered iff a meter exists, and `GuardState.lever` iff a lever exists.

**The peak-tariff axis** the registration reaches: tariff {off, on} x guard {off, on} x meter {absent, present} x lever {absent, present} = 16 rows, all reachable, one check (`over all 16 peak-tariff D12 rows the tracker observes the meter wherever the tariff is on, the listener feeds it wherever a meter and the guard exist, and no lever-less row engages`). Each row runs the real registration, then three over-fuse meter readings (16 A single-phase, 6.5/7.0/6.0 kW) delivered only to a registered listener, as live HA delivers them, then one `_track_realised_peak` tick. Expected per row: registered iff guard on and meter present; 3 weighted event samples iff registered and tariff on, else 0; 1 tick sample iff tariff on; `suppressing` and `peak_guard_active` iff registered and a lever exists (lever-less rows publish nothing). A second check pins the reviewer's row (tariff on, guard on, meter present, no lever) at `(registered True, 3 event samples, 1 tick, suppressing False, peak_guard_active False)`, and a third that the lever-less install logs `nothing to hold back ... stays dormant` (read from the `power_guard` logger since 6dc05b96e2). Further rows: the lever-less plant's two over-fuse events through the real `_on_power_event` latch nothing (no flag, no state flag, no evidence), the same events with the ECL110 lever engage (the null); a lever-less `GuardState` reports no change on three crossing projections where one with a lever engages on the second (the null); a bare `GuardState()` keeps a lever; the dormant reasons name the meter first, then the lever; `dhw_enabled: False` with a tank volume, and an empty topic, are no lever. The options page (`tests/config_flow_steps.py`, `the peak guard's rows render only where the guard has a lever`), rendered: none, DHW switched off -> no rows; DHW, ECL110 set, ECL110 legacy, curve entity -> both rows.

**Test-side edits beyond the new checks.** Plants that drive the engaged guard now carry the ECL110 `/set` topic as their lever: `tests/features.py`'s registration and fuse-engage plants, `_c2`, `_guard_after_two_events` and `_ls_guard_coord`, each on an existing line (`tests/features.py` is frozen: `dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, 106451 lines as at the base), and `tests/guard_pins.py`'s `_lrn_power`. `tests/config_flow_steps.py`'s `REGISTRY_SEED` carries the topic so the registry walk still renders the guard's rows. `dev/audit/rounds/round4/D6/claims.py`'s option pages render with the topic, so C30/C31 compare 98 and 105 rows as at the merge base (97 and 104 without it). The survey's harness is committed byte for byte (sha1 below) at `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py`, and `tests/closures.json`'s `harness_headers.py` recording (`derive_closures.sh --single`) lists it.

## Head

Head measured: `e3bfb10651227e682daea9a5de17a81c7dc70074`, which merges origin/main `e6591256e96d` (no hand-resolved hunk: `tests/closures.json` and `tests/structure_budgets.json` by their drivers, because GitHub read the pull request `DIRTY` on those two files) into `038ad8f9c3b3fcf48f0bf74f2a02ea92af8e05ff`. Delta from the reviewed head `381e25c576ce7464eea61e22bcebd11911d0e500` (verdict class-open: the da, fi and nb option text still stated both levers unconditionally), two commits, `git diff 381e25c5 HEAD --stat`: `translations/da.json`, `fi.json`, `nb.json` one line each, `tests/entities.py` +12. No production code and no merge of main (`git merge-tree --write-tree origin/main HEAD` clean at origin/main e6591256e9, `date -u` 2026-12-11T08:54Z).

- `options.step.grid_connection.data_description.peak_guard_enabled` in da, fi and nb now carries en's meaning in three sentences: holds back what it can for the rest of the window, electric hot water when the plan heats water and a small lowering of the heat curve when a heat-curve output (an ECL110 topic or a heat-curve entity) is configured; offered only where one of the two exists; the power-meter and cold-tank/comfort-floor sentence unchanged. The key has no placeholders, in en or any translation. Vocabulary follows each file's own heat-curve page (da `varmekurve`, `emne`, `entitet`; fi `lämmityskäyrä`, `aihe`, `entiteetti`; nb `varmekurve`, `emne`, `entitet`).
- The check (`tests/entities.py`, Translations section, `<lang>: the peak guard's description states each lever's condition`), over `strings.json` and every `SHIPPED_LANGS` catalogue: the text names `ECL110` and has `strings.json`'s count of `". "` sentence breaks. Design choice: a language-free proxy for "each lever under its condition, and the offer sentence", not a reading of the meaning; it keys on the condition clause's product name and on the sentence that the pre-fix texts lacked, so it refuses the whole pre-fix class (all three pre-fix texts fail both arms), not one instance string.

`381e25c576ce7464eea61e22bcebd11911d0e500` merges the authored code head `11c99c9baafd81c4b5d8209c6bb106381b8280c6` and then merges origin/main `9fcab2c0e8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`11c99c9baafd81c4b5d8209c6bb106381b8280c6` merges origin/main `fdb191b008` (VERSION 10.3.0) into the reviewed head `559a3a892c7e2c904c3cb654863c96071bcb908d` (the merge-main bot could not absorb it: two conflicts). No production line changed; the reviewed code is the delta-free side. `date -u` 2026-12-11, origin/main fdb191b008.

Hand-resolved hunks (the delta reviewer reads exactly these; everything else merged automatically, `tests/structure_budgets.json` and `tests/closures.json` by their drivers):

- `docs/automations.md`, the events table: the `heatpump_optimizer_monthly_receipt` row is main's (its `saving_wood_cost` field and the wood-cost `null` cases); the `heatpump_optimizer_comfort_at_risk` row is this branch's (`peak_guard_suppressing` names what the guard holds back and is never true on an install with neither lever). Each side changed one row only, relative to the merge base.
- `tests/golden/claimed_drift.txt`: `claims-for: 10.3.0` (main's VERSION); main's five `coord_*` claims (R11-D12-BUFFER-LABEL-P2) are dropped, because they are main's own diff and do not drift against main; this branch's `config_flow` claim is kept, re-verified against main by `tests/env_drift.py --all origin/main` (Null control below).

`tests/structure_budgets.json`: the `ledgermerge` driver wrote the merged tree's measured values (`class_excess_loc` 16956, `max_class_loc` 7561, `module_excess_loc` 21532, `seam_cut_total` 415); each is at or below main's cap (main: 16963, 7568, 21538, 415), so nothing is raised against main. The brief's "lower of each cap" (branch: 16921, 7580, 21472, 414) was tried and `python3 tests/structure.py` refused it (`class_excess_loc 16956 > 16921`, `module_excess_loc 21532 > 21472`, `seam_cut_total 415 > 414`): those branch caps were measured over an older main, and the excess is main's growth since, not this diff's; with the driver's values `tests/structure.py` passes every row.

Vacuous probe (round note) at 11c99c9baa: rule A 0, B 0, C 3 line reverts unmeasured in the body; each was run (`vacuous_probe.py --spec-out`, then `tools/audit/seat/mutant_run.py --spec <spec> --cmd <check>`, copy-tree):
- `config_flow.py:1928:LINE_REVERT` (`when=power_guard.has_lever` dropped from the guard-enabled row): `KILLED` by `env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, null `SURVIVED NULL`.
- `config_flow.py:1929:LINE_REVERT` (the same on the margin row): `KILLED` by the same command, same null.
- `coordinator.py:3935:LINE_REVERT` (`GuardState(lever=has_lever(...))` -> `GuardState()`): `KILLED` by `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`, null `SURVIVED NULL`.

`python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py,tests/config_flow_steps.py --jobs 3` at 11c99c9baa: `PIN KILLED -- 0 new unpinned site(s) against fdb191b008`, `PIN KILLED: nothing to pin`, rc 0.

Earlier record: `559a3a892c` is the merge-main bot's `ci: merge main` over the reviewed head `e0def7fccd`, which follows.

`e0def7fccd666fa549b066abbc02eef549bf3751` merges the authored code head `543558992be7746cf1b520cbf343b941e299b540`.

`543558992be7746cf1b520cbf343b941e299b540` is the head: d54157b08e plus four commits repairing the red `arch-score / arch-score` (run 48278932074, `coord_footprint 2469->2470`). `date -u` 2026-12-09, origin/main 436c55a491 as merge base; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not re-merged.

- 6dc05b96e2: the setup's `if why:` branch (the one logic statement 4fe8ec7318 added to `HeatPumpOptimizerCoordinator._async_setup_peak_guard`) moves into `GuardState.warn_if_dormant(meter)` in `power_guard.py`, beside `dormant_reason`, which it reads; the coordinator's call is a bare delegation (`self._peak_guard.warn_if_dormant(entity)`), which `footprint.py` reads as plumbing. `tests/features_actuation.py`'s log check attaches to the `power_guard` logger names in place of the coordinator's. Behaviour unchanged: the same message, once, at setup, on the same rows.
- 40d5759d5f records the rows the move lowered (`python3 tests/structure.py --record`).
- 708f4fce45: the `if why:` ledger pin follows its site (`mutation_table.py --pin-killed`, below).
- 543558992b: `tests/entities.py`'s R10 N-log-flood barrier keys each WARNING site by (file, function); the setup-only dormant warning's entry moves from `("coordinator.py", "_async_setup_peak_guard")` to `("power_guard.py", "warn_if_dormant")` under the same "not reached per cycle" reason (still called only from the setup). At 708f4fce45 `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `1 of 2926 ENTITY CHECKS FAILED` on that barrier (`mismatch {('coordinator.py', '_async_setup_peak_guard'): (0, 1), ('power_guard.py', 'warn_if_dormant'): (1, 0)}`); at 543558992b `ALL 2926 ENTITY CHECKS PASSED`, rc 0, 839 s.

**Alternatives and why each lost.** (1) A module-level helper in `coordinator.py` taking the guard: the same logic moved to a path `coord_footprint` does not read and a module that orchestrates, the step-17 shape "code moved to an unmeasured path". (2) Dropping the lever-less warning: deletes working functionality the reviewer's check pins. (3) Writing the reason into the guard's `evidence` list instead of the log: changes the diagnostics surface, not only where the decision lives. The guard's module owns whether the guard can act, so it owns saying so.

Earlier record (d54157b08e):

`d54157b08e2c82336aa451f976ab5c40b49019c6` merges the authored code head `a0e8d95b4ca5db8b165d1f68e2eae82b8060bb9e`.

`a0e8d95b4ca5db8b165d1f68e2eae82b8060bb9e` is the head. It adds three commits over `25b5054fed87f56cd2e60e9752ad46ba96759db1` (blocked: `class-open: axis d12 unenumerated`): 4fe8ec7318 drops the lever from the registration gate (`_async_setup_peak_guard` returns only without a meter; the dormant reason is still logged), updates `has_lever`'s docstring and adds the peak-tariff matrix, the reviewer's-row check and the log check to `tests/features_actuation.py`; b605227337 pins the restored `if not entity:` site in the ledger (`_async_setup_peak_guard.GUARD_OFF.24dbc1db.json`). a0e8d95b4c compacts the setup's docstring so the coordinator carries no more lines than at 25b5054fed, and records the rows that moved down (`python3 tests/structure.py --record`: `class_excess_loc` 16926 -> 16925, `max_class_loc` 7585 -> 7584, `module_excess_loc` 21480 -> 21479); `python3 tests/structure.py` at the head then reports no breach. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not re-merged. At the head `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 121 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

Mutants of the repaired setup, each run by hand against `tests/features_actuation.py` and restored: `if why:` -> `if False:` FAILS `a lever-less install with a meter registers and warns that the guard stays dormant` (no log); `if not entity:` -> `if False:` FAILS the 20-row and 16-row matrices on every meter-absent guard-on row (registered True); the blocked head's gate restored (`return` inside `if why:`) FAILS both matrices on exactly the lever-less metered rows (registered False, 0 event samples). `tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py,tests/config_flow_steps.py --jobs 3`: `PIN KILLED: 1 pinned, 0 left unpinned` (`coordinator.py:8522 GUARD_OFF -- killed by tests/features_actuation.py`, at b605227337; the line is 8518 at the head, the pin is keyed by its text), null control `coordinator.py:397 NULL_COMMENT` surviving. Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`. The finder's harness at the head: `RESULT suppressing_published_with_no_effect=0 count`.

Earlier record (25b5054fed):


`25b5054fed87f56cd2e60e9752ad46ba96759db1` merges the authored code head `9a40f14174b5ee328dd7f5618010ae9757c33369`.

`9a40f14174b5ee328dd7f5618010ae9757c33369` is the head (`date -u` 2026-12-09T01:53Z, origin/main 2d1d24a48c, no conflict by `git merge-tree --write-tree origin/main HEAD`): f4870237cb plus one commit, 9a40f14174, giving the options flow's `has_lever` gate its row in `docs/setup.md`'s supported-installs table. f4870237cb's `ci: merge main` dbc8c0e94b brought in main's 74d1a04ec5, whose `tests/doc_claims.py` check requires every options-field `when=` gate to be a row of `dev/audit/config/supported_installs.json` or a declared not-user-facing one; this branch's gate was neither. The row's gate is a hot-water tank OR a heat-curve entity, an axis or a control level, which `tools/audit/enumerate.py`'s cell rule refused (`REFUSE: not separable into axes and control surface`, measured with the row added and the generator unchanged). Declaring it not-user-facing would be false (the options row is user-facing), so the generator gains that one form, `si_render_either`: a table equal to `axis in s or level in L` on every install reads `needs <axis> or <levels>` in that column and the control column; any other non-separable table is still refused (the `a level the axes choose (not separable)` arm stays `Refuse`). One self-test arm pins the new form; the registry row (`peak-guard`, k1 `power_guard.has_lever`, owner `coordinator.py`) carries a footnote naming the ECL110 topics and the power meter, which no column can state; `docs/setup.md`'s block is the generator's output. No production line changed since f4870237cb.

Earlier record:

`6ab7569474c2bc49a01bd14734a9fec0436a268e` merges origin/main `004cfc9296` into this PR's previous head. The merge conflicted in tests/features_actuation.py (a sibling section appended by the main side); it was resolved by keeping both sides' additions (the two blocks are independent), and the budget file and closures were merged by the claimnotes/ledger driver. The reviewed code is otherwise unchanged.

`73d7344c944028d337a89abab77c85c9ee7d3837` merges the authored code head `2d3916f02ab148a6dcb080e82121537cbea40983`.

`2d3916f02ab148a6dcb080e82121537cbea40983` is the head (`date -u` 2026-12-06T16:21Z): b2e107edaf (the merge-main bot's move over e893ee96) with origin/main 66f542ec14 merged (b4480b9500, no conflict; `tests/structure_budgets.json` resolved by its ledger driver to `module_excess_loc` 21666) and one commit, 2d3916f02a, adding the five `killed_by` ledger entries listed under Unpinned sites. No production or test-script line changed since e893ee96; the figures below naming earlier heads describe production equal to this head's. At this head `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, and `tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`

Earlier record (e893ee96):
e893ee962b6196decfc25ca55dfd1ef2909cb8d2 is the head, over the merge base 4ef23b9b357b (origin/main at 2026-12-06T13:36Z, `date -u` 2026-12-06T14:53Z). The survey harness, `tests/structure.py`, the architecture score and `tests/config_flow_steps.py` were re-run at production equal to the head's (unchanged since 0d3353e290).

The scoped gate, `HPO_GATE_LOCK_LABEL=... GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4ef23b9b357b ./tests/run.sh`, ran at 27a12c4a7f: `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`, `2 TEST SCRIPT(S) FAILED`, rc 1. Both were repaired and re-run alone at the later heads:

- `tests/env_drift.py --all`: the `config_flow` fixture moved unclaimed (the gate started before f19a4a3999); re-recorded and claimed, it passes at f19a4a3999 (`## Null control`).
- `tests/entities.py`: `tests/features.py keeps the freeze` refused 106534 lines over the 106452 cap (new checks appended to the frozen script). The checks moved to `tests/features_actuation.py` (4bc4ba1bfc); `PYTHONPATH=tests/hastub python3 tests/entities.py` then printed `ALL 2896 ENTITY CHECKS PASSED`, rc 0.

The other 28 scope scripts passed at 27a12c4a7f, `tests/features.py` among them (1422 s) in its then form. Since then `tests/features.py` lost the appended checks and kept six same-line plant edits; the two blocks holding them pass alone (`features_block.py` from `# T2 — peak & power (#7 #5 #3 #22)` to `# --- #3 the advisor actually runs`: `ALL 53 FEATURES BLOCK PASSED`; from `# --- R10-LIVESTATE` to `# --- #1955 fold (e)`: `ALL 18 FEATURES BLOCK PASSED`), and at the head `tests/features_actuation.py` prints `ALL 112 FEATURE CHECKS (ACTUATION SEAM) PASSED`, `tests/guard_pins.py` `ALL 444 GUARD PIN CHECKS PASSED`. `tools/pr/prepr.sh` ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, the owner's ruling).

## Mutation proof

At 708f4fce45, `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site>' --cmd 'python3 tests/features_actuation.py'`:

- `PROOF custom_components/heatpump_optimizer/power_guard.py:123 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit` (the moved `if why:`; the check that fails is `a lever-less install with a meter registers and warns that the guard stays dormant`)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8514 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit` (the coordinator's delegation removed)

Vacuous probe (round note) at 708f4fce45: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`.

Earlier record:

`python3 tools/audit/seat/mutant_run.py --probe --diff 4ef23b9b357b...HEAD --mutant '<m>' --cmd '<check>'`, `<check>` for every `coordinator.py` and `power_guard.py` mutant `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`, and for `config_flow.py` `env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:343 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:3893 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:3893 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8504 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8503 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:67 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:112 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:113 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:114 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:140 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:141 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:141 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:51 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:102 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:102 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1921 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1922 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1659 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
```

`coordinator.py:3893 LINE_REVERT` is the fix reverted (`GuardState()`, lever always True): the 20-row matrix, the lever-less handler check and the harness's `nolever` arm go red. `config_flow.py:1921`/`1922 LINE_REVERT` drop the `when=`: the options-page check goes red on the `none` and `dhw_switched_off` arms. `power_guard.py:140 GUARD_OFF` drops the lever check in `update`: the lever-less handler and pure-guard checks go red; `power_guard.py:141 CONST_SWAP` (`return True`) is killed by the pure-guard check `a lever-less guard reports no change and never engages on crossing projections`. `power_guard.py:102 CONST_SWAP` (`lever` defaulting False) is killed by `a GuardState built without the flag has a lever`. The `power_guard.py:102 CONST_SWAP` proof ran at the head; the other `features_actuation.py` proofs at 4bc4ba1bfc (the head adds one check); the `config_flow.py` proofs at 0d3353e290. `config_flow.py:1659 STMT_DEL` is rule C (it deletes the whole `_OPTION_FIELDS` statement), listed for completeness, not counted.

## Null control

At 11c99c9baa: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` printed `CLAIMED config_flow: 2 leaves moved` (`peak_guard_enabled`, `peak_guard_margin_kw`: present on one side only), `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0. That is the null for the claim-file resolution: had main's five `coord_*` claims been kept, they would be stale against main (none of them moves between main and this head); had the `config_flow` claim been dropped, its two leaves would print as unclaimed drift.

- **Peak-tariff rows, base vs old head vs head.** The 16 rows as a standalone script (the check's body, same expectations), run at each tree:

| tree | failing rows | which |
|---|---|---|
| merge base c9ec8f16b5 | 2 of 16 | tariff off and on, guard on, meter present, no lever: `suppressing` True and `peak_guard_active` True (the original defect); the feed is intact (3 event samples with the tariff on) |
| old head 25b5054fed | 2 of 16 | the same two rows: registered False, 0 event samples with the tariff on (the reviewer's finding); no suppression |
| head (this repair) | 0 of 16 | — |

The other 14 rows pass at all three trees, so the change moves only the lever-less, metered, guard-on rows.
- **Reviewer's probe** `ev/tracker_probe.py` (verdict/4155, `PYTHONPATH=tests/hastub`): old head `ARM nolever registered=False ... after_3_meter_events=(1, 1.5) event_samples_fed=0`; head `ARM nolever registered=True tracker(samples, window_mean_kw) before=(1, 1.5) after_3_meter_events=(4, 5.662) event_samples_fed=3`; null `ARM ecl registered=True ... event_samples_fed=3` at both ends. The merge base read `registered=True ... (4, 5.697) event_samples_fed=3` (reviewer's figure).

- **Failing first.** The head's `tests/config_flow_steps.py` against the merge base's production (a worktree at 4ef23b9b357b with only that script copied in): `FAIL the peak guard's rows render only where the guard has a lever [wrong arms (arm: guard rows shown): {'none': [...both...], 'dhw_switched_off': [...both...]}]`, `1 of 766 checks FAILED`; the four lever arms pass at the base, so the check reads only the lever-less rows. The `features_actuation.py` span imports `has_lever`, absent at the base; the LINE_REVERT proofs above are its revert.
- **Lever arms unchanged.** The survey harness's `ecl`, `number` and `dhw` arms print the same transition calls and the same engaged-vs-quiet diff at the base and the head (`diff` of each arm's two lines with the timestamped evidence cut: `arm ecl: IDENTICAL base vs head`, likewise `number`, `dhw`); `--rooms` gives the same verdicts at both ends.
- **Goldens.** No solve fixture enables the peak guard, so none moves. One fixture moves, `config_flow`: its install has no lever, so its grid_connection render loses the two guard rows (2 leaves, `present on one side only`; 18 lines removed from `tests/golden/config_flow.json`, none added). It is float-free, re-recorded with `golden.py --record --only config_flow` and claimed in `tests/golden/claimed_drift.txt` (the line rewritten for this diff). `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 4ef23b9b357b` at f19a4a3999: `CLAIMED config_flow: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0. That is the owner order's null for this change: no install that leaves the guard's keys unset changes behaviour, and the one options render that changes is the fix itself (the row is no longer offered without a lever).

## Figures

- Delta at `038ad8f9c3`, the scope of `tests/closure.py select --diff 381e25c576ce`: `MODE: SCOPED -- 13 script(s) run, 28 scoped out.` Run with `PYTHONPATH=tests/hastub`: `config_flow_steps.py` `ALL 823 checks PASSED`, `features_surface.py` `ALL 642 FEATURE CHECKS (surface) PASSED`, `doc_claims.py` `ALL 473 checks PASSED`, `deployment_shape.py` `ALL DEPLOYMENT SHAPE CHECKS PASSED`, `harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `arch_score_head.py` `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`, `plan_view.py` then `node tests/card.mjs` `ALL CARD CHECKS PASSED`, `entities.py` under Red checks; `features.py`, `features_plan.py`, `golden.py`, `env_drift.py` left to CI (no production line, no fixture and no `features*` line in the delta). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. Vacuous probe (`vacuous_probe.py --head HEAD --base 381e25c5`): `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- The check's perturbation: a `git archive` copy of `038ad8f9c3` with `translations/nb.json` restored from 381e25c5, `PYTHONPATH=tests/hastub python3 tests/entities.py`: `FAIL nb: the peak guard's description states each lever's condition` (rc 1); at the head the same check reads `ok` for all seven catalogues. The copy has no `.git`, so its git-reading checks (handover, baseline worktree) also fail there; only the nb line is the perturbation's. Each of the three pre-fix texts fails both arms (`ECL110` absent, 1 sentence break against `strings.json`'s 2), read with `git show 381e25c5:<file>` and `json.load`.
- `tests/mutation_table.py --pin-killed` was not run for this delta: it adds no `.py` line outside `tests/`, and prepr reads `the diff adds no unpinned mutation site`. `tests/features_plan.py` is not touched, so the 40-word sentence check has no new text to read.

- At 708f4fce45 (production and these scripts equal at 543558992b), `PYTHONPATH=tests/hastub python3 tests/<script>.py` for the scope's scripts this repair reaches: `features_actuation.py` `ALL 121 FEATURE CHECKS (ACTUATION SEAM) PASSED`, `guard_pins.py` `ALL 506 GUARD PIN CHECKS PASSED`, `arch_score_head.py` `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`, `typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`, `harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `entities.py` at 543558992b `ALL 2926 ENTITY CHECKS PASSED`, `structure.py` `STRUCTURE RATCHET PASSED`. `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 30 script(s) run, 10 scoped out.` The rest is CI's.

- `tests/doc_claims.py` (`PYTHONPATH=tests/hastub`): at f4870237cb `FAIL every options-field gate is a row's or a declared not-user-facing one [has_lever]` and `FAIL a new gated field no row names is red (null control)`, `2 of 461 checks FAILED`; at 9a40f14174 `ALL 461 checks PASSED`, rc 0.
- `python3 -I tools/audit/enumerate.py --self-test --production` at 9a40f14174: `SELF-TEST passed (61 arms)`. `python3 -I tools/audit/enumerate.py d12-installs --markdown` with the row and the generator at f4870237cb: `REFUSE: not separable into axes and control surface: the control level it needs depends on the axes`; at 9a40f14174: `| Live peak guard [7] | needs hot-water tank or heat-curve entity | yes | yes | yes | yes | yes | yes | yes | needs hot-water tank or heat-curve entity | — |`.
- `node tests/md_tables.mjs` at 9a40f14174: `RESULT doc_misrendered_lines=0 count`, rc 0. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`
- `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:3924 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` (the line back to `self._peak_guard = GuardState()`): `PROOF custom_components/heatpump_optimizer/coordinator.py:3924 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`.
- `tests / replay` at f4870237cb (job 147919802448, `ref_ms` 20.76): `owner-2026-10-30-away.json` `cpu_ratio` 614.3 over 589.7, `loop_cpu_ratio` 0.2175 over 0.2154; outside the owed-reds set. Per cycle the diff adds no work: `has_lever` runs once, in the coordinator's constructor, and `GuardState.update`'s added line is one attribute test on a meter event, never on the solve path, so there is nothing to compute once per solve instead. The same lane on other branches' heads on the same fast runner class (`ref_ms` 21-24), from each job's `cycles over` line (`tools/audit/seat/replay_draws.py fetch --ci-runs 40` then `parse`, 27 owner draws): `fix/r11-d12-no-indoor-house` 605.5 (`ref_ms` 23.27, loop 0.2021), `fix/r11-outside-runs-residue` 604.9 (21.71, 0.2036), `fix/r11-recut-dhw-charge-heat` 597.1 (21.09, 0.2014), `fix/r11-reintake-test-barriers` 595.3 (23.40, 0.1934), `fix/r11-d12-clamped-caps` 589.2 (22.15, 0.1883); this branch's two draws 599.0 (0fbcf7c2cd, 23.97) and 614.3 (20.76). On the 30-46 ms classes every owner draw read 531.5-614.0. The figure rises as the ruler falls, and main's own Nightly `slow` lane read 605.5 over the same budget (the `nightly-status` red below), so the excess is the budget against main's code on the fast class; the budget belongs to #4183's lane fix, and this diff does not raise it.
- `tests / replay` (outside the `merge_train.py owed-reds` set, so not answered under Red checks) failed at b2e107edaf on `owner-2026-10-30-away.json: cycle_cost [1 offender(s): cpu_ratio 599.5 over its budget 589.7]` (job 146132605356, `ref_ms` 23.76). It is not this diff's: the diff adds no work to the plan cycle (its production lines are the guard's setup, the options-page `when=` and `GuardState.update`'s early return, none on the solve path), and the lane read the same on other pull requests' heads the same day: #4097 `cpu_ratio` 601.2 (red, `ref_ms` 23.82, a diff touching neither `power_guard.py` nor the guard setup), #4136 569.5 (`ref_ms` 46.57), #4153 545.4 (`ref_ms` 30.66), each the `cycles over` line of that pull request's `tests / replay` job log (`gh api repos/tvofi/heatpump_optimizer/actions/jobs/<job>/logs`). The budget comment in `tests/replay.py` (`COST_BUDGETS`) records owner draws spanning 361.9-480.5, so the lane reads high on main's code on the 23.8 ms runner class.
- The survey's harness `peak_guard_lever.py`, from `handoff-body/r11-d12-survey-p3` 66fcb7282b64 BODY.md Appendix A, committed at `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py` (sha1 182b8ea666bb36a2c8e98e2a857d716fd0a4937a), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py`: base 4ef23b9b357b `RESULT suppressing_published_with_no_effect=1 count` (`effect_nolever=0`, flag True; `effect_ecl=3`, `effect_number=1`, `effect_dhw=2`, each flag True; the dhw arm's first-2 h plan 3.698 -> 0.0 kWh); head `RESULT suppressing_published_with_no_effect=0 count` (`nolever`: flag False, effect 0; `ecl` 3, `number` 1, `dhw` 2 with flag True, as at the base). With `--rooms`: base 1, head 0, the arms as without.
- `python3 tests/structure.py` at the head: `class_excess_loc` 16992 -> 16988, `max_class_loc` 7627 -> 7623, `module_excess_loc` 21670 -> 21667, recorded in `tests/structure_budgets.json`; the rest unchanged.
- `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `config_defaults_compared=98`, `config_ranges_compared=105` (as at the base).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at the head: `ALL 766 checks PASSED`.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 436c55a491 <head>`:

- before, at d54157b08e: `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2469->2470)`
- after, at 708f4fce45 (production equal at 543558992b): `Architecture score: dS +0.0000 NULL`
- `coord_footprint` 2470 -> 2469 (`score.py --diff d54157b08e 708f4fce45`: `dS +0.0006 IMPROVES`); no other metric moved.

`python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`, after recording `class_excess_loc` 16925 -> 16923, `max_class_loc` 7584 -> 7582, `module_excess_loc` 21477 -> 21475 (the two coordinator lines moved).

## Unpinned sites

At 708f4fce45: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py --jobs 3` printed `760 unpinned site(s) of 9057 candidate sites, 759 at the ratchet base 436c55a4913155fc251a3926521774a4dda3fc29`, `pinned custom_components/heatpump_optimizer/power_guard.py:123 GUARD_OFF -- killed by tests/features_actuation.py`, `PIN KILLED: 1 pinned, 0 left unpinned`, null control `power_guard.py:44 NULL_COMMENT` surviving; the entry is `power_guard.py/GuardState.warn_if_dormant.GUARD_OFF.9f7dded8.json`, and the coordinator's `_async_setup_peak_guard.GUARD_OFF.9f7dded8.json` (old text `if why:`, a site no longer there) is removed.

Earlier record:

None of this diff's sites is left unpinned. `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py,tests/config_flow_steps.py --jobs 3` at b4480b9500 printed `971 unpinned site(s) of 8887 candidate sites, 966 at the ratchet base 66f542ec14`, then `PIN KILLED: 5 pinned, 0 left unpinned`, its null control (`coordinator.py:396 NULL_COMMENT`) surviving both drivers, and wrote one `tests/mutation_ledger/killed_by/` entry per site (2d3916f02a):

- custom_components/heatpump_optimizer/coordinator.py:8504 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.9f7dded8.json`
- custom_components/heatpump_optimizer/power_guard.py:67 RETURN_DEL: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/has_lever.RETURN_DEL.558e0e24.json`
- custom_components/heatpump_optimizer/power_guard.py:112 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.dormant_reason.GUARD_OFF.aac03ce8.json`
- custom_components/heatpump_optimizer/power_guard.py:114 RETURN_DEL: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.dormant_reason.RETURN_DEL.e9ce6f22.json`
- custom_components/heatpump_optimizer/power_guard.py:140 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.update.GUARD_OFF.de1e4eb0.json`

`config_flow.py:1922 CONST_SWAP` (the margin's min `0.0` -> `1.0`, a value unchanged from the base on a line this diff rewrote) survives `tests/config_flow_steps.py` and is killed by `tests/golden.py`: `mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow'` printed `KILLED margin_min_swap` and `SURVIVED NULL` (spec sha1 b30cfaf75da8c602240b79336cdd62de10d9b2d3, `{"old": "_number(0.0, 3.0, 0.1, 'kW', slider=True), when=power_guard.has_lever)", "new": "_number(1.0, ...)"}`); the re-recorded `config_flow` fixture still captures the margin row in its seeded render. The stale pin `_async_setup_peak_guard GUARD_OFF 24dbc1db` (old line `if not entity:`) is deleted by hand, as `ci_predict.py` requires.

## Red checks

At `e3bfb10651227e682daea9a5de17a81c7dc70074` (the delta merged with origin/main e6591256e96d), `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3080 ENTITY CHECKS PASSED`, rc 0, the seven new checks `ok`; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc 0. No red is open at this head locally.

Before the merge, at `038ad8f9c3b3fcf48f0bf74f2a02ea92af8e05ff`, `PYTHONPATH=tests/hastub python3 tests/entities.py`: `4 of 3080 ENTITY CHECKS FAILED`, rc 1. All four are main's inherited `tests/features.py keeps the freeze` and its three null controls (`seam home`, `copy`, `copy, aliases`), the same red recorded at 11c99c9baa below; hotfix #4238 repairs it. Not this delta's: the delta does not touch `tests/features.py`. The seven new checks read `ok` (`strings`, `da`, `de`, `en`, `fi`, `nb`, `sv`). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against e6591256e96d`); `PREPR_SKIP_CLOSURES=1` is the round's owner ruling for a scoped run.

At 11c99c9baa (merge of origin/main fdb191b008), `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 31 script(s) run, 10 scoped out.`, `2 TEST SCRIPT(S) FAILED`, rc 1:

- `tests/entities.py` (`4 of 3073 ENTITY CHECKS FAILED`): inherited from main, not this branch. All four are `tests/features.py keeps the freeze` (`tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`) and three null controls failing on that same `lines` refusal. `wc -l tests/features.py` reads 106245 at this head and at origin/main fdb191b008 alike (this branch's six edits there are in-place, `git diff origin/main...HEAD --numstat -- tests/features.py`: `6 6`). Main is red on it at fdb191b008; hotfix #4238 repairs it.
- `tests/golden.py`: the gate ran it with no `GOLDEN_MODE`, which compares against the committed fixtures, recorded in the canonical environment; this host's solve floats move 55 of 56 (`55 of 56 GOLDEN SCENARIOS CHANGED`, `config_flow` the one float-free fixture `ok`). Re-run as the contract requires, `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against fdb191b008`, `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0. Not a CI red.

The other 29 scope scripts passed. `python3 tests/structure.py`: every row `ok`, no breach.

The entries below are the record from earlier heads.

- `arch-score / arch-score`: red at d54157b08e (run 48278932074, job 148222744841), `FAIL: dS -0.0006 WORSENS; unexplained: coord_footprint 2469->2470`, from 4fe8ec7318's `if why:` branch in the coordinator's guard setup. Repaired at 708f4fce45 (`## Architecture score`). Cheaper detector: `tools/audit/archscore/score.py --diff <merge-base> HEAD`, which fixer.md step 17 already requires and which reads the same verdict locally in 57 s (measured at this head); `tools/pr/prepr.sh` does not run it. Process state (b): the detector existed and was not re-run after 4fe8ec7318's repair. No countermeasure is built here: a prepr step would add about 57 s to every prepr run, against one occurrence; the cost test belongs to a root-cause seat (`defect-root-cause.md`).

The entries below are the record from earlier heads.

- `tests / fast (3.14, 2/4)`: red at f4870237cb on `tests/doc_claims.py`'s `every options-field gate is a row's or a declared not-user-facing one [has_lever]` and its null control. Repaired at 9a40f14174 (Head, Figures). Cheaper detector: none. The check reached this branch in dbc8c0e94b, a `ci: merge main` commit that runs no local gate, after the fixer's last scoped run (27a12c4a7f, when the check was not on main), so the first runner that could see the branch's gate meet main's check was CI's fast lane: process state (d), a sound process whose precondition (no such check) changed under it. An edit-time detector would add a doc_claims run (about 3 minutes) to every bot merge for a semantic conflict of this kind; no countermeasure is built.
- `pr-contract / pr-contract`: red at f4870237cb on `FAIL closed: this run's codeql jobs were not listed finished after 600 s`, a CI wait on the codeql jobs, not a body refusal; it re-runs on this head.
- `gate`: derivative, its `Judge this head` step waits on the runs above.
- `tests / mutation`: red at b2e107edaf (job 146131653791), `MUTATION TABLE REFUSED -- 987 unpinned site(s) against 982 at the ratchet base 0718b3c6, 5 of them added by this diff`, the five sites listed under Unpinned sites. Repaired by recording each one's kill in the ledger (2d3916f02a). The cheaper detector is the one that predicted it at the first handoff, `prepr.sh`'s step 6d (`ci_predict.py`), already in every fixer's path at no added standing cost; no countermeasure is built.
- `tests / nightly-status`: inherited, not this branch's. It fails on main's scheduled Nightly `slow` lane (`cycle_cost` replay `owner-2026-10-30-away.json: cpu_ratio 605.5 over its budget 589.7`); unrequired. Owner: #4183.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none









