R11-OUTSIDE-HYBRID-SOURCE-P3, part 3a of #4001: the hybrid second heat source's state, its two switches, their store and the three learning-freeze rows. Thanks to @Markus8510 for the request and the detailed description of the boiler setup in #4001.

Group R11-OUTSIDE-HYBRID-SOURCE-P3, the split the orchestrator adopted on 2026-12-11 (BLOCKED.md at aa5ed1231a): P3a (this PR) is state and freeze; P3B (options, D7 refusals, entity reads, interval replay, docs) and P3C (surface) follow. Nothing here is reachable in production: no option offers `hybrid_source_enabled` before P3B, so every check drives the mode by constructed config. Approved design 558aa60aa6, sections 3, 4 and 4a.

- `hybrid_source.py` (new, pure, no Home Assistant import): `HybridFlags` (enabled `True`, manual `False` by default), the per-coordinator `WeakKeyDictionary` side table (`flags_of`, `adopt`, `changed`), the stored record (`payload`, `flags_from`: a missing, non-bool or non-mapping field reads as its default), `availability_reason` (flag AND entity: disabled, manual, cooling, then unmapped = always available, stale, unknown, off) and `freeze_fields`, which fills the `learning_freeze.Facts` fields from the flags and the availability reading, and none with the mode unconfigured.
- `boost.py`: `set_hybrid_source` persists the flags through `store.save_held` beside the session's other held switches, after waiting for `session_restored`; `restore_session` adopts them through `store.load_mapping`. A toggle made while the restore is pending is not overwritten by it (the restore-race check). An unconfigured mode writes and restores nothing.
- `store.DOMAINS["hybrid_source"]`: two flags. `coordinator.async_set_hybrid_source` is the one writer (seam_map `core`); `_freeze_facts` passes the hybrid fields.
- `learning_freeze._ADDITIVE`: `hybrid_source` (ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, METERED_SPACE_HEAT), `hybrid_store_charge` (PLANT), `hybrid_owns_dhw` (TANK_DRAW), ranked after away and away recovery, before the unplanned-charge evidence; CEILING and DELIVERED_RATIO are listed by no hybrid row.
- `switch.py`: "Second Heat Source" and "Second Heat Source Manual Control", created only with the mode configured; strings in `strings.json` and en, sv, de, fi, nb, da; icons in `icons.json` (`mdi:gas-burner`, `mdi:hand-back-right`). README's removal section lists the thirteenth store file, written only with the mode configured.

