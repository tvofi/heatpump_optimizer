Fix review: merge 2abde70f2c5017ade494749929a86b136db18d6d

bus-nonce: 1563ff859416a2f57a24098f898a674f

Round: 3 (Batch U r3, delta review against r2 head 7c9ae7afaf3bc661f01b89d1915ca935c6c47334 / probe/rev-batch-u-r2-864fbae9)
Target ref: refs/heads/handoff/r12-batch-u-r3
Reviewed head: 2abde70f2c5017ade494749929a86b136db18d6d
Base / merge-base (origin/main): b1664ef07e3fa44f15db86339a46a1a063e71bfd
Role drift vs origin/main: empty (dev/governance/roles/)
Merge-tree vs origin/main: exit 0 (7ec3adceec3ffce735be6d286b5ed258158f2e94)
VERSION / manifest.json / RELEASE_NOTES.md: untouched
Production files (custom_components/): untouched

## Prior finding disposition (delta 7c9ae7afaf3bc661f01b89d1915ca935c6c47334..2abde70f2c5017ade494749929a86b136db18d6d)

1. Resolved (r2 block #1): .github/workflows/governance.yml removes the unprovisioned install-replay step; governance.yml is byte-identical to origin/main (diff index f6dc93c376..08ef112155).
2. Resolved (r2 block #2): install_replay.py --self-test no longer runs in instrument-self-tests. Running uncontended with PYTHONPATH=tests/hastub passed 20/20 in 286 s (4m46s; 16:06:44-16:11:30 UTC), within tests.yml replay job's headroom above REPLAY_HEADROOM_SHARE * (104 * 60 - 20) = 4976 s (~1244 s remaining on the sizing draw).
3. Resolved (r2 block #3): .github/workflows/tests.yml lines 1566-1569 restore c66202bab1's step `Refuse the install replay's planted faults` inside the replay job (where tests/requirements-ci.txt is installed), matching tests/closure.py:3910.
4. Resolved (r2 note): tools/ci/selftest_closures.json no longer owes an install-replay entry because the governance.yml step was removed.
5. Resolved (r2 note): tools/replay/install_replay.py:374-375 normalizes `entry.options: None` to `{}` on a shallow copy in proved_row before run_row; regression check `a bundle with options null runs cleanly` passes in self_test().
6. Resolved (r2 note): tools/replay/install_replay.py:303-304 rejects bool vs int/float equality in _same(); regression check `bool and int/float are not treated as equal by _same` passes in self_test() and adversarial probes confirm False for (1, True), (True, 1), (1.0, True), (0, False).
7. Resolved cross-instance (r2 note): tools/replay/install_replay.py:274-288 keys Probe.copying per id(obj); adversarial probe confirms direct lookup on a second EntryConfig after early-exit iteration of the first records `{'foo'}` and full dict(c2) records empty set.

## Non-blocking notes

Note: code-defect: tools/replay/install_replay.py:305-306 _same([1], [True]) returns True because the list/tuple branch compares elements with == rather than recursing through _same (ev/probes.txt). Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper
Note: code-defect: tools/replay/install_replay.py:274-288 Probe.copying keyed by id(obj) still leaves copying[id(c1)] populated after a same-instance early-exit iteration (swallowing the next direct lookup of c1's first key; fails closed as false refusal), and id(obj) can theoretically be reused after GC (ev/probes.txt). Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper
Note: code-defect: tools/replay/install_replay.py:211-218 _in_windows strips weekday prefixes (unchanged from r2; affects plan_figures only if dhw_windows carries weekday prefixes). Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper
Note: harness: on this host uncontended install_replay.py --self-test took 286 s (of which `own solar moves a figure` took 112 s for two 3-cycle runs). That fits inside tests.yml replay job's ~1244 s margin above budget_wall_s on the ref47 sizing draw, though keeping it lean avoids crowding future replay budgets. Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper

## Checks executed at 2abde70f2c5017ade494749929a86b136db18d6d

RESULT selftest_wiring=0 (185 self-testing, 185 wired, 0 unwired, 5 controls/0 missing, 0 index gaps)
RESULT install_replay_self_test=0 (ALL 20 install replay checks PASSED, 286 s wall time)
RESULT closure_no_copies=0 (no test file defines a symbol production also defines)
RESULT structure=0 (STRUCTURE RATCHET PASSED, 25/25 ok)
RESULT comment_ratchet=0 (base=b1664ef07e3f files=262 long_units_base=1911 long_units_head=1910)
RESULT ci_predict=0 (no closures, fast, governance or instrument red predicted against b1664ef07e3f)
RESULT ref_privacy_check=0 (38 files with push site, 14 guarded, 785 added lines judged, 0 refused)
RESULT ref_privacy_guard=0 (commits HEAD over origin/main)

Note: tests/guard_pins.py (661/661) and tools/audit/enumerate.py d15-installs carried from r2 (no custom_components/, tests/guard_pins.py, or dev/audit/config/bundles.json changes in the delta). Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper
Note: no custom_components/ files changed; no PR body or check-runs API applies to this handoff branch review. Carry: dismissed: nested list bool-vs-int comparison in synthetic self-test helper
