Fix review: merge 04c503e16b1070a70ddf3be95c398844a4440849

bus-nonce: 672d254758e5e12637353bebf8d55f82
pending-ci: gate

## Evidence

Round: first round for this reviewer seat at this head; full review (the packet reads no --reviewed-head). Measured in a detached worktree at 04c503e16b1070a70ddf3be95c398844a4440849, merge base 6ece58f66ebfe19fca2fc3d76ff3616821c59c79, PYTHONPATH=tests/hastub, OPENBLAS_CORETYPE Haswell.

- RESULT head: the PR's head SHA (REST pulls/4159) is 04c503e16b1070a70ddf3be95c398844a4440849, the one measured (ev/HEAD.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 04c503e16b` exits 0 (tree bea26a89e107), so no conflict (ev/git_checks.txt).
- RESULT roles: `git diff <merge base>...origin/main -- dev/governance/roles/` is empty.
- RESULT version: the three-dot diff touches none of VERSION, manifest.json or RELEASE_NOTES.md.
- RESULT sinks: `heat_curve.publish` writes only through `ecl110_displace_set_topic`, `ecl110_command_topic` and `heat_curve_displace_entity`. These are the three slots `heat_curve.commanded` reads; the state topic is read-only.
- RESULT loader seam: a scout grep of coordinator.py finds `CurveLearner.from_dict` only in `_load_t4b_learners` (4662). That method's two callers, the store load (4611) and the snapshot restore `_apply_learner_payloads` (9353), both pass through the gated line. The other assignments (3698, 9345) build a fresh `CurveLearner()` at bias 0. The bias is read only at 7465 (`async_publish_ecl110_command` feeds `publish`, which has no sink here) and at 9034 (inside the gated tracker).
- RESULT mutation proof: I wrote eight hand mutants and ran each against tests/features_model.py (ev/mutants.txt). Each one fails `the curve learner runs, keeps a stored bias and is offered only where a displace sink exists`, and the wrong cells it names are exactly the ones the mutant should move:
  - load_revert: 8 sinkless BIAS_MIN cells.
  - track_revert: 8 sinkless learning-on cells.
  - row_revert: 16 sinkless cells offered.
  - drop_set, drop_cmd and drop_ent: the cells for the dropped sink.
  - add_state: the 8 state_topic_only cells.
  - ret_true: the 16 sinkless cells.
  - The unmutated head reads `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED`.
- RESULT finder's harness: dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py, the finder's appendix committed verbatim per the body. I copied the head's file into a base worktree and ran it at both ends (ev/finder_base.txt, ev/finder_head.txt).
  - `learned_unapplied_arms`: 2 at the base (nosurf and nosurf_rooms `bias_k=-1.4 applied_k=0.0`), 0 at the head (`bias_k=0.0`).
  - Null `null_offset_applied_k`: -1 at both ends.
  - Perturbation `--learning-off`: 0 and 0 at both ends.
  - The metric moves under its own perturbation, so the finding is not void.
- RESULT vacuous probe (proto/vacuous-probe, --base merge base): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT cheap checks at the head (ev/checks.txt):
  - `env_drift.py --claims-only <merge base>`: `claims hygiene ... ok`.
  - `structure.py`: `STRUCTURE RATCHET PASSED`.
  - `closure.py select --diff <merge base>`: `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`
  - `golden.py --only config_flow`: `ALL 1 GOLDEN SCENARIOS UNCHANGED`.
  - features_inputs.py: `ALL 49 ... PASSED`.
  - config_flow_steps.py: `ALL 767 checks PASSED`.
- RESULT D12 matrix (round note): the reached axes are control surface (7 rows, sinkless state topic included), learning flag, room list, and stored bias at 0 and BIAS_MIN. All 56 cells are driven by the check, which asserts the count. The table matches what the cell asserts.
  - No reached row is missing. `commanded` does not read the target kind, so the persistent kind on a number entity covers persistent.
  - The other D12 axes (buffer, secondary heat, mixing valve, DHW, emitters, cooling, optional sensors other than the room list) are not read by the gate or the tracker. The no-indoor reader path keeps its own matrix in tests/features_model.py `_nl_coord` and tests/features_inputs.py, both green at the head with a sink stored.
- RESULT null control: no solve or coordinator golden moves (the body's env_drift --all). The one moved leaf is config_flow's `learning_features.model.fields.curve_learning_enabled`. It is claimed in tests/golden/claimed_drift.txt, and claims hygiene is ok at this merge base.
- RESULT enumeration: the body's grep rule (`grep -n curve_learning_enabled custom_components/heatpump_optimizer/*.py`) returns four seams, each dispositioned in the body. The loader seam, which that grep cannot see, is covered above. No seam is left open.
- RESULT figures: these are re-derived at this head:
  - 93 model-seam checks; the body's `## Figures` 67 is a snapshot at 0e0afc8a, and its `## Head` section restates 93.
  - 56 cells.
  - Finder 2 -> 0 and -1/-1.
  - Structure passes.
  - 30 scoped.
  - These are not re-run, and CI's heavy runs are cited instead: the body's archscore `dS +0.0000` and the full scoped gate.
- RESULT CI: `merge_train.py classify 04c503e16b --pr 4159` was polled about every 75 s from 10:32Z to 11:03Z. Every run read `WAIT 04c503e16b1070a70ddf3be95c398844a4440849 pending: gate red: none` (ev/classify.log). No red is classified at this head, and `tests / nightly-status` is not in the `owed-reds` set (ev/owed_reds.txt).
- RESULT self-audit: `carry_audit.py check --body ev/BODY.md --comments <this verdict>` reads `CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`.