Design 558aa60aa6 section 6, built as decided under mandate 6893738184 at 2026-12-09T11:15:25Z and **pending owner confirmation**, reversible before this merges: (1) D8 as written: every space-side kind, COMFORT and OCCUPANCY included, idles while manual is on or the availability is unknown or stale (the delivering arm is P3B's, from the interval replay); (2) "turn off the boiler automation" is read as suspending the mode: manual sets the space row and nothing actuates a boiler.

This answers the group's roster carries 3, 4, 9 and 10 (`dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`): the two decisions above and the flow-meter note's D8 re-decision, built as D8 is written; the roster entries stay as they are, and nothing new is carried.

`hybrid_store_charge` stays `False` in this part: its fact is the modelled source charge into a store, which only P3B's interval replay computes. The row and its kind are pinned here; the fact's wiring is P3B's.

Alternatives not taken: the flags on the coordinator as attributes (`coordinator.py` would own another concern; the side-table idiom is `boost.py`'s); a store of its own module with its own restore spawn (a second restore path racing the session's, where the session restore already serialises the held switches); reading the availability entity here (the entity read is P3B's, with its `InputReader` slot; until then a mapped entity with no reading is `unknown`, which fails closed).

## Head

`b0130248dd36a25dffe8029bed9ef701b1e9daa0` merges the authored code head `25e4bf4279681144b69cffd9620d981147ca25e5`.

`25e4bf4279681144b69cffd9620d981147ca25e5` is three commits over the live head `1bd45a369c` (a bot merge of main over `2571f50fa1`), measured 2026-12-12T21:40Z-23:50Z; the merge base is origin/main `ec99a2d6cf`:

- `c19f13833b` merges origin/main `cd983524fb` with this clone's `claimnotes` and `ledgermerge` drivers installed; no hand conflict, nothing resolved by hand.
- `bcfd575c06` records `max_class_loc` 7558 -> 7548 in `tests/structure_budgets.json` (`python3 tests/structure.py --record`; no other row moved, `recorded_at` the merge base). On the merged tree `tests/structure.py` exited 2, `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`; after it, `STRUCTURE RATCHET PASSED`.
- `25e4bf4279` merges origin/main `ec99a2d6cf`, which moved after the first merge: `body_push.sh`'s predictor read `AGREEMENT UNMERGED: HEAD does not merge into ec99a2d6cf23` (GitHub's driverless merge; both sides edit `tests/structure_budgets.json`). This clone's `ledgermerge` driver resolved `tests/structure_budgets.json` (`class_excess_loc` 16837 -> 16834, `module_excess_loc` 21569 -> 21567, main's figures; `max_class_loc` stays 7548) and `tests/closures.json`; no hand conflict. After it `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- The prepr self-test's four failing assertions (ciproxy/4249-1bd45a36 `bc8bcae4`; CI's `governance / instrument-self-tests` at `1bd45a369c`, job 150786322984, `603 passed, 4 failed`, its only failing step) have the same root cause, and the same commit fixes them. `body_push.sh` runs `review_packet.py handoff` before the push, and that refusal set runs `tests/structure.py` on the head merged with main. The self-test's fixture clone is this checkout's HEAD, so the unrecorded improvement refused every lint-passing body push it drives. That push produced each assertion's `fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'`. Reproduced directly, `body_push.sh zz-lint` on a clone of `c19f13833b` with the self-test's body: `review_packet: REFUSE structure: tests/structure.py refuses the head merged with main`, `body_push: REFUSED REVIEW-PACKET`, rc 1; the same on a clone of `bcfd575c06`: `handoff-body/zz-lint ...`, rc 0. #4257's merge-main and update paths are not involved: no assertion that failed drives them, and main itself passes. No test or expectation was edited.

Earlier head: `2571f50fa14161b7f1ff883bd3b77bac89862014` merges the authored code head `50b9cd7de54066ae36efbca66220533b013bb503`.

