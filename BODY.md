A plan that must break the comfort floor now says so. With the fuse guard on, a cold day and a heavy house load,
the live plan fell up to 5.5 °C under the floor and no entity, notice or event said it (finding D6-s6-01, high),
although the option's own help text promises that it does. The solve already computed the figure; only the what-if read it.

**What is published**

- The space and hot-water plan sensors carry `floor_breach_c` (the worst planned shortfall) and `floor_breach_causes`,
  only while a limit is in force on that channel.
- Both only while the mode solves a plan (Auto, Economy). In Comfort, Boost and Off a fixed rule runs, and the figures still
  held are the last solve's.
- One repair notice per config entry and channel above 0.5 K, cleared when the plan recovers, the mode stops solving or the entry unloads,
  in all six languages. Its text names the limit when exactly one is known: the fuse, silent hours, measured capacity,
  a quiet Off window or the pump's mode. For none or several it names none and points at the sensor's list.
- A limit is named only when it held the pump back while the temperature was under the floor, up to the worst step.

**Shape**

- `plan_breach.py` (new, no Home Assistant import) is the one reader of the figures, and owns the 0.5 K threshold and
  the cause. The sensors and `issues.note_plan_breaches` both read `breach_of`, which takes the published payload and
  answers nothing outside `const.SOLVING_MODES`. The coordinator's own solve dispatch reads the same constant, and so do its
  four other mode gates, which each spelled the two modes. The optimizer still computes the figures.
- The hot-water figure was published only under a mode block. A cap or an Off window leaves the same cold tank, so it is
  now published for those too, once one of them is known to be behind it. This is the sibling of the reported defect.
- `features_plan.py`'s P1 check said a partial cap leaves "no tank-floor breach". It passed because the key could not
  exist there: the tank in that cell ends 7.087 K short. The check now asserts that figure.

**Alternatives that lost**: reading `predictive_info` in the sensor and again in the notice (two thresholds, two
readings); one notice for both channels (the remedies and the recovery differ); clearing the notice at its call site when the
mode does not solve (the two sensors would keep the old figure); dropping the figures from the payload (the last solve is
diagnostics detail that other keys of the same dict are published with).

## Review answered

`Fix review: blocked 21b15ccd13` (copy-claimed), point by point:

- **Block 1, `ISSUES` is defined twice**: `tests/validate.py`'s own list is now `FOUND`; it never held a copy of the production mapping.
  `python3 tests/closure.py no-copies` exits 1 at 404749e2ca naming that one symbol, and 0 here. The check lists every shared name in the tree, so none is left.
- **Block 2, the conflict with main**: resolved at 404749e2ca as the union the review tried. `git merge-tree --write-tree origin/main HEAD` exits 0 against d46b45d398.
- **Note, three unpinned guards**: they had no ledger row, because the rows are keyed on the guard's text and this branch changed it. All three are driven and pinned here.
- **Note, lost bot commit**: e3bcf5b88e is merged, so this head is a fast-forward of the pull request branch, and `tests/closures_recorded/tests/entities.py.json` records `rc` 0 again.
- **Note, `tests / closures` unnamed under Red checks**: named there now, with its cheaper detector.

`Fix review: blocked 211b961299` (class-open: `note_plan_breaches` in a mode that does not solve), its one finding and the red it came with:

- **A breach notice never ends once the mode stops solving**: built here, for both notices and both sensors. The reviewer's
  `release_modes.py` reads 2 notices before and 0 after in off, comfort and boost, and the space figure is gone; at the reviewed
  head it read 2 and 2. Economy and auto, its null controls, read 0 both times. The class is the mode axis: every member of
  `const.OPERATION_MODES` is driven by the suite under the fuse, and by `plan_breach_matrix.py` under the fuse, a mode block and an Off window.
- **`tests/doc_claims.py` #4476**, `note_plan_breaches(entry: Any)`: typed with `HeatPumpOptimizerConfigEntry`, under `TYPE_CHECKING`.
- One neighbour is left as it was: a cycle that raises (a price outage past the last price) publishes no payload, so a notice stands
  until the next cycle that completes, as this integration's other repairs do, while the plan sensors go unavailable.

## Head

