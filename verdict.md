Fix review: merge e13c482881f4c7792e91d58c0e04d6a6d73ad0e4

bus-nonce: 0e0c22a23310a145766199b764ec16b8

Round 1 (first review of #4147; full scope). Measured at head e13c482881f4c7792e91d58c0e04d6a6d73ad0e4, merge base 0dca3ae40a2b4215429fef610fdf3c5f73770c04 (`ev/HEAD.txt`).

## Evidence

- RESULT classify: `GREEN e13c482881f4c7792e91d58c0e04d6a6d73ad0e4 pending: none red: none` (rc 0, `ev/classify.txt`). `tests / replay` and `tests / nightly-status` read failure on the packet digest; neither is in the `merge_train.py owed-reds` set (`ev/owed_reds.txt`), so neither is owed an answer.
- RESULT merge-tree: `git merge-tree --write-tree origin/main <head>` exits 0, no conflict (`ev/merge_tree.txt`).
- RESULT untouched: `git diff 0dca3ae40a...HEAD --stat -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/` prints nothing; both claim files are byte-identical and the golden lane is CI's.
- RESULT killing check at head: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` prints `ALL 43 FEATURE CHECKS (inputs) PASSED` (`ev/features_inputs_head.txt`). Kernels: `cloud-setup.sh --kernels` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- RESULT revert control: production at 0dca3ae40a with the head's `tests/features_inputs.py` exits 1 at `AttributeError: ... no attribute '_NO_MIX'` (`ev/revert_control.txt`). No pinned check passes with the fix reverted. The hand mutants below show that each check fails on its assertion, not only at import.
- RESULT mutation, reviewer's own hand mutants, each against `tests/features_inputs.py` (`ev/hand_mutants.txt`). Every one is killed:
  - the no-mix guard: `if False:` (3 fail), the margin dropped (2), `>` to `>=` (2), and the per-update drop of the line deleted (1);
  - the `refused` term removed from the rise test (4);
  - in `refused_rises`: disinfection dropped (3), cooling dropped (3), cooling without `mode_observed` (2), booster dropped (2), backup dropped (2);
  - `buffer_rise_refused` defaulting to True (1);
  - the coordinator's `**extheat.refused_rises(...)` deleted (3), and disinfection passed as None (1).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (9 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT harness `dev/audit/harnesses/wood_plant.py` (the fixer's, landed in this PR; the finding came from the D12 survey and has no finder's harness, which this packet also records as "none named"). The head's harness was run at the merge base 0dca3ae40a and at the head. Only rows 9, 14a, 14b, 18a and 19a differ, exactly as the body states (`ev/harness_diff_base_head.txt`). `--perturb outlet` flips row 9 alone and `--perturb backup` flips row 18a alone (`ev/harness_head_perturb_*.txt`). Null rows 1-8, 10, 11, 14c and 18b do not move.
- RESULT structure: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` at the head (`ev/structure.txt`). The three rows that move down are paid by `InputReading.ok_value`, which replaces eight single-use-local spellings of the same rule. That is a real deduplication, so the movement is earned and not `metric-gamed`.
- RESULT scoped closure at the head against 0dca3ae40a: `MODE: SCOPED`; the script list is in `ev/closure_select.txt`. CI ran the scoped gate; I did not re-run it.
- RESULT disinfection read: the coordinator passes `read_bool(..., max_age_minutes=UNBOUNDED).flag` without an `ok` test. `read_state` with no limit and no `valid` set leaves no problem on a reading that carries a flag, so this equals `DisinfectionSwitch.observe`'s `flag if ok else None` (inputs.py `read_state` / `read_bool`).
- RESULT D12 matrix (owner order): the body's table covers the axes Part A reaches. Those are buffer probe present or absent, outlet present or absent, wood probes (pair, top, none), DHW present or absent, the electric-heat flags (booster and backup, each None/False/True), disinfection on, off or unavailable, mode observed cooling, and no furnace. Each row is tested in `tests/features_inputs.py` or the harness, or for row 2 and row 16 by #4112's matrix in `tests/features.py`. Rows 3, 8, 12, 13, 15, 17 and 20 belong to Part B and are carried to the group, which the roster branch `handoff/audit-r11-roster` carries (`carry` items 13a438b3, 08f6bf71 and 21c7c415 read back). No reachable row is missing.
- RESULT actuator release (step 16): the diff adds no refusal on an actuator write. The refusal flags only drop evidence for an inferred fire.

## Findings

- Follow-up: dropping the `ok` guard in `InputReading.ok_value` (`return self.value` instead of `self.value if self.ok else None`) survives every closure script I ran under it: `tests/features_inputs.py`, `guard_pins.py`, `features.py` (6457 checks), `features_model.py`, `features_plan.py`, `features_actuation.py`, `features_surface.py`, `edge.py`, `debug_collect.py`, `wood_advisor.py` and `stress.py` (`ev/ok_value_guard_mutant.txt`). The mutant is not equivalent. `_age_gate` keeps `value` populated on a stale reading, so with the guard gone a stale outlet probe, wood probe, power, house power or energy reading would reach the detector and the ledger as current. The coordinator's own comment calls that the expensive failure direction. The gap is not introduced here: each of the eight replaced inline guards was equally unpinned at the base, because the head's test set contains the base's and the all-sites mutant survives it. Part A also changes no behaviour at those sites. The property now concentrates the rule in one line, so one check of the form "a stale reading's `ok_value` is None while `value` is kept" would kill it at every site. The control is that this mutant fails that check while the head passes it. This is the survey's G1 rule ("passed only from a probe that reads ok"), which the group's brief owns. Carry: R11-D12-wood-plant (Part B, after #4067)
- Note: figure: the body's D12 matrix row 1 quotes `E 20.88 kWh`, but the harness row 1 prints `wood_energy_kwh=19.72` at the head (`ev/harness_head2.txt`). 20.88 is row 3's figure. Share 0.4 and F 1.6 kW match. Paperwork only. Carry: dismissed: a body figure typo; the harness output in ev/ is the record

## Friction

none