`50b9cd7de54066ae36efbca66220533b013bb503` adds three commits and one merge to the live head `e59c39ab3cd230d2e07f5833a1b679374e7510af` (a bot merge of main `15612092bf` over `dfc73f28f6`), measured 2026-12-12T16:50Z-18:45Z against origin/main `15612092bf` (the merge base; `git merge-tree --write-tree origin/main HEAD` rc 0). The first commit also rewrote `HybridSourceSwitch.is_on` as one `getattr(flags, self._flag)` read shared by both switches; `python3 tools/audit/archscore/score.py --diff e59c39ab3c` read it `dS +0.0000 WORSENS (inadmissible: computed_attr_access 27->28)`, so the second commit restores `switch.py` byte-identical to `e59c39ab3c` (`git diff e59c39ab3c HEAD --stat` lists only `tests/features_model.py`; the score then reads `dS +0.0000 NULL`). No production line changes in this repair. The third commit drops the check's `pump_signals` import for `replace(c._pump_signals, mode=…)` on the coordinator's own signals: with both `pump_mode` and `pump_signals` imported, `dev/audit/harnesses/features_freeze.py`'s `homes` measured the `R11-OWNER-FLOW-METER-HEAT-P2: the coordinator passes…` span (which the hybrid section sits in) as the inputs seam's, and `tests/entities.py` read `2 of 3073 ENTITY CHECKS FAILED` (the features freeze's seam-home check and its copy null control, whose live arm carries the same seam line); after it `homes` lists no span of `tests/features_model.py` away from `model`. Control: `tests/entities.py` at origin/main `b6d3339453`, whose `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_frozen_budgets.json`, `tests/features.py`, `tests/features_plan.py`, `tests/plants.py` and `tests/entities.py` equal the merge base's (`git diff --stat 15612092bf b6d3339453 -- <those>` prints nothing): `ALL 3073 ENTITY CHECKS PASSED`. The merge brings in repair 1, `5b127c8092` (`handoff/r11-outside-hybrid-source-p3a-4249-repair`, a sibling of `e59c39ab3c` the orchestrator ruled into this work at 17:25Z): it carries the same two checks, so the merge keeps one of each, the six-toggle switch read and the heat, cool and cool+DHW rows with manual, reached through repair 1's `pump_mode` module import and its `mode_observed=True`; `git diff --stat e59c39ab3c HEAD` lists only `tests/features_model.py` (48 added, 6 deleted).

Repair of verdict/4249 `c4f823ba3d` (blocked `dfc73f28f6`, mutant-survives), against each blocking point:

1. `switch.py` `HybridSourceSwitch.is_on` reading `manual`: the check "each hybrid switch writes its own flag…" now reads both switches' `is_on` after every toggle, over six toggles whose flag states include (enabled, manual) = (False, True) twice and (True, False) once, where the two flags differ. Fails on the verdict's mutant and on its converse (the manual switch reading `enabled`).
2. `coordinator.py` `_freeze_facts` passing `cooling=False`: a new check "on a real coordinator the pump's cooling mode reaches the hybrid facts…" sets `coord._pump_signals = PumpSignals(mode=MODES[...])` for heat, cool and cool+DHW on three installs (owner of hot water unmapped; mapped entity not yet read; manual) and reads `_freeze_facts`' two hybrid fields: owner and unread raise their row in heat and nothing in either cooling mode; manual raises the space row in every mode. Fails on `cooling=False`.

The previous verdict's note on the span budgets: besides the blank line, `module_excess_loc`, `max_class_loc` and `class_excess_loc` are paid by condensing two history comments in `coordinator.py` (the capacity-tariff free-kW branch; the what-if's mode block), 16 lines, each keeping its rationale and dropping its version history; the reviewer's restore of both read `FAIL max_class_loc 7574 > 7558 (+16)`.

Earlier heads: `751b441b8f` added this PR's row `dev/programme/delivery/4249.md` over the authored code head `48ffc6d45f`, which merged origin/main `dc0facbae7` into `f0c7536f88` through this clone's `ledgermerge` driver; `dfc73f28f6` re-recorded `tests/closures.json` only. The figures below not re-taken in this repair were measured at `f0c7536f88` and `48ffc6d45f` (2026-12-12T12:20Z and 12:40Z).

## Mutation proof

Killing check: `tests/features_model.py`, its section "R11-OUTSIDE-HYBRID-SOURCE-P3 part 3a". `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, 23 hand mutants, one per decision the diff adds; the driver's NULL mutant survived:

- PROOF av-manual: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-cooling: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-stale: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-unmapped: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF av-off: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF unmodelled-stale: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF owns-dhw-available: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF ff-unconfigured: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF ff-reading-ok: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF from-default: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF changed-keep: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF row-comfort: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF row-dhw-kind: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF facts-wire: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF restore-adopt: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-guard: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-waits-restore: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF set-refresh: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF store-version: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-gate: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-manual-flag: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-manual-read: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF store-domain: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit

Repair proofs, `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --spec <spec> --cmd 'python3 tests/features_model.py'` (`PYTHONPATH=tests/hastub`) at this head, the driver's NULL mutant surviving:

- PROOF switch-is-on-manual: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF switch-manual-read-enabled: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
- PROOF facts-cooling-false: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

switch-is-on-manual: `HybridSourceSwitch.is_on` returning `.manual`; switch-manual-read-enabled: `HybridManualSwitch.is_on` returning `.enabled`; facts-cooling-false: `_freeze_facts` passing `cooling=False`. Each fails exactly one check, the one named in `## Head` for it. Control: the tests at `e59c39ab3c` (`git show e59c39ab3c:tests/features_model.py`) pass switch-is-on-manual and facts-cooling-false (`ALL 178 … PASSED`, the verdict's ev/m1.log and ev/m2.log), and this head's tests pass at the unmutated production (`ALL 179 FEATURE CHECKS (MODEL SEAM) PASSED`). Before the second commit, the same three hand mutants, and `self._flag` replaced by `"manual"` or `"enabled"` in the shared read, each failed one check, and `mutant_run.py --probe --mutant 'custom_components/heatpump_optimizer/switch.py:306 RETURN_DEL'` printed `PROOF … killed by tests/features_model.py`.

