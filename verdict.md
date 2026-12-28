Fix review: blocked 7c9ae7afaf3bc661f01b89d1915ca935c6c47334 harness: governance.yml install-replay step lacks tests/requirements-ci.txt (ModuleNotFoundError: voluptuous) and replay step dropped in 7a25706861

bus-nonce: 864fbae9

Round: 2 (Batch U r2)
Target ref: refs/heads/handoff/r12-batch-u-r2
Reviewed head: 7c9ae7afaf3bc661f01b89d1915ca935c6c47334
Base / merge-base (origin/main): b1664ef07e3fa44f15db86339a46a1a063e71bfd
Role drift vs origin/main: empty (dev/governance/roles/)
Merge-tree vs origin/main: exit 0 (eff1518b11ebb9b77e44a200e458ffcec4a279a2)
VERSION / manifest.json / RELEASE_NOTES.md: untouched
Note: nonce above is the generated 8-hex ref nonce because no 32-hex dispatch nonce was supplied in the assignment.

## Blocking findings

1. harness — .github/workflows/governance.yml:595-601 (id: install-replay) runs `python3 -I tools/replay/install_replay.py --self-test` without tests/requirements-ci.txt installed.
   - In instrument-self-tests (.github/workflows/governance.yml:285-1065), the only actions/setup-python and pip install -r tests/requirements-ci.txt step is regret-oracle-python / regret-oracle at lines 1042-1060, which sets `update-environment: false` and runs after line 600.
   - Unlike release-speed (lines 580-589, standard library only), install_replay.py --self-test imports harness -> homeassistant.config_entries -> voluptuous, plus generality_matrix.run_config_validators and tests/replay.py:run_fixture (requiring numpy, scipy, voluptuous, aiohttp, pyyaml, threadpoolctl).
   - Reproducer: `python3 -I -S tools/replay/install_replay.py --self-test` (no site-packages) exits 1 with `ModuleNotFoundError: No module named 'voluptuous'` at tests/hastub/homeassistant/config_entries.py:47. Stripping site-packages/dist-packages from sys.path produces the same failure.
   - See ev/stdlib-repro.txt and ev/governance-context.txt.

2. harness — tools/replay/install_replay.py --self-test exceeds practical instrument-self-tests step runtime.
   - A full run of `python3 -I tools/replay/install_replay.py --self-test` timed out after >8 minutes (exit -1 inside the 10-minute command wrapper; still on planted/plain/30, before again and warmer).
   - A bounded rerun (`timeout 120 python3 -u -I tools/replay/install_replay.py --self-test`) exited 124 after printing 3 passing checks (unique/opaque labels, no entity id, a read house runs).
   - self_test() sequentially runs 14 subprocesses of tests/replay.py:run_fixture (7 three-cycle described runs and 7 one-cycle bundle runs) plus 2 export_tree copies (lines 525, 599). instrument-self-tests already carries `timeout-minutes: 45` on PRs (.github/workflows/governance.yml:345).
   - See ev/checks.txt.

3. harness — .github/workflows/tests.yml lost commit c66202bab1's replay-lane step during merge 7a25706861, leaving tests/closure.py:3910 stale.
   - 7a25706861^2 carried `- name: Refuse the install replay's planted faults` running `python3 tools/replay/install_replay.py --self-test` inside the tests.yml `replay` job (lines 1566-1569), where tests/requirements-ci.txt is installed.
   - HEAD:.github/workflows/tests.yml does not contain that step (`git diff b1664ef07e3fa44f15db86339a46a1a063e71bfd...HEAD -- .github/workflows/tests.yml` is empty), while tests/closure.py:3910 still adds `reach.add("tools/replay/install_replay.py")  # its self-test is a step of the lane`, triggering the 104-minute replay job on changes to tools/replay/install_replay.py.
   - Resolution path: either restore the step in .github/workflows/tests.yml's replay job (removing the unprovisioned governance.yml step), or provision the isolated Python/requirements-ci.txt stack per governance.yml:1042-1060, address the self-test runtime, and update tests/closure.py:3910 to match.

