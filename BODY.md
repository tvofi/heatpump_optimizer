R11-D12-CAUSE-LANGUAGE-POLICY: the approved design (`7c608c8851e74c05e4c6416b3d94b25afd60220e:design.md`, option A) built. Each known failure class renders its own sentence in en, sv and de with digit or entity-id placeholders; an unknown class keeps its English cause behind a fixed "technical detail" mark in every language. Receives acc2eb62 (R11-CLOSEOUT-CLEANUP carry 36) and e1337980 (R11-SEAM-SERVICE-ERROR-KEYS). Refs #3798, which stays open until R11-SEAM-REASON-TEXT-SPLICE (`system_identification_not_armed {reason}`) merges too.

**Brief carries, re-measured at the merge base `025e1231`.** Carry 0 (acc2eb62, from R11-CLOSEOUT-CLEANUP carry 36): built. At the base, `update_failed`, `tibber_auth_failed` and `tibber_fetch_failed` put `str(err)` / Tibber's reason into sv and de (the `{error}`-slot rule red on all three under `## Null control`); at the head the known classes render their own sentence, the raw fallback and `update_failed` are marked, `tibber_auth_failed` takes `{status}`, and the "entity layer's own language" pin (`tests/features.py`, `str(exc)` carries the cause) still passes. Carry 1 (e1337980, from R11-SEAM-SERVICE-ERROR-KEYS): built for this group's share of #3798 (the update_failed, tibber_auth_failed and tibber_fetch_failed `{error}` placeholders; barrier arm 1 red at the base on `update_failed:{error}`, green at the head). #3798 stays open on `system_identification_not_armed {reason}`, owned by R11-SEAM-REASON-TEXT-SPLICE, and closes when that group merges.

**Owner decision (quoted, as the dispatch requires).** Decided by the orchestrator under mandate 6893738184 after the owner stayed silent for more than five minutes; the owner may reverse it before merge. Ledger line "2026-12-10T01:22:42Z DECIDED R11-D12-CAUSE-LANGUAGE-POLICY owner decision -> option A under mandate 6893738184". Verbatim:

> "Ruling (orchestrator under mandate 6893738184, 2026-12-10T01:24Z, owner may reverse before merge): Option A. update_failed, solve_worker_fallback and the tibber_fetch_failed fallback carry a 'technical detail' mark on the untranslated cause text; tibber_auth_failed takes {status}. The en text changes accordingly, and sv/de templates follow the same shape. Options B and C are not taken."

What changes for a user: tibber_auth_failed shows the HTTP status instead of English; update_failed, solve_worker_fallback and the raw tibber_fetch_failed / price_feed_stale fallback say "technical detail" before the English cause in every language; every other price failure, the two store-version cases, the unheld pump write and the six comfort contradictions are a translated sentence.