The spec (name: mutated site): av-manual, av-cooling, av-stale, av-unmapped, av-off: each guard of `availability_reason` off; unmodelled-stale: `REASON_STALE` out of `_UNMODELLED`; owns-dhw-available: the `reason is None` conjunct of `hybrid_owns_dhw`; ff-unconfigured: `freeze_fields`' unconfigured guard; ff-reading-ok: the `reading.ok` test; from-default: `flags_from`'s enabled default; changed-keep: `changed` overwriting an unset switch; row-comfort: COMFORT out of the `hybrid_source` row; row-dhw-kind: the owns-DHW row on PLANT; facts-wire: the `_freeze_facts` line; restore-adopt: the restore's adopt; set-guard: the setter's unconfigured guard; set-waits-restore: its `session_restored` wait; set-refresh: its refresh call; store-version: `HYBRID_STORE_VERSION` 2; switch-gate: switches created unconfigured; switch-manual-flag, switch-manual-read: the manual switch writing or reading `enabled`; store-domain: the `store.DOMAINS` entry deleted, run with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'` (it survives `tests/features_model.py`).

`python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/features_model.py,tests/finite_boundary.py`: `PIN KILLED: 19 pinned, 0 left unpinned` (null `boost.py:56 NULL_COMMENT` survived both drivers); `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` then prints `507 unpinned site(s) of 9195 candidate sites, 507 at the ratchet base edae518476`. Before the two `--single` closure re-records the same pin run read `3 new unpinned site(s)` and `no recorded closure reaches custom_components/heatpump_optimizer/hybrid_source.py` for each `hybrid_source.py` site.

Fail first: `tests/features_model.py` at the head run against the merge base's production (`git show HEAD:tests/features_model.py` into a base checkout) stops at `ImportError: cannot import name 'hybrid_source'`; the section cannot run without the module.

## Null control