`b333f8f2d1e4fb6d4f699d9b21f33f243baddfad` stacks this change on #4880's `0869de2783bab260ac8f5e53090296f22b427fad`, which stands on #4845's `60257e5051c01dcb1b026cf63aa7cba0be44a453`, #4855's `3333c94416fe86355faf3857b1c0f17bd2a96e34`, which holds #4907's `f57c260316474246dc3d79bd803565bd04a9ed3b`, and #4843's `08e01e51082af45756d9a969bd28baedcb46fb6f`, with origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`: #4843, #4907, #4855, #4845 and #4880 merge first, and until they do, this diff against main carries their changes too. It is one merge of #4880's head into `d7d852bfa7124cd1335f5a7813936e3e722dc382`, without a conflict, and changes nothing else. No budget value is above main's, no claim file differs from main, and `dev/audit/config/scopes.json` is byte-identical to #4855's.

`d7d852bfa7124cd1335f5a7813936e3e722dc382` merges #4880's earlier head into `ab09cd6f91327353b115a45dff02aad7b3408752`, which holds the live head `e3bcf5b88e1f5cb568eb32442d4b3f0de27f677b`, without a conflict.

`ab09cd6f91327353b115a45dff02aad7b3408752` is 404749e2ca plus the rename in `tests/validate.py`, the merge of the bot commit e3bcf5b88e1f5cb568eb32442d4b3f0de27f677b,
and three ledger rows under `tests/mutation_ledger/killed_by/`. No production line moved since 404749e2ca.

`404749e2ca0d70acabccba9cf092b76d96aae6a4` merges origin/main `9e8d9ab5f87b0ee0675a2e0323313b6158453bba` (v11.0.6) into `21b15ccd13238630bd97901d2f10990994ae23ca`.
One hunk was resolved by hand: the end of `tests/features_surface.py`, where this branch's two sections and main's #4480 section are
both kept whole. The ledger driver merged `tests/structure_budgets.json`. The diff against main is line for line that of
`21b15ccd13` against its own main, except `class_excess_loc` and `recorded_at` in that file.

`21b15ccd13238630bd97901d2f10990994ae23ca` merges origin/main `5edddfc24fb7260b968a935ad02e100433a4824a` into the reviewed head
`03d67b1989bca95a09cb018e8ae6ad550bb2914e`. One hunk was resolved by hand: the end of `tests/features_surface.py`, where this
branch's two sections and main's R12-SEAM-entry-config section are both kept whole. The ledger driver merged
`tests/structure_budgets.json` and `tests/closures.json`. The diff against main is otherwise line for line the reviewed one.

The reviewed head `03d67b1989bca95a09cb018e8ae6ad550bb2914e` merges the authored code head `c13ba7ea31f5d6084e2b9c70264e98cc4acc64f8`.

c13ba7ea31f5d6084e2b9c70264e98cc4acc64f8 (merge base ed93672c04138000de371b57df5c5c09f228bab3; origin/main was d92805c868 at 2026-12-23T19:43Z and merges clean). It merges origin/main into the
reviewed head 211b961299e10cf8beed1e722d907a4c325daa8d and adds the repair. #4860 and #4851 are both merged.
Figures below were taken at 6339f3a2331db1eb75795f73fee191c501c3ecf0 or its parent, unless a line names another head; the commits since hold budget rows and ledger pins.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/plan_breach.py:117 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4999 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:2275 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

The mode check run against the reviewed head's package, merged with main: red, all five modes keep both notices and both figures.

## Unpinned sites

- Pinned here by `mutation_table.py --pin-killed`: `plan_breach.py` line 117, `issues.py` line 18, the solve dispatch and both `_plan_let_go` sites.
- Pinned at `ab09cd6f` by the same command, limited to `--scripts tests/features.py`: `coordinator.py` lines 6423 (`async_set_mode`), 9919 (`_file_lead_predictions`)
  and 9957 (`_predicted_next_room_temp`), all GUARD_OFF. `PIN KILLED: 3 pinned, 0 left unpinned`; the script reads 0 failed on the baseline and 2 or 3 under each mutant, and the comment-only null control survives it. CI named them at lines 6413, 9927 and 9965 of the older head.
- `plan_breach.py` lines 46 and 47, STMT_DEL, survive: the two field annotations of the `FloorBreach`
  TypedDict. They have no run-time effect; `tests/typing_ruler.py` reads them.
- `coordinator.py`, four LINE_REVERT survive: each puts the literal pair of modes back for the constant that equals it.

## Null control