## Non-blocking notes

Note: harness: tools/ci/selftest_closures.json has no entry for install-replay. Adding a gated step in .github/workflows/governance.yml (in GATE_FILES) forces selftest_scope.py select to FULL until absorbed, and drift on the next non-light push to main refuses a gated step without an entry until selftest-absorb lands it.
Note: code-defect: tools/replay/install_replay.py:348-356 and 511-512 accept `"options": null` in _entry_config as {}, while tests/replay.py:3436 calls `dict(fixture["entry"]["options"])` and raises TypeError. replay_all lines 511-512 only set bad_bundles when not_run starts with `"settings not read:"`, so a bundle with `"options": null` prints `NOT RUN: the replay raised: TypeError: 'NoneType' object is not iterable` and exits 0 (reproduced in ev/probes.txt).
Note: code-defect: tools/replay/install_replay.py:298-303 _same(1, True), _same(True, 1), and _same(1.0, True) return True because bool subclasses int (ev/probes.txt).
Note: code-defect: tools/replay/install_replay.py:273-285 Probe.copying is shared across all EntryConfig instances; an early-exit iteration (`next(iter(cfg))`) leaves copying populated and swallows the next direct `cfg[first_k]` read (reproduced: read stayed empty on first lookup, recorded {'foo'} on second; fails closed as false refusal).
Note: code-defect: tools/replay/install_replay.py:211-218 _in_windows strips weekday prefixes (`part.strip().split(" ")[-1]`), so `"mon-fri 06:00-09:00"` evaluates True on Saturday 07:00 (ev/probes.txt).

## Checks executed at 7c9ae7afaf3bc661f01b89d1915ca935c6c47334

RESULT selftest_wiring=0 (185 self-testing, 185 wired, 0 unwired, 5 controls/0 missing, 0 index gaps)
RESULT install_replay_self_test=timeout (exit -1 after >8m at planted/plain/30; timeout 120s exit 124 after 3 ok lines)
RESULT install_replay_stdlib_only=1 (ModuleNotFoundError: No module named 'voluptuous')
RESULT closure_no_copies=0 (no test file defines a symbol production also defines)
RESULT structure=0 (STRUCTURE RATCHET PASSED, 25/25 ok)
RESULT guard_pins=0 (PYTHONPATH=tests/hastub: ALL 661 GUARD PIN CHECKS PASSED)
RESULT ref_privacy_check=0 (38 files with push site, 14 guarded, 775 added lines judged, 0 refused)
RESULT ref_privacy_guard=0 (commits HEAD over origin/main)
RESULT enumerate_d15_installs=0 (install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7)

Additional verification:
- dev/audit/config/bundles.json: all 27 described config keys exist in const.py; all 13 unread keys for install-1 checked against custom_components/heatpump_optimizer/.
- tests/README.md: verified cited symbols and paths (threadpoolctl pin, PRODUCERS, DRIVEN_BY_OTHERS, FRONTEND_ASSETS, NEVER_WIDENED, Fast arm, HPO_PLANDATA fallback across all 4 Node harnesses, LIGHT_LANES/NODE_DRIVERS, STAND_DOWN, gate.py REQUIRED browser job, tests/closures_recorded/).
- tests/closures.json: adds tools/replay/install_replay.py under tests/entities.py (matches tests/entities.py:21647 import).
- tests/coverage_ratchet.py: docstring sentence split only.
- No custom_components/ files changed; no PR body or check-runs API applies to this handoff branch review.
- Remote head re-checked via git ls-remote before publishing: handoff/r12-batch-u-r2=7c9ae7afaf3bc661f01b89d1915ca935c6c47334, main=b1664ef07e3fa44f15db86339a46a1a063e71bfd.
