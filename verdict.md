Fix review: merge c20620060ce0824211cc92c8e70f0f1ab8b214ed

bus-nonce: 4d8fbc1cb6b4dbe0b2704b04de67a445
pending-ci: gate

Round: first (review scope full, no prior reviewed head).

## Findings

- Misrouted carry: roster item 707f90bc (`supply_hold.py` puts `pump_mode.ModeCapability.label`, a fixed English name, into `{mode}` for `pump_mode_cooling` and `pump_mode_cooling_kept` in sv and de; still present at this head at `supply_hold.py:275` and `:314`) was added to R11-SEAM-REASON-TEXT-SPLICE's `carry` at e9f4bd3c (2026-12-10T05:40Z). This PR opened at 2026-12-10T02:28Z, so the group had already handed off and could not receive a carry (finding-propagation.md: a group whose pull request is open is not carry_receivable). The seam is not in this diff and not in the body. It is a sibling seam of #3798's class that this PR's enumeration rule (button.py only) does not read. It is not this PR's block, and #3798 must not close on this merge while it is open. Carry: #3798
- Follow-up: the day counts in the new sv and de messages (`{fit_days}`, `{probe_days}`) are formatted by `sysid` with a decimal point (`3.0`), where German usage writes `3,0`. Cosmetic: the numbers are digits, not English words, and the brief's control (cause rendered in the user's language) holds. Carry: dismissed: digits are not untranslated text; formatting numbers per locale is outside #3798's class

## Evidence

- Head: re-read from the PR via REST at review time, `c20620060ce0824211cc92c8e70f0f1ab8b214ed`, the same SHA measured (`ev/HEAD.txt`). Base, the merge base with origin/main: `b35557330c0567cb26266b2c537c520adde32d4e`. `dev/governance/roles/` has not changed on main since the merge base.
- Merge check: `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge_tree.txt`), so the head merges cleanly.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files: the three-dot diff is empty (`ev/version_claims.txt`). The PR claims no golden drift.
- Census at the head: `env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 162 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/features_model_head.txt`). Under `cloud-setup.sh --kernels` it is `red on none` across SkylakeX, Haswell, Sandybridge and Nehalem (`ev/kernels_features_model.txt`).
- Null control, re-run: the base's `custom_components/` under this head's tests fails the census's precondition check (every key None), then raises `AttributeError ... _ARM_CAUSE_TEXT` (`ev/null_control_base.txt`). This matches the body.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Reviewer's own hand mutants, on a `git archive HEAD` copy, each restored afterwards:
  - M1: `arm_refusal` always answers `cannot_arm`. Census: 2 of 162 FAILED.
  - M2: `ArmCause` drops its `values`. Census: KeyError `fit_days`.
  - M3: `probe_days` and `probe_min_days` values swapped. Census: PASSED (it survives there). `tests/features_actuation.py`: 2 of 124 FAILED (`ev/M3_features_actuation.txt`), so it is killed by the existing verbatim-text pins.
  - M4: the `*_no_flow` composite becomes `cannot_arm`. Census: 1 FAILED.
  - M5: `slab_unconfigured` becomes `cannot_arm`. Census: 1 FAILED.
  - M6: `running` becomes `cannot_arm`. Census: 1 FAILED.
  - B1: the press drops `**refused.values` from its placeholders. Press block (`features_block.py`, the body's span): 1 of 4 FAILED.
  - B2: the press uses a fixed `cannot_arm` key. Press block: 1 of 4 FAILED.
  - Press block on the unmutated head: ALL 4 PASSED.
- Class enumeration: `armable`, `_sweep_armable`, `slab_mode_identifiability` and `arm`'s refusal returns were read at the head. Every path where `arm` sets a refusal result yields one of the nine `ARM_REFUSAL_KEYS`. `disabled` and `active` return before `result` is written, and `arm_refusal` answers those as `disabled` and `running`. `cannot_arm` is reached only from a result with no keyed cause. So the nine keys cover the population, and the body's button.py rule (5 sites, 4 filling `entry_ids` only) re-derives.
- D12: the matrix rows (probe install present or absent, the power band, slab constants set or unset, converged or not, the fit and probe clocks, the switch) are the inputs the changed lines read. No changed line reads buffer, secondary heat, mixing valve, DHW, zones or cooling. No reachable row is untested.
- Ratchet: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). The budget diff only lowers `class_excess_loc`, `max_method_loc` and `module_excess_loc`, so there is no raise. Those lowerings were paid by rewriting comment prose in `sysid.py` (history cut to the current rule). That is an earned reduction of the counted lines, not an instrument change.
- Not re-derived: the body's `## Head` section quotes `class_excess_loc 16971` and `module_excess_loc 21557` for the `8ffbcd81` merge. The file at this head reads 16954 and 21548 after the later merge of main. Only structure.py's pass at this head was verified.
- Mutation ledger: the moves (3 pins dropped for rewritten lines, 5 added) correspond to lines this diff rewrote. The heavy mutation lane is cited from CI, not re-run.
- CI: `merge_train.py classify --pr 4219` printed `WAIT c20620060ce0824211cc92c8e70f0f1ab8b214ed pending: gate red: none` on every poll for about 30 minutes (`ev/classify_last.txt`). At the last read `tests / fast (3.14, 3/4)`, `tests / coverage` and `tests / closures` were still running. The heavy lanes are cited from CI, not re-run.
- Reds outside the owed-reds set, so neither answered nor blocking:
  - `tests / replay` failed on `synthetic-dhw-only.json: cycle_cost` with `cpu_ratio 2.381 over its budget 2.38` (`ev/replay_tail.txt`). This is a CPU-timing budget, and the diff touches only the press-time arm path.
  - `tests / nightly-status` grades main.
