Fix review: blocked 3d987a7f3f96b3fba12122351ae7bae4a58718fc carry-missing: own-group

bus-nonce: e0f2e7958b3b0ecfce519b1b86e15460

Round 3 of this PR's reviews. This is a delta review (owner 2026-11-09) of `git diff c87d798fb6 3d987a7f3f`, against the round 1 verdict `Fix review: blocked c87d798f… class-open: axis d12 unenumerated` (ref `verdict/4301`). The head measured is `3d987a7f3f96b3fba12122351ae7bae4a58718fc`, from a detached worktree; the PR's live head (REST `pulls/4301`) is the same.

## Block

The d12 block is resolved (Evidence). This block is a carry the body cannot make. fixer.md:293-295 says: "A finding in your own group's seam is built in this PR, not carried. `Carry: <own group>` only names a pending owner or orchestrator ruling, or a split part the approved plan names." fix-review.md step 10 makes an own-group carry that names neither exception `carry-missing: own-group`.

The body's `## Forward-carry` carries two of the round 1 residuals to this PR's own group, `Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER`. It names no ruling and no plan split part for either. Both are tests of this group's own seam, and the first is a D12 matrix row of the approved design:

1. Design matrix row "compressor_modulation, pump_duty_mode ... observe and off write nothing". The only room-source check that touches it (`tests/features_model.py`, "active room source leaves external_heat_active False ...; pump observe writes nothing") reads no actuator write. `tests/features_plan.py`, which the design names for this row and for the combi/hot-water row, still holds no room-source check at this head.
2. The freeze-row pins run on the stored "both" configuration only. The surface-only and flag-only stored slots and the instant kinds are not run through the 17-caller freeze table, and there is no freeze-row zero-release null arm.

Repair owed (either of):
- (a) Add the checks:
  - With a releasing room source in observe mode and in off mode, record the actuator service calls and assert there are none, beside the no-source null arm.
  - Run the freeze table over a surface-only slot, a flag-only slot and an instant kind, each with a zero-release arm equal to the unconfigured install.
  - Give each check its mutant/clean rc pair.
- (b) Name the pending owner or orchestrator ruling, or the approved plan's split part, that each carry belongs to.

The third own-group carry (publishing the six room-source roles as `setup_topology` slots) is routed to #4244 part 2, the split part the body's own scope statement names. It is not part of this block.

## Findings

- Note: root-cause-unanswered: the packet digest lists `tests / coverage-ratchet` failing at this head (`tests / coverage` cancelled, the upstream-cancel pattern the body answered at `01d0862e04` and `c87d798fb6`). The body's `## Red checks` has no line for this head, while `merge_train.py classify` reads `red: none`. Carry: dismissed: classify decides the head's reds, and it prints GREEN with none red

## Evidence

- RESULT d12-block: resolved. Round 1's surviving mutants are each killed at this head by the check written for it (`ev/mutants.txt`, driver `ev/mut_driver.py`; round 1's run is in `ev/round1_mutants.txt`):
  - m4 (`room_source.py:451`, 4 h cap dropped): `features_inputs` rc 1, `FAIL a 10 h observation gap steps the store as 4 h` (`implicit 7.3576, 4h 13.4064, 10h 7.3576`).
  - m7 (`optimizer.py:987`, floor-demand walk sums both columns): `features_model` rc 1, `FAIL two zones: the floor-demand walk ignores upper-only room heat ...`.
  - m8 (`optimizer.py:3594`, `lower_only=False`): `features_model` rc 1, `FAIL two zones: upper-only room heat leaves the slab settlement cap where None leaves it ...` (`none 23.0875, upper 21.0`).
- RESULT emitter-floor row: `slab_shunt` and `valve_upper_direct_slab` are driven through `_propagated_slab` -> `_replay_interval`. Fired moves the slab estimate, and the zero-release arm `==` the unconfigured arm (the null control). m13 (room heat dropped from `_replay_interval`'s replay arguments) fails that check and the 9-argument replay check: `features_model` rc 1, with fired `==` removed `==` unset (24.8126 / 25.5106).
- RESULT delta production lines: the #4295 resolution passes the room heat to the settlement replay, and `6a8e694391` moves `_hybrid_replayed` to read it itself.
  - m12 (room-heat star-arg dropped): `features_inputs` rc 1, 2 FAIL (the interval and settlement replay checks).
  - m14 (`room_kw` forced to (0, 0)): `features_inputs` rc 1, 2 FAIL.
  - The `_start_gap_cost` generator over `(caps, None)` feeds the symmetric `min(capped, uncapped)`, so swapping its order is an equivalent mutant; no check is owed.
- RESULT clean head: `features_inputs` `ALL 143 FEATURE CHECKS (inputs) PASSED`, `features_model` `ALL 249 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/clean_head.txt`). Both match the body's figures.
- RESULT kernels: `cloud-setup.sh --kernels` ran `features_model` and `features_inputs` on SkylakeX, Haswell, Sandybridge and Nehalem, and each printed `red on none` (`ev/kernels_model.txt`, `ev/kernels_inputs.txt`).
- RESULT merges: every first-parent commit from `c87d798fb6` to the head is a merge. Their non-main parents are the fixer's 8 commits: `cf936ccf56`, `a5e62ce633`, `1dad155994`, `6a8e694391`, `594c1f5adf`, `98926de9a9`, `a96ee29a8a` and `a85121f8ec`. `99d5cea938` is main.
  - `git show --remerge-diff` of the inner main merges `09bc56d2ec`, `ae451fee05` and `40325b7d96` shows only the unions the body describes: the room heat on `_hybrid_replayed` plus a new features_inputs check, `_freeze_facts` with both sides, the `entities_pump` `_flag_entity()` rows, and the README, entry_config, card and claim unions.
  - Per production file, the PR's sorted `-U0` change set at the old head equals the new head's, except:
    - `config_flow.py`: an import re-flow, the same symbol set;
    - `coordinator.py` and `optimizer.py`: the #4295 resolution above.
  - No production delta outside this, so no widening.
- RESULT merge: `git merge-tree --write-tree origin/main 3d987a7f3f` rc 0, tree `3ad08a905c` (`ev/merge_tree.txt`). Merge base = origin/main `99d5cea938`.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT paperwork: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (three-dot diff empty).
- RESULT budgets: `structure_budgets.json` moves only down against main (`class_excess_loc` 16547->16426, `max_class_loc` 7468->7449, `module_excess_loc` 21600->21519). `budget_raise_gate.py` prints `RESULT budget_raises=0 count`, and `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- RESULT claims: the claims differ from main by one `config_flow` claim, which is float-free and recorded.
- RESULT CI: `merge_train.py classify 3d987a7f3f --pr 4301` prints `GREEN 3d987a7f3f96b3fba12122351ae7bae4a58718fc pending: none red: none`, rc 0 (`ev/classify_1.txt`). ciproxy `ciproxy/4301-3d987a7f` `VERDICT: PASS` at this head (`MODE: SCOPED -- 39 script(s) run, 3 scoped out`).
- RESULT owed-reds set: `ev/owed_reds.txt`.
- Not re-derived: the architecture score (`dS +0.8875`, per the body), and the body's 4264-leaf `config_flow.json` union figure.
- Prior finding m4 is resolved as above. The other two round 1 residuals are the block.
