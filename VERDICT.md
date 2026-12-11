Fix review: blocked 83b46847f888701361375f281b0da48905aa514e class-open: axis d12 unenumerated (e.g. minimum unset x gate-held flow set-point, pump running on its own: learned idle = running draw, uncapped threshold drops every run)

bus-nonce: f4d2a18d9fa1877a0f7bdb8463f795f3

Round: 2 (a later round over the reviewed head ea38194d4fd18fb3a171143bbc639c141f1f2339; scope: delta).

## Block

The previous verdict's block is unresolved. The delta `ea38194d4f..83b46847f8` consists of three main merges plus `97f376f630`, which only lowers the features.py freeze cap. Within the PR's own three-dot diff, the lines under `custom_components/` and `tests/features_actuation.py` are byte-identical to the reviewed head. `review_carry.py` prints `FRESH-REVIEW` only because `tests/features.py` was reformatted.

`draw_range.meter_on_kw` still ends `min(standby, cfg_min) if cfg_min > 0.0 else standby`. So at a configured minimum of 0, which `config_flow.py` accepts (`_number(0, 10, ...)`), a gate-held flow-set-point install whose pump runs on its own learns its idle at the running draw. The threshold is then uncapped above that draw. This is the regression the body itself gives as its reason for rejecting alternative (b).

The body does not answer the block: it neither names this row nor disposes of it.

Re-measured at this head with the previous round's probe (`ev/probe_min0.py`, the reviewer's build, out in `ev/probe_min0_head.out`):
- `min=0.0 learned_idle=2.0 threshold=2.500 2.0kW-run-counted=False`
- `min=0.8 learned_idle=2.0 threshold=0.800 2.0kW-run-counted=True` (control)

The base `12c3eaaad8` read 0.100 at minimum 0, and the run counted there (previous round, `probe/rev-4226-db89c2d2:ev/probe_min0.out`).

What would release the block:
- a bound that holds with no minimum configured, for example learning no raise without a configured minimum, or a bound in the gate learner;
- a `_MS_MATRIX` row that drives `fold` on the flow-set-point surface at minimum 0 with an idle at a running draw, expecting the run to count.

## Evidence

- RESULT: `tests/features_actuation.py` at this head prints `ALL 127 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/features_actuation_head.txt`). The suite passes while the reachable row above is broken.
- RESULT: production and actuation-test diff unchanged since ea38194d4f, so the previous round's mutation results (all semantic mutants killed) still describe this code. I did not re-run them.
- RESULT: `git merge-tree --write-tree origin/main 83b46847f8` gives rc 0 and tree `a0166d1dd4`, so there is no conflict (`ev/merge_tree.txt`).
- RESULT: the three-dot diff leaves `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files untouched.
- RESULT: CI: `merge_train.py classify` prints `WAIT ... pending: gate red: none`, rc 3 (`ev/classify.txt`). The block is on code and does not turn on CI. `review_packet.py` could not read the live head (GraphQL 403 from this session), so I read the head from the REST API instead: `83b46847f8`, state open.
