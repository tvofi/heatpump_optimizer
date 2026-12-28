Fix review: merge 627b671c1ad295a22e584397fd510b0ee17b2988

bus-nonce: 9bead086
base: 5316ce35843dce194572cc44c6ccf5796ab4b40a
handoff: refs/heads/handoff/r12-install-replay-carries (627b671c1ad295a22e584397fd510b0ee17b2988)
receipt: refs/heads/probe/fix-install-replay-carries-6e95c0e9 (a2dbfe487cf0bdaa6899730576e1a8893f5bd17a)

## Summary

Changed files: `tools/replay/install_replay.py` (+153/-8), `dev/audit/config/bundles.json` (+6/-6), `tests/entities.py` (+12).

All review carries (3-7) are cleanly closed and verified:
- (3) `newest_release()` selects the newest merged `v*` tag; `_check_baseline_ref()` rejects missing refs before export; `replay_all()` counts `compared` rows and exits 1 with `refused: compared 0 rows` when none ran.
- (4) `self_test()` covers hand-made `plan_figures()`, options-flow validator refusal, raised-cycle refusal, unknown `--install` refusal (library and CLI), zero-compared-rows refusal, `newest_release()`, and `_check_baseline_ref()`.
- (5) `issue-3225` in `dev/audit/config/bundles.json` updated with `topology_layout: single_tank_valve`, `mixing_valve_mode: smart_write`, and `buffer_tank_temp_entity: true`; `_doc` explains the synthetic default probe readings.
- (6) `assumed` lists added to affected `described` entries in `dev/audit/config/bundles.json`, documented in `_doc`, and validated in `tests/entities.py`.
- (7) `unknown_installs()` enforced in both `main()` and `replay_all()`, pinned in `self_test()` and `tests/entities.py`.

## Evidence

- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --self-test`: PASS (`ALL 31 install replay checks PASSED`, exit 0) -> `evidence/self-test.log`
- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --baseline v99.99.99`: PASS refusal (exit 1) -> `evidence/baseline-refusal.log`
- `PYTHONPATH=tests/hastub python3 -I tools/replay/install_replay.py --null --install no-such-install`: PASS refusal (exit 1) -> `evidence/unknown-install.log`
- `python3 tests/closure.py no-copies`: PASS (exit 0) -> `evidence/closure-no-copies.log`
- `python3 tools/audit/enumerate.py d15-installs`: PASS (exit 0) -> `evidence/enumerate-d15.log`
