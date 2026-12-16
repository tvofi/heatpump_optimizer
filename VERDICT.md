Fix review: merge 2002990e68daf6366bcc1738d538adaa8a83ad30

bus-nonce: 0c069eaa936c3d86bf03149b17164253
pending-ci: gate

## Scope

Round 1, full review (no prior reviewed head). Head measured: `2002990e68daf6366bcc1738d538adaa8a83ad30` (`ev/HEAD.txt`), the head the body names; the authored code head `819c6f5278` plus the orchestrator's automatic main merge `b151a6cd9e` (origin/main `fdd6a273a1`) and the delivery row. Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 2002990e68` exits 0, no conflict (`ev/merge-tree.txt`).
- RESULT card suite at the head: `node tests/card.mjs` (after `tests/plan_view.py`, rc 0) prints `ALL CARD CHECKS PASSED`, 17 `COP-SOURCE-CARD` lines (`ev/card_head.txt`).
- RESULT surface seam at the head: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 690 FEATURE CHECKS (surface) PASSED`; both new checks `ok` (`ev/features_surface_head.txt`).
- RESULT null control, sensor: the head's `tests/features_surface.py` over the base `sensor.py` (merge base `fdd6a273a1`) prints `1 of 690 FEATURE CHECKS (surface) FAILED`: the learning-off check fails with the base rows quoted in the body (`none` (False, None, 'measured_power_entity'), `electric_only` (False, 2.4, 'heat_meter'), ...), and the learner-on null control passes (`ev/null_sensor_at_base.txt`).
- RESULT null control, card: the head's `tests/card.mjs` over the base card prints `14 CARD CHECK(S) FAILED`, all 14 `COP-SOURCE-CARD`, none other; the three the body says pass at the base pass (`ev/null_card_at_base.txt`).
- RESULT mutation proof, sensor (hand mutants in a `git archive` copy, killing check `tests/features_surface.py`): `native_value` -> `return super().native_value` KILLED; the `_waiting_for` learning-off guard and its `return None` deleted KILLED; each fails the learning-off check for the stated reason (a stale latch 2.4 shown; the perpetual wait restored) (`ev/mutants_sensor.txt`).
- RESULT mutation proof, card (hand mutants, `tests/card.mjs`): basis gate `if (true)` KILLED 14; learning-off branch `if (false)` KILLED 7; `&& !c.alarm` dropped KILLED 1; `cop_map_learns` reason reverted KILLED 8; stated value -> `"—"` KILLED 6. All five match the body's counts. Reviewer-added mutant `c.basis !== "map"` -> `!c.basis` KILLED by the null control's unknown-basis row (`ev/mut_c_*.txt`). Three runs ended rc 137 (the host's memory limit under seven parallel runs) after their FAIL lines printed, so their kill is read from those lines.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT card drift: `node tests/card_drift.mjs fdd6a273a1` prints `card_drift: identical in all 50 states` (`ev/card_drift.txt`). No golden or claim file, `VERSION`, manifest or `RELEASE_NOTES.md` is in the three-dot diff.
- RESULT structure: `python3 tests/structure.py` at the head prints `ok module_excess_loc 21596 <= 21596` and `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). The body's 21581 -> 21580 is at the authored code head against `e5dc864180` (`git show 819c6f5278:tests/structure_budgets.json` reads 21580, `e5dc864180` reads 21581); after the main merge the file moves 21597 -> 21596 against `fdd6a273a1`. Both are a fall of 1, matching `sensor.py`'s +11/-12 at the head (`git diff --stat fdd6a273a1 2002990e68 -- custom_components/`). A decrease is no raise, and the -1 comes from the line count of the edited docstring and comment, which removing the change takes away.
- RESULT wiring, re-read at the head: `_learn_measured_cop` (`coordinator.py:5295`) sets `refusal = COP_REFUSED_LEARNING_OFF` whenever `learns_cop` is false, it runs on every learn interval (`coordinator.py:5774`), and `cop_refusal` is published from it (`coordinator.py:7769`). The heat-counter span close (`_async_learn_heat_span`) writes the refusal only when `close.cop`, which needs `clean["cop"]` (= refusal is `span_open`), so with learning off it does not overwrite the code. `ModelStatusSensor` publishes `cop.basis` from `cop_basis` and `cop.cop_refusal` (`sensor.py:2099-2106`), which the card reads.
- RESULT D12 matrix: the body's enumeration rule (the read sets of `copState`/`copReading` and `ObservedCOPSensor`) re-read at the head: neither reads a buffer, secondary-heat, mixing-valve, control-surface, emitter, zone or cooling key. The reached axes (COP source, meter class including the COP-sensor source, DHW present and absent) each have tested rows in both suites, plus the null control (nameplate unchanged, card drift identical in 50 states).
- RESULT forward-carry: the body's `## Forward-carry` is `none`, and no finding of the body defers work.
- RESULT owed reds: `tests / mutation` (owed-reds set) is red at this head with `ADDED UNPINNED custom_components/heatpump_optimizer/sensor.py:1783 GUARD_OFF` and `MUTATION TABLE REFUSED -- 484 unpinned site(s) against 483` (`ev/ci_mutation_tail.txt`). The body's `## Red checks` answers it: predicted by `ci_predict.py` before the push, repaired by `mutation-autofix` (ci-autofix.md), and the site is killed by `tests/features_surface.py` (re-proved above by deleting the guard).

## Findings

- Reviewer's hand mutant `watched: false` -> `watched: true` on `copState`'s learning-off map return (`heatpump-optimizer-card.js:13614`) survives `tests/card.mjs` (`ev/mut_c_tone.txt`): under it the learning-off COP row draws a full model bar (`healthModelRow` share 1) beside words saying nothing is learned. The added value 0 is correct and the five pinned card mutants are killed, so it does not block; one assertion on the row's bar width would pin it. Carry: dismissed: the added literal reads correctly at the head and no driver draws JS mutants; a test pin of the bar width is optional hardening, not a defect.

## CI

- RESULT classify: `python3 tools/audit/seat/merge_train.py classify 2002990e68daf6366bcc1738d538adaa8a83ad30 --pr 4282` read WAIT from 18:47Z to 19:17Z, last line `WAIT 2002990e68daf6366bcc1738d538adaa8a83ad30 pending: gate red: none` (`ev/classify.log`, `ev/classify.out`); the relay posts this verdict once CI is green at this head. The review packet's `head-ready` refusal is the GraphQL read of the live head; the head was re-read over REST (`pulls/4282` `.head.sha` = `2002990e68`) at 19:09Z.