- Mode unconfigured: `_freeze_facts` equals the base's field for field with every hybrid field `False` even with both flags set off their defaults; no switch is created; `set_hybrid_source` writes no store file and `restore_session` creates none (checks "mode unconfigured: the coordinator's freeze facts…", "the two hybrid switches exist only with the mode configured…", "the flags persist across a restart…", row "unconfigured write").
- Goldens: `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against edae518476`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. `python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE`. Claim files: `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing.
- The previous release's state: a store written before this part (no file) restores the defaults, which leave the freeze unchanged on an unmapped install (row "defaults, unmapped": `None`).

## D12 combination matrix

Axes this part reaches (design 558aa60aa6 section 4, rows marked 3 that P3a builds). Each row is a value in a `tests/features_model.py` check of the section above:

| axis, level | behaviour | check |
|---|---|---|
| null: mode unconfigured | facts, switch set and store byte-identical to the base | null checks above |
| switches enabled on/off × manual on/off | off: no freeze ("disabled", "disabled unmapped"); manual: space row raised; disabled wins over manual; manual over cooling; defaults `True`/`False`; each switch reads its own flag at all four states | availability and facts checks; "each hybrid switch writes its own flag" |
| store fresh / predating / unreadable / not a mapping / toggled / manual only | defaults field by field; toggles persist across a restart | "the flags persist across a restart" |
| availability entity absent / on / off / unknown / unusable word / stale | always / available / off, no freeze / frozen / frozen / frozen | availability and facts checks |
| climate: cooling (pump mode cool, cool+DHW) | unavailable, reason `cooling`, no freeze row; manual still raises the space row | availability and facts checks; on a real coordinator, "the pump's cooling mode reaches the hybrid facts" |
| CONF_INDOOR_TEMP_ENTITY present / absent | manual freezes ROOM_AIR and COMFORT on a real coordinator; with the key absent manual still freezes the space kinds | coordinator check |
| CONF_DHW_TEMP_ENTITY present × hot-water flag owner / not owner | TANK_DRAW refused only while owner and available; not owner or disabled admitted | coordinator and facts checks |
| configured key unusable | `<problem>:<key>` wins over the hybrid row (`stale:k`) | freeze-row check |
| Sample.CEILING, Sample.DELIVERED_RATIO | admitted under every flag state: no hybrid row lists either | freeze-row check, "manual, ceiling" |
| language en sv de fi nb da | both switch names in `strings.json` and the six translations | `tests/entities.py`, `tests/features_surface.py` |

Rows of the design's matrix that are P3B's or P3C's (layout and wood refusals, cost entity, interval replay and the delivering arm, `hybrid_store_charge`'s fact, control surface, PLANT under the owner flag, docs/setup.md, card, payload, sensor): not reachable in this part; each is on those groups' briefs (BLOCKED.md aa5ed1231a's split). Carry: R11-OUTSIDE-HYBRID-SOURCE-P3 (P3B, P3C split parts the dispatch names)

## Figures

- At `25e4bf4279`, after the second merge (merge base `ec99a2d6cf`), 2026-12-12T23:20Z-23:50Z: `bash tools/pr/prepr.sh --self-test` `607 passed, 0 failed`, rc 0, the four assertions above each `ok`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `PYTHONPATH=tests/hastub python3 tests/features_model.py` `ALL 180 FEATURE CHECKS (MODEL SEAM) PASSED`, `tests/finite_boundary.py` `ALL 135 FINITE BOUNDARY CHECKS PASSED`, `tests/features_actuation.py` (main's new checks) `ALL 130 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `python3 tests/closure.py select` still `MODE: SCOPED -- 32 script(s) run, 9 scoped out` and `selftest_scope.py select` still `MODE: SCOPED -- 82 step(s) run`. The scoped run.sh and the 81 instrument steps below were not re-run over main's second delta; CI re-runs both at this head.
- This repair, at `bcfd575c06` over merge base `cd983524fb`, 2026-12-12T21:40Z-23:10Z:
  - `bash tools/pr/prepr.sh --self-test`: the merged tree before the record (`c19f13833b`) `603 passed, 4 failed`, rc 2, the four FAIL lines "and pushes a body the lint passes (null control: …)", "and that body's commit names the handoff head … (V147)", "and refuses a body whose carry its group does not hold … (CARRY 11)", "and pushes, saying so, when the roster cannot be read …"; at `bcfd575c06` `607 passed, 0 failed`, rc 0; null control, origin/main `cd983524fb`: `607 passed, 0 failed`, rc 0.
  - `python3 tests/structure.py`: at `c19f13833b` rc 2, `max_class_loc 7558 -> 7548 BETTER`, `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`; at `bcfd575c06` `STRUCTURE RATCHET PASSED`.
  - `GATE_SCOPE=auto ./tests/run.sh`: `MODE: SCOPED -- 32 script(s) run, 9 scoped out`; 34 timestamped `ok` lines and one `FAILED`, `tests/golden.py`, in the default strict mode. Null control on this host: `GOLDEN_MODE=strict python3 tests/golden.py` reads `55 of 56 GOLDEN SCENARIOS CHANGED` at origin/main `cd983524fb` and at the head alike (fixtures recorded in the canonical environment, CLAUDE.md rule 3). The policy's comparison, `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against cd983524fb`, `NO STALE FIXTURE: 56 committed fixture(s)`; run.sh's `tests/env_drift.py origin/main` ok.
  - Instrument self-tests, `python3 -I tools/ci/selftest_scope.py select --base origin/main`: `MODE: SCOPED -- 82 step(s) run`. Each step's `run` text from `.github/workflows/governance.yml` (the `scope` and `launch` steps first, three lanes), `prepr` measured alone above: 81 steps, `TOTAL 81 nonzero 0`.
  - `python3 tests/closure.py selftest` ok (inside run.sh); `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against cd983524fb`); `python3 tests/comment_ratchet.py`: `long_units_base=2265 long_units_head=2265`, `comment_ratchet: OK` (the diff touches no line of `tests/features_plan.py`); vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0`.
  - No production line changes in this repair: `git diff 1bd45a369c bcfd575c06 --stat -- custom_components` lists only what main's merge brings, and `git diff c19f13833b bcfd575c06 --stat` lists only `tests/structure_budgets.json`.

Figures of earlier heads:

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 32 script(s) run, 9 scoped out`. Rule: each script `scope.run` names exits 0 with `PYTHONPATH=tests/hastub` at the head. 24 of them ran under `./tests/derive_closures.sh --scripts-from <the 24> --record-only` at the tree before the closure merge, each `exit 0` but `tests/entities.py`, whose only two FAIL lines were its closure checks (`and still covers every python file of the integration`, `the deployment-shape lane's closure is the whole tracked package`) reading the pre-merge `tests/closures.json`; after the merge `tests/entities.py` prints `ALL 3073 ENTITY CHECKS PASSED`. The other eight (arch_score, arch_score_head, deployment_shape, finite_boundary, features_model, md_tables.mjs, structure, typing_ruler) re-run at the head: each exit 0. The control: the first scope pass, at the merged tree before this seat's fixes, read `tests/entities.py` red (README census, switch icons, the two closure checks) and `tests/finite_boundary.py` red (no hybrid payload), each repaired by a commit named under `## Head`.
- `python3 tools/pr/ci_predict.py --only under-scoped`: before the 24 re-records `UNDER-SCOPED custom_components/heatpump_optimizer/hybrid_source.py: read by 24 script(s) whose closure omits it`; after: `CI PREDICT: no closures, fast, governance or instrument red predicted against edae518476f1`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/finite_boundary.py` before the seed commit: 4 FAIL lines and `KeyError: 'hybrid_source'` (the seed wrote no hybrid store); after: `ALL 135 FINITE BOUNDARY CHECKS PASSED`.
- Production size, `git diff --numstat $(git merge-base origin/main HEAD) HEAD -- custom_components | awk '{a+=$1;d+=$2} END{print a,d}'`: 267 added, 26 deleted (13 files, strings included), inside the brief's ~400.
- The finding's harness: #4001 is a feature request; `dev/audit/harnesses/r11_outside_hybrid_source.py` measures the priced arm (part 2) and reads flat here, since this part prices nothing. Its companion is the section above, red at the base (fail first) and green at the head.

- This repair, measured 2026-12-12T16:50Z-18:45Z, merge base `15612092bf`:
  - `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head: `ALL 179 FEATURE CHECKS (MODEL SEAM) PASSED` (178 at `e59c39ab3c`; one check added, one extended). `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py` at the head: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.
  - Scope over the repair alone, `python3 tests/closure.py select --diff e59c39ab3c`: `MODE: SCOPED -- 16 script(s) run, 25 scoped out`. Over the PR, `GATE_SCOPE=auto ./tests/run.sh` at the second commit `c4a02c7ed0`: `MODE: SCOPED -- 32 script(s) run, 9 scoped out`; it ran 16 of the 32 before the session's 30-minute background bound stopped it, each `ok` but `tests/golden.py`, and the other 16 ran one by one with `PYTHONPATH=tests/hastub`, each exit 0 but `tests/entities.py` (`2 of 3073 ENTITY CHECKS FAILED`, repaired by the third commit, `## Head`). Rule: a script counts once, by its exit code. At the head, the scripts reading `tests/features_model.py` re-ran after the third commit and the merge: `tests/entities.py` `ALL 3073 ENTITY CHECKS PASSED`, `tests/structure.py` `STRUCTURE RATCHET PASSED`, `tests/typing_ruler.py`, `tests/harness_headers.py`, `tests/doc_claims.py` and `tests/arch_score_head.py` each exit 0. The others read no file the later commits changed.
  - `tests/golden.py` in its default exact mode printed `55 of 56 GOLDEN SCENARIOS CHANGED` against the committed float fixtures on this host; the policy's comparison, `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py`, prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 15612092bf` and `NO STALE FIXTURE: 56 committed fixture(s)`. No production file differs from `e59c39ab3c`, so no golden can move by this repair.
  - `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 2 --scripts tests/features_model.py,tests/finite_boundary.py`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against 15612092bf`).
  - vacuous probe (proto/vacuous-probe) with this body: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0`.
  - D12 axes of the two repaired lines, by rule: `grep -nE "config\.get\(|\(config or \{\}\)\.get" custom_components/heatpump_optimizer/hybrid_source.py` returns three keys (mode enabled, availability entity, owns DHW), and `_freeze_facts` adds the pump mode; the coordinator check drives owner and mapped across heat, cool and cool+DHW, with manual as the flag that outranks cooling. No zone, emitter or sensor key is read by either line, so those axes are not reached. No user-facing text changes in this repair.

