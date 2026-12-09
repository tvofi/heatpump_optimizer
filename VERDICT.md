Fix review: blocked 00402c88114db946375f1022f359b6ee18fcfa2c class-open: axis d12 unenumerated (e.g. humidity forecast present with a learned defrost derate)

bus-nonce: 9dca0ee5a7a77a0e9b9c25787be414c5

Round 1 (no earlier verdict on #4201).

## Block

- The D12 row "optional entities: humidity forecast present" is claimed pinned by `tests/features_plan.py`'s first heat-price check ("... and a humidity forecast (#4167)"). That row solves with `humidity=92.0` and the default `defrost_derate=None`, and `compute_cop` reads humidity only through the defrost derate (`thermal_model.py` `_cop_law` -> `_derate_factor`). So the row's harness does not move under its own perturbation, which makes it void (`judge.md`), and the row is in effect untested. Reviewer mutant `humidity_none` (in `optimizer.py` `_build_result`, `space_cop=heat_price.space_cops(..., [_step_humidity(h.humidity, i) for i in range(h.n_steps)], ...)` -> `[None] * h.n_steps`) SURVIVED the full `tests/features_plan.py` (driver NULL survived first; `ev/py_mut.log`). It is not an equivalent mutant: with a learned `DefrostDerate`, `compute_cop(2.0, humidity=92)` = 2.695 against 3.0625 with `None` (`ev/humidity_derate_probe.txt`). That is a 14% error in the published space COP, and so in the heat price, on any install that has learned a defrost derate and supplies a humidity forecast. Repair: give the humidity row a learned (or seeded) `defrost_derate` in the frost band so humidity moves the COP, and show this mutant killed.

## Findings

- Survivor `price_rounded_view` (`coordinator.py` `_build_plan_views`: `heat_price.heat_prices(result.prices, c, n, cooling)` -> `heat_price.heat_prices(prices, c, n, cooling)`, which divides the view's rounded price instead of the unrounded `result.prices` the body states) SURVIVED `tests/features_plan.py`. The effect is bounded by the price's rounding over the COP, at most one unit in the third decimal, so it does not block, but nothing pins the body's "unrounded" claim. Add a check with a price whose rounding moves the 3-decimal quotient, or drop the claim. Carry: R11-OUTSIDE-THERMAL-PRICE

## Evidence

- Head: `00402c88114db946375f1022f359b6ee18fcfa2c` (github-actions "ci: merge main" over the fixer's bc93b1fb). Merge base 53a7d0b2c4. The body names bc93b1fb / 47b15796 as heads; the delta to 00402c88 is a merge of main only. `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (`ev/merge_tree.txt`).
- Role diff `git diff $(merge-base)...origin/main -- dev/governance/roles/`: empty.
- VERSION, manifest version, RELEASE_NOTES heading: untouched (three-dot diff empty).
- vacuous_probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Reviewer mutants, `mutant_run.py --spec`, killing check `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` (copy-tree, NULL survived): 12 mutants, 10 KILLED (del_space_row, del_dhw_row, cooling_false, del_dhw_cop, swap_channel_cops, valve_flow_none, dhw_end_of_step, buffer_end_of_step, no_round, combi_guard_off), 2 SURVIVED (humidity_none, price_rounded_view) (`ev/py_mutants.json`, `ev/py_mut.log`).
- Card mutants, `mutant_run.py --in-place --spec`, killing check `node tests/card.mjs` (after `tests/plan_view.py` wrote its payload; NULL survived): 7 of 7 KILLED (seed_off, cfg_true_off, chip_needs_off, save_old_rule, form_old_rule, note_off, fill_guard_off) (`ev/js_mut.log`).
- `tests/features_plan.py` at the head: 180 ok, rc 0, 4m06s (`ev/features_plan_head.tail.txt`). `cloud-setup.sh --kernels` on the same command: ran SkylakeX Haswell Sandybridge Nehalem; red on none (`ev/kernels.tail.txt`).
- Claims: `tests/env_drift.py --all`: NO UNCLAIMED DRIFT, 56 scenarios; NO STALE FIXTURE, 56 (`ev/env_drift_all.tail.txt`). `node tests/card_drift.mjs`: 50 states moved and claimed, which matches the body's 50 (`ev/card_drift.tail.txt`).
- Structure: `tests/structure.py` STRUCTURE RATCHET PASSED. The budget file moves down only (class_excess_loc 16929->16912, max_class_loc 7588->7585, module_excess_loc 21479->21470 at this head), from the `at` / `_float_list` folds of code the diff touches.
- Simulator-law claim: read `thermal_model.py` `_simulate_step_single` / `_simulate_step_two_zone`. The tank is the flow when throttled, else the unvalved precomputed `compute_cop(out, humidity=hums[i])`. This matches `heat_price.space_cops`.
- Forward-carries: R11-OWNER-LANGUAGES, R11-DOCS-SCREENSHOTS-CARD and R11-OUTSIDE-HYBRID-SOURCE-P2 each hold this PR's item in its `carry` on origin/handoff/audit-r11-roster.
- CI: `merge_train.py classify <head> --pr 4201` read WAIT (`pending: gate red: none`, rc 3) on every poll from 18:30 to about 19:40 UTC (`ev/classify_poll.log`, `ev/classify_last.txt`). No red was read at this head. `review_packet.py` refused head-ready because its live-head read uses GraphQL, which this seat cannot reach; classify read the checks over REST.
- Reviewer-built instruments (mine, not the finder's): `ev/py_mutants.json`, `ev/js_mutants.json`, and the derate probe in `ev/humidity_derate_probe.txt`.