- Guard off: no attribute, no notice. Guard on with every floor held: the attribute reads 0.0, no notice.
- Economy, which solves, keeps both notices and both figures while the limit holds; off, comfort and boost end them.
- A recovered solve clears the notice. A second entry, held or unloaded, leaves the first one's notice alone.
- Goldens: 57 scenarios, no drift against the merge base, the capped `fuse_guard` and `capacity_curve` included.

## Combination matrix (D12)

One whole coordinator cycle per cell at -15 °C; a 16 A x 3 fuse with the house at 10.9 kW; Off window 07:00-23:00; mode auto.
Figures are K under the floor, modulating / on-off compressor. Each figure over 0.5 has its notice, and each names the
column's own limit. "-" is no attribute and no notice.

| zones, valve, hot water | no limit | fuse: room | fuse: tank | mode blocks room | mode blocks tank | Off: room | Off: tank |
|---|---|---|---|---|---|---|---|
| one, none, off | - | 5.5 / 5.76 | - | 5.76 / 5.76 | - | 3.66 / 3.66 | - |
| one, none, on | - | 5.5 / 5.76 | 21.27 / 21.27 | 5.76 / 5.76 | 21.27 / 21.27 | 3.8 / 3.8 | 19.36 / 19.35 |
| one, throttling, off | - | 4.79 / 5.03 | - | 5.03 / 5.03 | - | 3.16 / 3.16 | - |
| one, throttling, on | - | 4.79 / 5.03 | 21.27 / 21.27 | 5.03 / 5.03 | 21.27 / 21.27 | 3.3 / 3.29 | 19.36 / 19.35 |
| two, none, off | - | 6.96 / 7.28 | - | 7.28 / 7.28 | - | 5.3 / 5.3 | - |
| two, none, on | - | 6.96 / 7.28 | 21.27 / 21.27 | 7.28 / 7.28 | 21.27 / 21.27 | 5.43 / 5.43 | 19.36 / 19.35 |
| two, throttling, off | - | 5.82 / 6.31 | - | 6.31 / 6.31 | - | 4.31 / 4.31 | - |
| two, throttling, on | - | 5.82 / 6.31 | 21.27 / 21.27 | 6.31 / 6.31 | 21.27 / 21.27 | 4.44 / 4.43 | 19.36 / 19.35 |

Not run: every slab-shunt cell. `const.TOPOLOGY_SLAB_SHUNT` is recorded as unmodelled and cannot be selected.
Tests in the suite cover one cell per limit and channel, and the on/off compressor under the fuse; the rest is the harness.
The first matrix run caught a defect in this fix (a fuse on an on/off compressor was named as an Off window); fixed and pinned.

## Figures

- 30 mode cells (five modes, six limit and hot-water pairs), 0 bad; with `--every-mode`, which undoes the gate, 18 bad, every cell of
  off, comfort and boost: `python3 dev/audit/harnesses/plan_breach_matrix.py`
- Notices after the mode change, 2 at the reviewed head and 0 here in each of off, comfort and boost: `release_modes.py` (sha1 dd121c916c) from `probe/pre-4879-211b9612`.
- Breaching cells that a surface names, 0 of 4 at the base and 4 of 4 at the head: `v_fuse.py` (sha1 dc5e6dff39) from `handoff/audit-r12-verify-d6-late`.
- Entities that move with the figure, 0 at the base and 1 at the head: `fuse_breach_surface.py` (sha1 3693d0c4ed) from `handoff/audit-r12-find-d6-s6`.
  Its `e2e_*_naming_breach` rows read 0 at both ends: they look for other key names than the ones chosen here.
- 80 cells, 0 bad, 56 with a notice; with `--drop`, 56 bad: `python3 dev/audit/harnesses/plan_breach_matrix.py`
- 99 mutants, 11 survive the D6-s6-01 checks of `tests/features_surface.py` run alone: 4 equivalent reverts, 2 annotations, and 5
  guards that `tests/typing_ruler.py` or `tests/features.py` kills: `python3 tools/audit/seat/mutant_run.py --diff <base>...HEAD`
- 57 scenarios, no unclaimed drift: `python3 tests/env_drift.py <base> --all`
- Budgets paid down, class_excess_loc 16325 to 16318, max_class_loc 7410 to 7406 and module_excess_loc 21469 to 21465: `python3 tests/structure.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff <base>`

