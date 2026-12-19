Fix review: merge 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66

bus-nonce: d501f173a38d22cfc6d0aac533ba5f37

## Evidence

- Round: first (full scope). Head re-read via REST pulls/4374 at verdict time: 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66, unchanged.
- Merge with main: `git merge-tree --write-tree origin/main 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66` exit 0 (LEDGER-MERGE resolved round4/D6 claims.md and claims.json by tools/merge/d6_register.py); merge base b636cd7bd1.
- CI: `merge_train.py classify 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66 --pr 4374` exit 0: `GREEN 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66 pending: none red: none`. The packet's one red, tests / nightly-status, is outside the `owed-reds` set, so it owes nothing.
- Review packet: refused `head-ready` only because GraphQL is unreadable from this seat (classify was then read directly and exit 0). carry_audit at head 0 items; figure_lint 10 resolved, 4 unverified (the D12 per-cell prose, re-derived below).
- Finder's harness: none named in the packet. The killing harness `dev/audit/harnesses/r11_pickers_p3_slots.py` was built by the fixer and lands in this PR (disclosed as the builder's, step 9).
- Harness at head: `RESULT p3_cells=16 p3_roles=10 p3_bad=0 p3_untranslated=0 p3_surfaces_bad=0`. The same harness in a merge-base worktree (82fd691f54): `p3_bad=137 p3_surfaces_bad=20`. The body's 137 reproduces.
- Null control: `--null-base <82fd691f54 worktree>` printed `RESULT null_cells=1536 null_identical=1`. The perturbation `--null-extra '{"heat_pump_cop_entity": "sensor.cop"}'` printed `null_identical=0`. Both match the body.
- Kernels: `cloud-setup.sh --kernels <harness>` ran SkylakeX Haswell Sandybridge Nehalem and was red on none (ev/kernels.log).
- My own mutants, run by ev/run.sh (harness plus null control); every one was killed:
  - guard_off (`if key in ASSIGNED_ONLY:` -> `if False:`): p3_bad=152, null_identical=0
  - always_true (`return bool(config.get(key))` -> `return True`): p3_bad=152, null_identical=0
  - drop_humidity (the indoor-humidity row deleted): p3_bad=17, surfaces_bad=2
  - disinf_place (the disinfection row moved to heat_pump): p3_bad=16
  - booster_domain (the booster row's _FLAG -> _SENSOR): p3_bad=8
  - cop_class (the COP device class None -> "power"): p3_bad=16
  - assigned_only_drop_one (humidity removed from ASSIGNED_ONLY): p3_bad=32, null_identical=0
  - drop_fi_label (one fi label removed): p3_untranslated=1
  - svc_schema_narrow (assign_entity schema excludes ASSIGNED_ONLY): p3_surfaces_bad=10
- Wider configurations (ev/attack.py, step 6): 256 configs × 10 roles. The axes are hybrid × zones × wood × dhw × every mixing-valve mode × buffer 0/500 × floor/radiators. Assigning a role moves only its own slot, never duplicates it, and puts its entity in render_text_summary. A dhw_tank role is drawn exactly where dhw is on (128 of 256), every other role in all 256. Assigned `0` or `False` draws nothing. A whitespace-only string draws the slot; the entity selector cannot produce that value, and every other slot treats it the same way.
- Class enumeration: the census check in tests/entities.py (`every optional entity role is a setup slot or deliberately unpublished`) is ok at head. `_UNPUBLISHED_ROLES` carries no `_FANOUT` residue. At head, `setup_slots.ASSIGNABLE_KEYS` has 48 keys and `ASSIGNED_ONLY` has 10, which matches the body's 48 = 48 claim.
- tests/entities.py at head (local; CI's gate is cited for the full run): the three P3 checks are ok at lines 628, 639 and 641 of the log, 2844 ok lines in total, and the run was still going at verdict time (ev/entities_head_tail.log).
- Figures re-derived: setup_slots.py imports 42 `const` names (ast count). `python3 tests/structure.py` at head: STRUCTURE RATCHET PASSED. Budgets move down only (module_excess_loc 21494 -> 21492, earned by config_flow.py's stale four-line comment shrinking to one, plus one import line); the re-record reason is in commit 14f4442c4e.
- Step 5: VERSION, manifest.json, RELEASE_NOTES.md and tests/golden are untouched (`git diff --quiet` three-dot from 82fd691f54). The claim files are untouched, so nothing is claimed. Gate and goldens: CI `gate` success at head (not re-run, per step 11).
- Step 16: no new refusal on an actuator write. The disinfection switch becomes assignable via assign_entity under the same domains as its options picker; actuation stays gated by its mode setting.
- Forward-carry: none stated. The two carries this PR builds (e8d8bad2, 93ed3cfb) are delivered in the diff.
