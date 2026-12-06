Fix review: merge b569b416ac3645aa91e41a3eaf7ce21fae6ea791

bus-nonce: d40ae9cc79db951353e30fb053deb268

## Summary

Round 1 (first review, full scope). The diff is a mutation-ledger record pinning `device_prefill.py:resolve GUARD_OFF 8dd2bd23` to `tests/config_flow_steps.py`, plus the delivery line. No `custom_components/` or `www/` line changes; the killing check predates the PR.

## Evidence

- RESULT mutation proof: at head b569b416ac3645aa91e41a3eaf7ce21fae6ea791, line 256 `if source is None:` -> `if False:`; `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` rc 0 -> rc 1, traceback from `options_device_prefill` (config_flow_steps.py:7127) via `async_step_modbus_prefill` -> `resolve_with_fallback` -> `resolve` line 258, `TypeError: cannot unpack non-iterable NoneType object` -- the reason the body states (ev/mutant_guard_off_256.log). Unmutated run: `ALL 765 checks PASSED` (ev/clean_config_flow_steps.log). File restored, worktree clean.
- RESULT ledger reading: `mutation_table.py --list GUARD_OFF` at the head lists device_prefill.py:256 `pinned` (ev/mutation_list_head.txt); the body's base reading UNPINNED is consistent with the ledger file being the diff's only mutation-ledger change.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict.
- RESULT CI: `merge_train.py classify b569b416ac3645aa91e41a3eaf7ce21fae6ea791 --pr 4137` exit 0: `GREEN b569b416ac3645aa91e41a3eaf7ce21fae6ea791 pending: none red: none` (ev/classify.txt). The packet's `tests / nightly-status` failure is not in the `owed-reds` set (ev/owed_reds.txt), so it is owed no answer and blocks nothing.
- RESULT version files: VERSION, manifest.json and RELEASE_NOTES.md untouched (three-dot diff empty).
- RESULT claims: no golden or claim file in the diff; no solver code touched, so no fixture can move.
- D12: no production line changes, so no axis behaviour changes; the matrix in the body (tabled vs untabled platform) is the pinned line's whole domain, and the untabled row is the killing check. No D12 gap found.
- Finder's harness: none named (mutation-debt group; the harness is the mutation driver, re-run above). mutant_run.py's NULL run was not re-run by me; the clean rc 0 run stands as the null control.
- Kernels: not run; the diff touches no `custom_components/` line.
- Figures not re-derived by me: per-operator base counts (BOOLOP/CMP_BOUND/etc. 0 at both ends, 12 sites listed) and `closure.py select` output; CI's scoped gate is green at this head.
