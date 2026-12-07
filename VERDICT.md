Fix review: merge 6fa08f2cfcf95533c25670ac047275853cf51b08

bus-nonce: 8a7ad53fb8e085221a9871edd6b7e588

## Scope

Round 2 for this PR's review (a later round over the reviewed head d27328c67fca4abfaa8ea22b83bc43fe70e05be7). Scope is the delta `git diff d27328c6 6fa08f2c`: README.md, dev/audit/config/supported_installs.json, docs/setup.md and tools/audit/enumerate.py. The delta touches no `custom_components/` file, so nothing widens the scope.

## Previous finding

The previous block (class-open: axis d12 unenumerated, room list present, indoor sensor absent) is resolved. The registry now splits `indoor` (`CONF_INDOOR_TEMP_ENTITY`) and `rooms` (`CONF_ROOM_TEMPERATURE_ENTITIES`) into separate axes. The three rows render from the code as the design's lines 46-48 expect: measured room `needs indoor sensor`, house learner `needs indoor sensor`, room thermometers `needs room list`. Footnote [7]'s hand correction is gone. The requested planted arm landed as `si_check_bundles` and its arms. Both live bundles refuse: room list folded into indoor, and mixing valve folded into buffer. The added valve/buffer split agrees with production: `sensor.valve_throttling` reads only the mode (sensor.py:2334), and `buffer_is_store` needs both the valve and the volume (thermal_model.py:289-300).

## Findings

- Follow-up: one clause the body states for `si_check_bundles` has no killing check. The body says a key counts when it is "removed alone from the full install or from E plus the axis". If the E-plus-axis install is dropped from the loop (`for c in (si_install(spec, ids, spec["full"]),):`, ev/m3_mutant.diff), all 60 `--self-test --production` arms still pass. That half is load-bearing for a disjunctive (`needs X or Y`) row. Probe: bundled axis w{w, w2}, row r1 = w or x, row r2 = w2. The head refuses it; the mutant accepts it (ev/m3_probe_head.txt, ev/m3_probe_mutant.txt). No live row is disjunctive today, so the current table is unaffected. Repair: add that planted arm. Carry: R11-SEAM-docs
- Follow-up: the driver over the delta's own mutants (`mutant_run.py --diff d27328c6...HEAD --path tools/audit/enumerate.py --cmd 'python3 -I tools/audit/enumerate.py --self-test --production' --report-only`, ev/delta_mutant_run.txt) reports 6 survivors, all in self-test fixture lines, none in the check:
  - :1174 and :1180 CALL_DEL each delete an `arm(...)` call.
  - :1157 STMT_DEL deletes the invariant reset.
  - :1158 CONST_SWAP changes the planted axis id.
  - :1216 and :1217 STMT_DEL in `_si_bundle`: the live bundle arms still refuse when either the present-merge or the fold-axis removal is skipped.
  The body's survivor accounting predates these lines. All 21 other drawn mutants are killed, including :793 CALL_DEL, :811/:815 GUARD_OFF, :815 CMP_BOUND and CONST_SWAP, and :806-:816 STMT_DEL. Carry: R11-SEAM-docs

## Evidence

- Head reviewed: 6fa08f2cfcf95533c25670ac047275853cf51b08 (ev/HEAD.txt). It is a merge of the authored head cfe37a30 with main, as the body states.
- RESULT classify: `GREEN 6fa08f2cfcf95533c25670ac047275853cf51b08 pending: none red: none`, rc 0 (ev/classify.txt). The packet's `head-ready` refusal is only GraphQL being unavailable to this seat; classify read the head over REST.
- RESULT merge: `git merge-tree --write-tree origin/main 6fa08f2c` at origin/main 3deb75ef54 exits rc 0. LEDGER-MERGE resolved both round4 D6 claim files.
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT self-tests:
  - `enumerate.py --self-test`: 166 arms.
  - `--self-test --production`: 60 arms. That is 54 plus 6, as the body states.
- RESULT mutants on the new check:
  - Replacing the `si_check_bundles` call with `pass` reddens 4 arms: two planted refusals and both live bundle arms (ev/mutant_call_removed.txt).
  - `len(sets) > 2` reddens the same 4 (ev/mutant_threshold.txt).
- RESULT block: docs/setup.md's supported-installs block, markers included, is byte-identical to `enumerate.py d12-installs --markdown` at the head (ev/head_markdown.txt, ev/docs_block_cmp.txt).
- RESULT body figures re-derived:
  - 22 installs (`--installs`).
  - 160 cells (`d12-installs | wc -l`).
- No VERSION, manifest version, RELEASE_NOTES heading, golden or claim file moves.
- Red checks: `tests / nightly-status` is the only failure at the head. It is outside `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so nothing is owed.
- The owner order's D12 combination matrix applies to custom_components/** and www/**. This diff touches neither.
- Not re-derived: the D5 seat unit figures and the doc_claims timing, unchanged from round 1. I cite CI's `tests / fast` and `governance` for `check_supported_installs` instead of re-running them.