## Architecture score

- `coord_footprint` 2473 -> 2486: the rise is the new feature's own state and nothing re-homed into the coordinator — the side-table accessors `hybrid_source.flags_of` (1) and `adopt` (2), the store edge `boost.set_hybrid_source` (5), `boost._hybrid_store` (1) and the restore's adopt in `boost.restore_session` (+2), the facts field in `coordinator._freeze_facts` (+1) and the delegate `async_set_hybrid_source` (+1). Measured by `tools/audit/archscore/metrics/footprint.py`'s `measure` at base and head, charged-function lists diffed. Each charged function takes the coordinator only as the key of its per-coordinator state (fixer.md step 17's side-table rule) or as the store's hass and entry; narrowing `_hybrid_store` to `(hass, entry_id)` moves one statement and departs from every sibling store helper in `boost.py`, which take the coordinator.

Architecture score: dS -0.0076 WORSENS, every rise explained above (`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `coord_footprint 2473 -> 2486`)

## Red checks

- `tests / closures` red at `751b441b8f` (job 150642180872): `UNDER-SCOPED: tests/structure.py` and `tests/typing_ruler.py` each read `custom_components/heatpump_optimizer/hybrid_source.py`, which their committed closures did not list. Repaired by `closures-autofix`'s `dfc73f28f6` (`ci: re-record closures`), green there (check run 150681081967). Cheaper detector: `tools/pr/prepr.sh`'s closures step, which reads the same under-scope locally, at about the cost of one `derive_closures.sh --single` per changed script (minutes per run); it is skipped on cloud seats by the owner's ruling (prepr scoped, `PREPR_SKIP_CLOSURES=1`), with `closures-autofix` the standing repair, so the cheaper detector exists and its skip is a recorded decision; no countermeasure is built here.

- `governance / instrument-self-tests` red at `1bd45a369c` (job 150786322984): its `prepr` step, `603 passed, 4 failed`, the four body-push assertions `## Head` names; the root cause and fix are there. Not in the set `merge_train.py owed-reds` prints. Cheaper detector: `python3 tests/structure.py`, which fixer.md step 5 runs before every push and which read the same unrecorded improvement in under a minute; the red came from a bot merge of main (`1bd45a369c`, `ci: merge main`), where no seat runs that check. Main's own push re-measures the budgets, so a merge that moves a budget's figure down is caught at its next push. No countermeasure is built here.

## Forward-carry

none

## Friction

- dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md: stale: its step 4 names `python3 tests/closure.py check`, which takes a required `--in-dir` of recorded closure traces only CI's `tests / closures` job produces; this seat ran `python3 tests/closure.py selftest` and `select` instead and left `check` to CI. Carry: dismissed: CI's closures job runs it on every push of this head

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.