**Shape (design's table, as built).**
- Price: `price_model.PriceFailure` is a `str` subclass whose text is today's English byte for byte (log, `message`, `str(exc)` unchanged) plus a class: `no_token`, `http_status` (`{status}`), `auth` (`{status}`), `no_prices`, `no_homes`, `network`, `entity_empty`, `entity_no_series`, `raw` (`{error}`, marked). `price_model.fetch_error` classes an exception out of the fetch: `aiohttp.ClientError` or `TimeoutError` is `network`, anything else `raw`, keeping both `except` arms' text and `exc_info`. Keys: `tibber_fetch_failed_<class>` (exceptions) and `price_feed_stale_<class>` (repair, same issue id, same clearing); `issues.set_issue` and `setpoint_check.ConfigNotices.report` gain an optional translation key, default the id.
- `coordinator._raise_price_failed(failure, auth)` maps a failure to its translated error beside `_raise_update_failed`/`_raise_auth_failed`; it needs no coordinator state.
- `solve_gate.async_optimize_now` read only the exact `tibber_fetch_failed` key as "no prices"; every class now keys under that prefix, so it reads the prefix. Without this, a price outage of a known class would have turned Optimize now's "no prices" refusal into "the solve failed" (caught by `tests/features.py` "run_optimization with no usable prices raises a translated operational error").
- Store: `store_version` keeps the mismatch with `{store}`, `{stored}`, `{reads}`; a newer document's sentence is the new sibling `store_version_newer` with `{store}`. Issue id unchanged.
- Pump: `pump_write_ignored` takes `{entity}`, `{observed}`, `{value}`; the prose moves into the template; issue id and clearing unchanged.
- Comfort band: `BandViolation.numbers` (the `:g`/hour strings its message formats) and `.variant` (its code, out-of-band split day/night: six). The two services raise `comfort_band_<variant>` with the first finding's numbers plus `{count}`; the stored-contradiction repair keeps issue id `comfort_band_contradiction` and its clearing, translation key `comfort_band_contradiction_<variant>`. `message`, `describe` and the log keep every finding.
- update_failed and solve_worker_fallback: templates only, marked. `_fail_update_held`'s English fallback became "Error updating data; technical detail: {err}" — a departure from the design's "every `message` keeps its bytes", forced by `tests/entities.py` "every raise that passes a translation key falls back to English its catalogue message states" (step 17: made, then raised here). The log line "Error updating Heat Pump Optimizer: %s" is unchanged. Carry: dismissed: raised here for the reviewer; no later stage depends on the fallback text.

**Class barrier** (bugclasses.json R11-N-untranslated-splice, "barrier not built; owned by the class's fix PR"). Landed in `tests/features_surface.py` beside the existing #3798 rule rather than in `tests/features.py` as the design placed it: that file already holds the class's `{error}`-slot and exception-read rules, so the barrier extends the one mechanism instead of adding a parallel one. Arm 1: an AST pass over every package module refuses a placeholder value that is `str()`/`repr()`/an f-string of a name bound by `except ... as` or a parameter annotated as an exception, directly or through one assignment, unless every language marks that (key, slot) as "<mark>: {slot}"; the allowed set is derived from the marked templates. Arm 2: an sv or de template that is only placeholders and punctuation is refused unless marked. Residue, named: a cause passed through a further call (`_tibber_fetch_failed`'s `reason`) is beyond one hop and is covered by the class drive; prose built by an ordinary function into a template with text of its own is invisible to both arms and covered by the drive's no-letter assertion. `button.py` `system_identification_not_armed {reason}` is a refusal code and stays with R11-SEAM-REASON-TEXT-SPLICE.

**Alternatives.** Design B and C: not taken by the ruling. A `PriceFailure` frozen dataclass instead of a `str` subclass: loses because every reader of the parse functions (`isinstance(parsed, str)`, harnesses, ledgered mutants) compares the failure to its English text; the subclass keeps all of them byte-exact. `issues.note_price_outage` importing `PriceFailure`: refused, `issues.py` is a leaf importing only `const`; the caller passes the repair's key and placeholders. Raising the comfort refusal through `**comfort_band.refusal(...)` kwargs: refused by `tests/doc_claims.py`'s exception census, which must read each key at its raise site; the raise names `f"comfort_band_{found[0].variant}"` instead.

## Head

a015390e93c6eea83495dad35285d8905cef6e04, measured against merge base 025e1231ea06937cd3ccfc1f6f82264e136f9465 (origin/main at the run: 025e1231ea06937cd3ccfc1f6f82264e136f9465, 2026-12-10T03:41Z).

## Mutation proof

The fix's own reverts, `python3 tools/audit/seat/mutant_run.py --probe --diff 025e1231ea06937cd3ccfc1f6f82264e136f9465...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` (every LINE_REVERT the round note's `vacuous_probe.py` lists, plus the variant split, the first finding, the gate and the bridged repair's flag):

- `PROOF custom_components/heatpump_optimizer/coordinator.py:6745 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:6748 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issues.py:53 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:762 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:764 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:767 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:793 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:865 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:876 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:882 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:921 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:936 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/price_model.py:946 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1596 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:990 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:991 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/comfort_band.py:85 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/comfort_band.py:350 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/solve_gate.py:197 RETURN_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issues.py:94 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

Survivors of that probe (it ran on an earlier head of the plan seam script), each now with a killing check, run by hand on a `git archive HEAD` copy with the edit applied and `PYTHONPATH=tests/hastub python3 tests/features_plan.py`:
- `custom_components/heatpump_optimizer/coordinator.py:6737 LINE_REVERT` (`self._tibber_fetch_failed(str(payload), ...)`): red, "a timeout or a client error out of the fetch ... a failed or refused pull reaches the latch with its class (#3798)" (the bare string reaches the latch with no class).
- `custom_components/heatpump_optimizer/coordinator.py:7429 LINE_REVERT` and `custom_components/heatpump_optimizer/coordinator.py:7430 LINE_REVERT` (the contradiction repair's placeholders and key): each red, "a stored contradiction raises its variant's repair under the one issue id, digits and the count (#3798)".
- `custom_components/heatpump_optimizer/price_model.py:847 LINE_REVERT` (an entity with a state and no attributes returns bare English): red, the price drive's "entity state, no attributes" row.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1562 LINE_REVERT` (`hold` passes the prose detail): red, the store/pump check stops in `_not_held` on a string (`hold` is now driven).
- `coordinator.py` `not auth and ...` as `not auth or ...` (the bridging predicate, not drawn as a LINE_REVERT): red, the latch's "auth" row and the pulled refusal.
- `custom_components/heatpump_optimizer/store.py:979 LINE_REVERT` and `custom_components/heatpump_optimizer/store.py:980 LINE_REVERT` (one 3-line call; each alone is a syntax error, so the hunk was mutated whole to pass no digits): red, the store check (`_async_migrate_func` now drives it). `store.py:942` (newer document under `store_version`): red in `tests/finite_boundary.py`, "every store's version mismatch ... (#1740)" (`unsurfaced=['thermal_learning@-1:warned=True,issued=False', ...]`).
- `custom_components/heatpump_optimizer/price_model.py:839 LINE_REVERT` and `custom_components/heatpump_optimizer/price_model.py:873 LINE_REVERT` (the return annotations `-> ... | str`): equivalent mutants, no runtime effect; nothing can kill them and nothing needs to.

Every `custom_components/` change's killing script under every kernel CI draws: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_plan.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

## Null control

A healthy fetch, a loading store, a held write, a working worker and a consistent comfort band raise and create nothing, as at base: `tests/features.py` "null control: a healthy price fetch neither fails the update nor raises the price_feed_stale repair" and `tests/features_surface.py` "null control: a consistent band, and absent weekend and holiday pairs, raise no variant and no numbers" pass at the head. Every log line keeps its English: `tests/features_surface.py` "a newer store and a version mismatch each key their own sentence with digits; an unheld pump write fills the entity id and its two values; every log line keeps its English (#3798)" reads the three log messages byte for byte, and the price drive reads each failure's text byte for byte. No golden fixture moves and neither claim file changes (GOLDEN line in Figures). Unconfigured keys behave as before: no code path reads a new config key.

**Barrier shown to detect.** The head's `tests/features_surface.py` run against base production (`025e1231`): arm 1 red `refused ['coordinator.py:11125 update_failed:{error}', 'coordinator.py:2236 solve_worker_fallback:{cause}']`; arm 2 red `['de.json:apply_schedule_comfort_band_violation', 'de.json:set_temperature_comfort_band_violation', 'sv.json:apply_schedule_comfort_band_violation', 'sv.json:set_temperature_comfort_band_violation']`; the `{error}`-slot rule red on tibber_auth_failed; the price drive stops `AttributeError: 'str' object has no attribute 'price_suffix'` (base producers return bare English). At the head all green. In-run null controls: removing sv's mark from update_failed turns arm 1 red; a restored `{violations}` template turns arm 2 red.

**D12 matrix** (`python3 tools/audit/enumerate.py d12-cells`; reachable axes: price source and auth, the actuated pump write; store and worker setup-independent; every row driven in `tests/features_surface.py`'s R11-D12-CAUSE-LANGUAGE-POLICY block unless named):

| setup | class | surface | tested by |
|---|---|---|---|
| Tibber, prices not covering now | each known class | `tibber_fetch_failed_<class>` | price drive (14 producers) + latch "uncovered" |
| Tibber, prices covering now | each known class | `price_feed_stale_<class>` repair | latch "covered" |
| Tibber | refused token (401, 403 on either query) | `tibber_auth_failed {status}`, reauth | price drive + latch "auth"; `tests/features.py` D10-s1-03 |
| Tibber | network / timeout / other exception | network sentence / marked raw | "a timeout or a client error out of the fetch ..." |
| entity source, covered / not | empty, unconfigured, no series, no usable row | key / repair | price drive entity rows |
| pump space setpoint configured | write not held | `pump_write_ignored` entity + values | store/pump check |
| pump setpoint absent | n/a | none | unchanged code path (null) |
| any setup, `set_temperature` | max_below_target | `comfort_band_max_below_target` | `tests/features.py` climate.set_temperature check |
| `apply_schedule`, weekday | day_window_empty | `comfort_band_day_window_empty` | `tests/features.py` apply_schedule check |
| weekday band | all six variants | both families | comfort drive |
| weekend pair configured / absent | its variants / none | key / none | comfort drive + null control |
| holiday pair configured / absent | its variants / none | key / none | comfort drive + null control |
| stored contradiction | first variant | `comfort_band_contradiction_<variant>` | `tests/entities.py` "a stored contradiction raises a repair issue instead" |
| any | store newer / mismatch | `store_version_newer` / `store_version` | store check; `tests/finite_boundary.py` #1740 sweep over every store |
| any | worker unusable | solve_worker_fallback, marked | barrier arm 1 (key, slot) + `tests/features.py` worker notices |
| any | update_failed | marked + `str(err)` | `tests/features.py` "both refresh wrappers raise a translated UpdateFailed" |
| buffer, secondary heat, mixing valve, DHW, emitters, zones, cooling, optional sensors | n/a | n/a | unreachable: no code path here reads them |

## Figures

- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. Each `RUN` script was run with `PYTHONPATH=tests/hastub` (`tests/features.py` at `069d1a741f`, after which neither it nor any production file changed; `tests/features_plan.py`, `tests/features_surface.py`, `tests/finite_boundary.py`, `tests/doc_claims.py`, `tests/structure.py` and `tests/entities.py` at the head; the rest at `8155119190`, whose production tree is the head's: `git diff --stat 8155119190 HEAD -- custom_components` prints nothing) (`golden.py` under `GOLDEN_MODE=drift`, the two `.mjs` under node): all exit 0 except `tests/guard_pins.py`, which stops at base `025e1231` with the same `KeyError: 'Buffer tank: 35 L'` (`_topology_pins`), so it measures nothing of this diff. Control: the base tree runs `tests/features.py` and `tests/entities.py` green, and the head's reds found on the way (the frozen-file line count, the seam home of the class drive, the refused-token stub, the DST probe's `_not_held` call) were each repaired, not waived.
- `python3 tests/structure.py`: every row at or under budget; re-recorded in commit "Raise a price failure's translated error from a module helper; record the structure gains" (`class_excess_loc` and `max_class_loc` each down 10); `module_excess_loc` at its budget. Control: before the payments the same command printed 5 breaches (`class_excess_loc` +3, `duplication_copies` +1, `max_class_loc` +3, `module_excess_loc` +12, `name_kept_members` +2).
- `python3 tools/audit/archscore/score.py --diff 025e1231ea06937cd3ccfc1f6f82264e136f9465`: `Architecture score: dS +0.0000 NULL` (admissible). Control: with the price key chosen inside `_tibber_fetch_failed` it printed `dS -0.0017 WORSENS (inadmissible: coord_footprint 2478->2481)`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `tests/features.py` diff 8 added, 8 deleted (`git diff 025e1231 --numstat -- tests/features.py`). Control: with the class drive in the surface span the same rule refused `lines: ... 106391 ... above the 106383` and the span's home (plan).
- Barrier domain: arm 1 reads every `custom_components/heatpump_optimizer/*.py` (`_SP_SOURCES`, the AST pass over the package glob); the set of (key, slot) pairs it finds fed by an exception is `[('solve_worker_fallback', 'cause'), ('update_failed', 'error')]` at the head and at base, the two the design names; arm 2 reads every exceptions message and issue description of `strings.json` and `translations/*.json`. Both are R.check rows of `tests/features_surface.py`, run at the head (green) and at base (red, quoted under Null control).
- Class drive domain (`tests/features_plan.py` span "R11-D12-CAUSE-LANGUAGE-POLICY"): 14 price producers covering 8 classes plus 4 exception types for the network arm, 3 exceptions through the fetch's `except` arms, 5 gate keys, 3 repair producers (store newer, store mismatch through `_async_migrate_func`, pump), 8 comfort cases (6 variants on the weekday band, a weekend and a holiday pair) in 2 families each. The enumerating rule for the price classes is `price_model.PriceFailure`'s constructor sites (`grep -n "PriceFailure(" custom_components/heatpump_optimizer/price_model.py custom_components/heatpump_optimizer/coordinator.py`); every site's class is in the drive.
- `#3798` sites in this group's ownership, enumerated by `grep -rn "translation_placeholders\|placeholders=" custom_components/heatpump_optimizer/*.py` at the merge base: update_failed, tibber_auth_failed, tibber_fetch_failed, price_feed_stale, solve_worker_fallback, store_version, pump_write_ignored, set_temperature/apply_schedule comfort refusals, comfort_band_contradiction: closed in this diff. `supply_hold.py` `{mode}` from `pump_mode.ModeCapability.label` (hard-coded English "Cooling", "Heating", ...): a distinct finding, under Forward-carry. `button.py` `system_identification_not_armed {reason}`: R11-SEAM-REASON-TEXT-SPLICE. Every other site passes an entity id, a number or a code (barrier arm 1 green over all of them).
- Supply-hold label check: `grep -n 'label="' custom_components/heatpump_optimizer/pump_mode.py` prints the English labels; `grep -n '"mode": .*label' custom_components/heatpump_optimizer/supply_hold.py` prints the two splice sites.

## Red checks

- `tests / mutation`: predicted red by `tools/pr/prepr.sh`'s ci-predict step, because the sites listed under `## Unpinned sites` are added with no ledger disposition yet (and three pins keyed on lines this diff rewrote were removed). Each site is killed by `tests/features_plan.py` (the probe's PROOF lines under `## Mutation proof`), so `mutation-autofix` pins them under `killed_by` (`ci-autofix.md`). Cheaper detector: the one that caught it, `prepr.sh`'s ci-predict (about 55 s, locally, before the push); none cheaper exists, and the remaining step is the bot's pin commit, not a repair.

## Forward-carry

- `supply_hold.py` passes `pump_mode.ModeCapability.label`, a hard-coded English name (`pump_mode.py` `label="Cooling"`, `"Heating"`, `"Hot water only"`, ...), as `{mode}` into the sv and de text of `pump_mode_cooling` and `pump_mode_cooling_kept` (#3798's class: untranslated text spliced into a translated template). The design routed it here as a fixer confirmation; it is not this group's price, store, pump-write or comfort seam. Measured by the two greps in Figures; null control: the `{mode}` slot's value is a Python literal, not a state or an entity id, so no language but en renders it in its own words. Carry: R11-SEAM-REASON-TEXT-SPLICE

## Friction

none

## Unpinned sites

Each is killed by `tests/features_plan.py`, so `mutation-autofix` pins it under `killed_by`. A hand mutant ran on a `git archive HEAD` copy with the edit applied (`PYTHONPATH=tests/hastub python3 tests/features_plan.py`: rc 1 mutated, rc 0 at the head):

- `custom_components/heatpump_optimizer/comfort_band.py:85 GUARD_OFF`: PROOF line above.
- `custom_components/heatpump_optimizer/comfort_band.py:87 RETURN_DEL`: hand mutant red: "each comfort contradiction ... keys its variant in both families".
- `custom_components/heatpump_optimizer/comfort_band.py:350 RETURN_DEL`: hand mutant red: the comfort row and "a stored contradiction raises its variant's repair" (its `CONST_SWAP` also PROOF above).
- `custom_components/heatpump_optimizer/comfort_band.py:355 RETURN_DEL`: hand mutant red: the comfort row and "a stored contradiction raises its variant's repair".
- `custom_components/heatpump_optimizer/coordinator.py:6755 BOOLOP`: hand mutant red (`and` to `or`): the latch's "auth" row and the pulled refusal.
- `custom_components/heatpump_optimizer/coordinator.py:11122 GUARD_OFF`: hand mutant red (`_raise_price_failed`'s `if auth:`): "the outage latch ..." and "a timeout or a client error ...".
- `custom_components/heatpump_optimizer/price_model.py:731 RETURN_DEL`: hand mutant red (`PriceFailure.__new__`): the price drive stops on its first row.
- `custom_components/heatpump_optimizer/price_model.py:736 RETURN_DEL`: hand mutant red (`price_suffix`): "the outage latch ..." and "a timeout or a client error ...".
- `custom_components/heatpump_optimizer/price_model.py:740 GUARD_OFF`: hand mutant red (`price_placeholders`' raw guard): the same two rows.
- `custom_components/heatpump_optimizer/price_model.py:742 RETURN_DEL`: hand mutant red (`price_placeholders`' return): the same two rows.
- `custom_components/heatpump_optimizer/price_model.py:748 RETURN_DEL`: hand mutant red (`fetch_error`): the network rows stop on `None`.
- `custom_components/heatpump_optimizer/price_model.py:793 RETURN_DEL`: hand mutant red: the price drive (its LINE_REVERT also PROOF above).
- `custom_components/heatpump_optimizer/solve_gate.py:197 RETURN_DEL`: PROOF line above.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
