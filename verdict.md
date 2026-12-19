Fix review: blocked 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1 mutation-vacuous: room_source.py:551 coefficient clamp, room_source.py:519 decay-time clamps and TAU_RANGE_H, process_plant.py:194 all-to-any zone predicate survive tests/features_inputs.py and tests/features_surface.py

bus-nonce: 3550f2d786c303366079bbcadf986cf1

## Block

This is the first review round of #4349. I measured at head 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1 against merge base 734967f4b4c46e93318711bd9c53f6f3cd439a50. My own mutant driver (`ev/mut.py`, a reviewer-built instrument, output in `ev/mutants.txt`) ran 20 mutants, one at a time, against the check the body names for each site. These 7 survived (rc 0):

- `room_source.py:551` CLAMP_DROP, the clamp on the learned coefficient's update in `fold_coefficient`. The update is replaced by `coeff = coeff + COEFF_ALPHA * ((mxz - mx * mz) / var - coeff)`, and `tests/features_inputs.py` stays green. The clamp is not equivalent. `ev/clamp_demo.txt` loads a window whose regression slope is -2 kW/K (variance 25 K², over the spread gate). At the head `fold_coefficient` gives coeff_kw_per_k 0.005. Under the mutant it gives -0.024, and `learned_spec` then hands that negative surface coefficient to the estimator: a negative release and negative stored heat. A noisy residual can produce a negative slope, and nothing in the tree drives the clamp.
- `room_source.py:551`, lower bound only: `COEFF_RANGE_KW_PER_K = (-1e9, 2.0)`. Survives for the same reason. The upper-bound mutant (`(0.005, 1e9)`) is killed, but only by the store round-trip check, which reads the same constant in `_restore_learned`. The fold's clamp is not what kills it.
- `room_source.py:519`, inner CLAMP_DROP: `_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H)` → `dt_h / math.log(x0 / x1)`. Survives. This is not equivalent. When the surface cools by less than about 0.5 % over a 15-minute interval, the target goes above 48 h, and a step then moves tau by 5 % of an unbounded target. The check "learned decay time converges ... from x0.5, x2 and both clamps" starts tau at 0.25 h and 48 h. Its fixture is an exact exponential, so every target is exactly 10 h and the clamp never binds.
- `room_source.py:519`, outer CLAMP_DROP: survives. This one is likely equivalent. A convex step between an in-range tau and an in-range target stays in range, as long as every stored preset's `tau_h` lies within `TAU_RANGE_H`. I did not check that for `other-stored`. It is listed here because the brief asks for every survivor. A triage or a deletion settles it.
- `TAU_RANGE_H = (0.25, 1e6)` and `TAU_RANGE_H = (1e-6, 48.0)`: both survive. That means neither the fold's clamps nor the store's range-drop of `decay_hours` is driven at either bound.
- `process_plant.py:194` `all(spec.zone == "lower" ...)` → `any(...)`: survives `tests/features_surface.py`. The check "#4244 part 2: a room source's kind key places the room heat source" covers only single-slot cells. It has no cell with two slots, one lower and one upper, which the head hosts at `upper_zone` and the mutant at `lower_zone`. This is a reachable D12 zones-axis row the body's matrix does not list.

The body's `## Mutation proof` probes deletion and revert sites only. None of these clamps or this predicate is in it. Under `## Unpinned sites` the body hands `CLAMP_DROP` sites to mutation-autofix. That lane pins only killed mutants, and survivor triage is never automated (`ci-autofix.md`), so these sites stay open after merge. Each one needs a check that fails on it, for example:

- a window with a negative slope that asserts the coefficient stays at 0.005;
- a slowly cooling interval that asserts the tau target is clamped to 48 h;
- a two-slot mixed-zone plant cell that expects `upper_zone`.

The alternative is a `survivor_triage` entry with an equivalence argument (the outer tau clamp).

## Evidence

