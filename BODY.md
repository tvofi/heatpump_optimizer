Main's Nightly `nightly-ha (floor)` went red on `a4:bridged` and `a4:recovered`, both naming `button.heat_pump_optimizer_learning_finalize_debug` (run 50715060230, job 156494834904, main 924c213a). The cause is in the harness, not the integration.

The seed leaves debug collection off, so the button is correctly unavailable. Its `available` reads `debugger.collector_for(coordinator)`, and the integration never registers a collector on that install. The floor log shows the boot ended with `8 unavailable, 8 of those self-gated` (`entities:none_unavailable_by_coordinator`), and the button was one of them. Then `_async_check_a16` registers a stand-in `DebugCollector` in `debugger._COLLECTORS` while it sizes the diagnostics download. A coordinator publish inside that window wrote the button as available. a16 removed the stand-in and wrote nothing. a4's `before` snapshot (`_a4_records`) therefore counted the button as a published value. The next refresh republished it correctly as unavailable, which a4 reads as "gone" (bridged) and "stuck" (recovered). Whether a publish lands inside a16's window is timing. That is why stable passed in the same run, and floor passed the night before.

The fix: once a16 has restored the registry, it writes every entity of the entry (`_entry_entities`, through `entity_platform.async_get_platforms`). What a16 leaves published is then what production gives.

The brief asked for an integration fix "so the button's availability follows the coordinator like its siblings after a recovery". Measured, the button already does. After every refresh it publishes what its collector gives. The wrong value is the harness-injected one, and it reached `before`. An integration-side change (for example, the button writing itself when its collector changes) would not see a16's direct write to `_COLLECTORS`, so it cannot close this red. The check is not narrowed: no entity is excluded from a4.

Rejected alternatives: ordering a4 before a16 hides the leak and leaves it for the next check that reads published state. Calling `coordinator.async_update_listeners()` at a16's end also runs the integration's non-entity listeners (`notifier.py`'s `_on_update`), a side effect the check does not need.

## Head

d3b96de8bc95cee0429f644faca8d3f9a1f3313b. The floor arms ran at de7757685c96b9df70da19b9bd5df886d323e40a, whose `.py` lines equal this head's except for comment wording (`git diff de7757685c..d3b96de8bc95cee0429f644faca8d3f9a1f3313b -- '*.py'`). Measured against `origin/main` 924c213a2d6e03600657d61062733cbbe2b3d385, 2026-12-21T05:10Z.

## Mutation proof

`mutant_run.py --list --diff 924c213a...HEAD` draws no mutant: every changed `.py` line is under `tests/`. The lines are hand-owed and were mutated by hand.
- `tests/nightly_ha.py` `_async_check_a16`'s `entity.async_write_ha_state()` replaced with `pass`. Killing check: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `FAIL the nightly a16 check leaves no availability its stand-in collector lent  [writes=[True]: tests/nightly_ha.py _async_check_a16 must republish the entry's entities once its stand-in collector is gone]`. Restored, it prints `ok`.
- Real Home Assistant at the floor, the same revert: see Null control, arm (b).

## Null control

The finder's harness is `tests/nightly_ha.py` at the floor (`hacs.json` `homeassistant` = 2025.6.0). This seat cannot pull the image: Docker Hub answered `429 Too Many Requests` and ghcr's blob host is refused by the proxy. So the harness runs through `tools/audit/seat/nightly_ha_local.sh 2025.6.0` (added here). The stand-in fails `hb:positive_control` and `run:exit_status` at every head, base included, because it has no ptrace grant for the py-spy sampler. The a* checks are the ones read.

The race is made deterministic with one scratch edit: `await coord.async_refresh()` inserted after `collector.rows = []` in `_async_check_a16`, which is a real coordinator refresh inside the window.
- (a) base 924c213a, unperturbed: `a4:bridged` ok (51 entities available), `a4:recovered` ok (recovered 51).
- (b) fix reverted + perturbation: `FAIL a4:bridged [last_update_success=True price_feed_stale_raised=True unavailable=['button.heat_pump_optimizer_learning_finalize_debug']]` and `FAIL a4:recovered [last_update_success=True stuck=['button.heat_pump_optimizer_learning_finalize_debug']]`. This is CI's signature verbatim.
- (c) head + perturbation: `a4:bridged` ok (51 entities available), `a4:recovered` ok (recovered 51).
- (d) head, unperturbed, through the landed `nightly_ha_local.sh`: `a4:bridged` ok (51), `a4:recovered` ok (51), `a16:debug_inline` and `a16:debug_capped` ok.

A coarser perturbation (entity writes, or `coord.async_update_listeners()`, inside the window) also trips `button.heat_pump_optimizer_optimize_now` in `a4:bridged`, in both the reverted and the fixed arm (3 of 3 head runs, 1 of 1 revert run). That button's `available` reads `coordinator.optimization_running`, and the read lands while a solve is in flight. The trip comes from that perturbation, not from the fix: arm (c), the faithful refresh, does not show it, and neither does CI's failure. A trace inside the run shows the republish changed exactly one published state, `button.heat_pump_optimizer_learning_finalize_debug: unknown -> unavailable`.

## Figures

- floor arms (a)-(d): `HPO_NIGHTLY_HA_VENV=<venv> bash tools/audit/seat/nightly_ha_local.sh 2025.6.0`, read from the a4 lines before `<<<nightly-ha-json>>>`. The arms differ only by the scratch edits in Null control.
- stub-lane check: `PYTHONPATH=tests/hastub python3 tests/entities.py`, the line `the nightly a16 check leaves no availability its stand-in collector lent`. It reads ok at head and FAIL `writes=[True]` under the hand mutant.
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 6 script(s) run, 38 scoped out` and runs class_ratchet, config_flow_steps, debug_collect, doc_claims, entities and harness_headers. Each exits 0: `tests/entities.py` at the head (ALL 3239 ENTITY CHECKS PASSED), `tests/doc_claims.py` at bb85f06dcf94fb3c4cfb328dc3763ac00a3d2cf0 (ALL 476 checks PASSED; the head adds only a `.sh` change), `tests/harness_headers.py` at a4a20e599acd13309d96bc5013bb991ddfefd4da, and class_ratchet, config_flow_steps and debug_collect at de7757685c96b9df70da19b9bd5df886d323e40a. The `.py` lines differ from the head's only in comment wording.
- run_always: `tests/env_drift.py --claims-only 924c213a` (claims hygiene ok), `tests/closure.py selftest` (ALL 137 closure shrink pins PASSED), `tests/layout.py` (ok).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `tools/audit/seat/selftest_wiring.py --check`: 0 index gaps. `tmp_paths.py --check`: 0 refused. `bare_array.py --check` and `shell_hazard.py --check`: rc 0.
- D12 matrix: n/a. The diff reaches no `custom_components/` or `www/` file.
- archscore: n/a. No production line changed.

## Red checks

none. The red this fixes, `nightly-ha (floor)`, is on main's Nightly and is not in `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`). Root-cause note for the record: the cheapest detector for a check leaking state into a later check is the real-HA lane that caught it. The stub-lane check added here pins this instance's route (a16 republishes) at stub-lane cost.

## Forward-carry

none

## Friction

- `dev/governance/roles/fixer.md`: cost: step 3's finder harness for a `nightly-ha` red needs the Home Assistant image, which cannot be pulled from a cloud seat (Docker Hub 429, ghcr blob host refused by the proxy). `tools/audit/seat/nightly_ha_local.sh` lands here as the recipe, so no seat re-derives it. Carry: dismissed: built in this PR

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