Sibling sweep, every key a solve writes to `predictive_info` against its readers outside the optimizer (32 keys):

- closed here: `power_cap_breach_c` and `dhw_floor_breach_c`; `mode_blocked_space` and `mode_blocked_dhw` are read as causes;
- no reader, and no text promises them: `dhw_usage_intensity_now`, `solar_peak_indices`. Diagnostics detail, left alone;
- every other key has a sensor, card or coordinator reader.

## Architecture score

- coord_footprint: this change adds nothing to it (2516 at #4880's head and here). Until #4907 is on main, the diff against main shows its ten statements: they hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, beside the actuation that owns them. They are answered in #4907's own body, and once it is merged this rise is gone from this diff. Measured with the score's own counter at `b669484a`, at #4855's head and at this change's last merge: 2512, 2519 and 2516.

## Red checks

- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / fast (3.14, 3/4)` at the reviewed head: `tests/doc_claims.py` #4476, the untyped `entry`. Repaired; the script is green here.
  Cheaper detector: that script itself, 210 s, which the scoped gate selects for this diff.
- `gate` at the reviewed head: the run that holds that shard aggregates it; the edit-triggered run names no defect, as the review read it.
- `tests / closures` at e3bcf5b88e: `COPY-CLAIMED`, `ISSUES` in `tests/validate.py`. Repaired by the rename. Cheaper detector: `closure.py no-copies`, about 12 s;
  `prepr.sh` runs it, and `PREPR_SKIP_CODE=1`, which this branch's handoffs set, skips it.
- `tests / mutation` at e3bcf5b88e: `ADDED UNPINNED` on the three guards above. Repaired: all three are pinned. Cheaper detector: `prepr.sh`'s
  unpinned-sites step, which had named them.
- `pr-contract` at e3bcf5b88e: the body did not name `tests / closures` under this heading. Repaired by the line above; the check re-reads the body when it is updated.
- `gate` at e3bcf5b88e: aggregates the reds above.

At this head, everything below it included, against origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16174 (main 16227), `max_class_loc` 7312 (main 7380), `module_excess_loc` 21313 (main 21371)), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a` and the D5 and D6 unit count (D5 `s2` 4160 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.

At `ab09cd6f`: `tests/validate.py`, `entities.py`, `doc_claims.py` and `class_ratchet.py`, the scripts the delta since 404749e2ca selects, exit 0,
and so do `structure.py`, `guard_pins.py` and `closure.py no-copies`. The rest of the scoped gate is CI's.

Local: `GATE_SCOPE=auto GOLDEN_MODE=drift` run of `tests/run.sh` on the parent commit, 43 scripts passed, 2 scoped out, `stress.py`,
`harness_headers.py` and `env_drift.py --all` included. 
At the merged head 404749e2ca0d70acabccba9cf092b76d96aae6a4, against 9e8d9ab5f8: `tests/features_surface.py`, `entities.py`, `doc_claims.py`, `class_ratchet.py`, `structure.py`,
`typing_ruler.py`, `guard_pins.py`, `features.py`, `features_plan.py`, `features_inputs.py` and `config_flow_steps.py` exit 0, and so does
`env_drift.py origin/main --all`. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad; with `--drop`, 56 bad.
The other scripts the scoped gate selects were not run at this head; CI runs them.
At the previous merged head 21b15ccd13238630bd97901d2f10990994ae23ca: the 41 scripts the scoped gate selects against 5edddfc24f were run; 40 pass and `tests/harness_headers.py` has one red (next lines),
some of them by `tests/run.sh` in drift mode and the rest directly, `tests/golden.py` through `env_drift.py --all`; `tests/stress.py` and
`tests/harness_headers.py` ran alone. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad, and 56 bad with `--drop`.
`tests/harness_headers.py`: 111 of 112, twice; `sysid_estimator_frontier.py` reads 264 s and 261 s of CPU against its 240 s headroom, while one run
of the script on plain main passed. The harness costs what the box's load makes it cost: two copies of each tree run at the same moment read 269 and 273 s
at this head and 286 and 288 s on main, and run alone 189 s here and 216 s on main, with the same RESULT values. It imports `sysid.py`, `thermal_model.py`
and `presets.py`, which this diff does not touch. CI's own run of the script decides.
The proofs under `## Mutation proof` were not re-taken: the lines they name are unchanged, and their numbers are those of the head they ran at.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