- RESULT mutants (`ev/mutants.txt`, 20 run): 13 KILLED, 7 SURVIVED (listed under ## Block). Killed:
  - coefficient update deleted: "learned coefficient and house scale both converge from a misset start";
  - coefficient range upper bound: store round-trip check;
  - tau update deleted: "learned decay time converges";
  - entered coefficient learns, and entered decay learns: the null control. Both are killed by "an entered misset coefficient is never folded" and by the "D12 matrix: 168 rows" check;
  - `learned_spec` ignored;
  - `_restore_learned` dropped, and `_dump_learned`'s merge dropped;
  - zone-weight guard off, one-releasing guard relaxed, min-excess guard off;
  - plant lower host off, and plant `"lower_zone" in places` off.
- RESULT head checks (`ev/head_tests.txt`): `tests/features_inputs.py` "ALL 155 FEATURE CHECKS (inputs) PASSED"; `tests/features_surface.py` "ALL 824 FEATURE CHECKS (surface) PASSED".
- RESULT harness: `dev/audit/harnesses/room_source_learned_coeff.py` reproduces every convergence figure in the body's `## Figures` at this head: k 0.0800 from x0.5, x2 and preset; scale 0.9998 / 1.0002 / 1.0000; null arm 0.7887 with k unlearned; tau 10.0001 h over 595 samples; forced flag k 0.0501 / 0.0644; slopes -0.000001 and -0.001991. This harness is the fixer's. The design (line 62, D3b) names the fixture requirement, "from a misset start (x 0.5, x 2) the fixture must converge on both coefficient and house scale", which this harness and the in-tree check satisfy. No finder harness exists: the request came from an outside contributor.
- RESULT null control (`ev/store_null_check.txt`, reviewer-built):
  - With the coefficient entered, `specs` gives coeff_learned False; with decay entered, tau_learned False.
  - A slot with entered decay 6 h decays a 20 kWh record over 5 h to 8.692 kWh (= 20·e^(-5/6)), whether or not the record carries a learned tau of 10 h.
  - The two null-control mutants are killed (above).
- RESULT older store: a part-1 record (no learned keys) restores without error on every input combination, with the learned fields unset (stored 12.1306 = 20·e^(-5/10), preset tau). `store.admitted("room_source", ...)` gives True for the part-1 record and the learned record, and False for an out-of-range record (coefficient 9.0, decay 100 h), whose learned fields `_restore_learned` also drops. Store version `STORE_VERSION` is unchanged; the change is additive keys only.
- RESULT process view: the in-tree cell "no source, two tank" reads host `None`. With no `room_source_*` key, `room_source.specs` is empty and `_add_hosted` reduces to the base's predicate. The body's 182-cell byte-identical dump is a scratch probe. I did not re-run it.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`). It reads deletion and revert sites only, which is why it misses the clamp survivors above.
- RESULT merge: `git merge-tree --write-tree origin/main 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1` exit 0 (tree 4411d0e12b). origin/main is b284abb1 (`ci: record nightly kills`). No conflict.
- RESULT stress line: the diff does not reach the swept solver.
  - The timed region is `tests/stress.py:1244-1261`: `optimizer.optimize(inputs=solve_inputs(...))` between the `time.process_time()` reads that feed `sweep_solve_ms`. The check is at `tests/stress.py:5692`.
  - Importing `heatpump_optimizer.optimizer`, `.presets` and `.thermal_model` loads neither module (`ev/stress_reach.txt`: "room_source loaded: False process_plant loaded: False").
  - `process_plant.py` reaches stress only through the import closure, which is why `tests/closures.json` was re-recorded.
  - The stress A/B ref `stressab/4349-5a0fe7e3` had not landed by the end of this review.
  - The ciproxy RESULT's single failure, "the sweep as a whole costs what it has always cost" at 68.91x against a 68.54x budget, is therefore environmental and not this PR's.
- RESULT CI:
  - `merge_train.py classify 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1 --pr 4349` printed `WAIT ... pending: gate red: none` on every poll from 02:49 to 03:04 UTC.
  - The ciproxy ref `ciproxy/4349-5a0fe7e3` reads run.sh rc=1 with only `tests/stress.py` failing (above). Self-tests, structure, policy_lint, brief_lint and no-copies are at rc 0.
  - This verdict is blocked on tests, not on CI.
- RESULT budget raise: `tools/policy/budget_raise_gate.py --base 734967f4 --head 5a0fe7e3 --pr 4349` reads three structure raises of +1 against the current merge base: `class_excess_loc` 16413→16414, `max_class_loc` 7443→7444, `module_excess_loc` 21495→21496. The body quotes 16415→16416 / 7445→7446 / 21508→21509 against its older base 88f91c73b8. The deltas agree; the absolute figures are stale.
  - Mandate 7761231887 is a comment by tvofi on #3394, created 2026-12-16T06:14:04Z and never edited. It grants scope all until 2027-01-15T06:14Z. No revocation was found on #3394 or #201.
  - The cost is one coordinator call line at the residual's only site. I found no payment the body missed. I did not run my own payment search beyond the body's list.
- RESULT design check: design note `design/r11-outside-wood-masonry-heater` at ce705debc4, line 62 (D3b) and section 8 (line 151, part 2's scope: folds, store fields, convergence tests, the curve-tracker and sysid carry). Each item is in the diff or in the body's `## Forward-carry`.

## Findings

none beyond the block.
