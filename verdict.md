Fix review: merge e1e359971dca4502198777e611257c41e485d533

bus-nonce: a12dfca3a3d52cce2a71eeeb2ff8fdd1
pending-ci: gate

## Evidence

Round 1, full scope, at head `e1e359971dca4502198777e611257c41e485d533` (base `dc0facbae733e874449a7733d8f349964c8c68a0`), from a detached worktree. Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing.

- RESULT head: `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `ALL 137 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/head_features_actuation.txt).
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT mutation proof (step 1), my own hand mutants on the head, each run with the census command (ev/mutants.txt): supply_hold cooling key reverted to the base's `placeholders={"mode": mode.label}`: 3 FAILED; supply_hold kept key reverted the same way: 3 FAILED; `issues.set_issue` ignoring `translation_key`: 6 FAILED; coordinator key fixed to `"pump_mode_unreadable"`: 3 FAILED; `text_key` without `.lower()`: 7 FAILED; coordinator placeholders `{}`: 1 FAILED; cooling key fixed to `_cool`: 2 FAILED. No survivor.
- RESULT null control (step 3): the base's `custom_components/` with the head's census prints `5 of 137 FEATURE CHECKS (ACTUATION SEAM) FAILED`, the five checks the body names, for example `('sv', 'Cooling')` (ev/null_control.txt).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT class rule (step 6): the body's `git grep -nE "(mode|live|last_good|capability)\.label\b"` returns 13 lines at the base and 10 at the head (ev/class_rule.txt). I checked each disposition at the head: `coordinator.py:5885`, `:6272`, `:8733`, `pump_signals.py:570` and the `supply_hold.py` lines are log calls; `pump_signals.py:350` is the diagnostics dict; `pump_mode.py:192` is alias folding. A wider `\.label\b` grep finds only `Layout` and option-page labels, not `ModeCapability` (see Findings). `ModeCapability` is built only in `pump_mode.py` (`FULL_CAPABILITY` and the five `MODES`), so the set of `text_key` values is closed and every value has a catalogue key in all seven files.
- RESULT D12 attack (step 6): the census drives the cooling repair only through `select.hp_mode`. I appended a run to a scratch copy of the census, deleted afterwards, for `sensor.hp_mode`, `input_select.hp_mode` and `select.hp_mode` × both cooling modes. Every row raised `pump_mode_cooling_<text_key>`, a key present in sv: `ALL 143 ATTACK PASSED` (ev/attack_control_surface.txt). The key reads the mode, never the entity domain.
- RESULT ratchet (step 14): `tests/structure.py` at the head prints `class_excess_loc 16940 <= 16940`, `max_class_loc 7562 <= 7562` and `module_excess_loc 21571 <= 21571`, which is `STRUCTURE RATCHET PASSED`. With the base's `custom_components/` restored, the same tree measures 16946, 7568 and 21577. The −6 is the coordinator's nine-line placeholder block becoming three lines, so the change earns it (ev/structure.txt). The body's figures (16941 against budget 16947) were taken at the earlier merge base `edae5184`; the delta of −6 re-derives.
- RESULT steps 4/5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched across the three-dot range (ev/untouched.txt). No solver line changed, so I did not re-run `env_drift.py --all`: I cite CI's lanes.
- RESULT step 13: `git merge-tree --write-tree origin/main e1e35997` exits 0 against origin/main `dc0facbae7` (ev/merge_tree.txt).
- RESULT step 11, owed reds: `tests / mutation` is red at this head, and it is in the `owed-reds` set (ev/owed_reds.txt). Its log says only `ADDED UNPINNED custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL` / `MUTATION TABLE REFUSED -- 508 unpinned site(s) against 507` (ev/mutation_tail.txt). That is the red the body's `## Red checks` predicts and answers: `mutation-autofix`'s `ci: pin killed mutants`, per ci-autofix.md. My `text_key` mutants confirm the site is killed. CI state at review time: ev/checks_now.txt and ev/classify.log.
- RESULT CI wait: I polled `merge_train.py classify e1e35997 --pr 4247` from 12:36 to 13:05Z. Every run printed `WAIT e1e359971dca4502198777e611257c41e485d533 pending: gate red: none` (ev/classify.log, ev/classify_final.txt). At 13:05Z these were still running: `tests / closures`, `tests / coverage`, three `tests / fast` shards, `tests / mutation-autofix` and `tests / replay`. An early `gate` run printed `FAIL run(s) [48974004195] at this head are still being judged; their gate decides` (ev/gate_tail.txt, ev/checks_final.txt). The bot's `ci: pin killed mutants` commit is still to come. That commit moves the head, and its carry is `review_carry.py`'s to decide.
- RESULT step 16: no actuator write gains or loses a refusal. The diff changes only which catalogue text a repair names.
- Step 9: the finder's harness is the census this PR adds. No out-of-tree instrument was used. My attack and dump runs are disclosed as mine.

## Findings

- Out of scope: `services.py:1160-1161` passes `topology.LAYOUTS[key].label` and `.requirement`, which are hard-coded English (`topology.py:733-`), as placeholders into the translated `apply_topology_unsupported` exception. sv renders `Det här systemet kan inte använda layouten "One tank behind a valve": den kräver a throttling mixing valve`. This is #3798's class at a seam outside this PR's quantified set (`ModeCapability.label` readers). `topology._tr` already translates `layout.label` for the card. Carry: #3798

## Notes

- Note: d12-matrix: the body's matrix reaches the control-surface axis but lists only a writable select. The sensor and input_select rows are absent from it, though they behave correctly (my attack above). Carry: dismissed: rows run green by the reviewer; the key reads no control-surface input
