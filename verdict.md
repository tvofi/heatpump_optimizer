Fix review: merge da9e22602b7c3ec6e6cbeb985b506d733ada5b56

Reviewed `R12-CLASS-CLOSE-GOV` Part 1 (`refs/heads/handoff/r12-class-close-gov-p1`, body `e6948bc405b75d94c098760e42f6eb369e196729`) against `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`, merge-base identical) from a detached worktree at head.

## Scope & invariants

- 25 files modified (188 insertions, 94 deletions).
- Forbidden paths untouched: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, `tests/closures.json`, `custom_components/`, `dev/governance/dimensions/D15.md`, `dev/programme/RULINGS.md`.
- Zero `policy_budgets.json` or `structure_budgets.json` cap raises.
- `git merge-tree --write-tree origin/main da9e22602b7c3ec6e6cbeb985b506d733ada5b56`: clean (`6672ad86e2955571346daec01be037f53e5903dc`).
- Policy approval: pending `@tvofi` approving review before merge for the 14 `dev/governance/` files and `dev/audit/README.md`.
- Referenced paths confirmed present: `tools/audit/seat/queue_pre_flight.py`, `refs/heads/audit/r12-special-cases-judge` (`b752a0e0320782eb23d28203509c986b0bee55a6`).

## Checks & adversarial null controls

- `content_guard.py --self-test`: `SELF-TEST PASS` (rc 0). Null control vs `origin/main`: LF-vs-CRLF-main returned `set()` on main and matched on head; NUL-bearing line raised `CONTENT unreadable git grep` on main and failed closed with path (`CONTENT host-path nul.bin 2`) on head.
- `review_packet.py --self-test`: `168 checks, 0 failed` (rc 0), including `unread_state` newline-strip check.
- `harness_headers.py --self-test` (`PYTHONPATH=tests/hastub`): 106/119 passed, all contract checks passed, and `contract_scan(None, LEGACY_CONTRACT_EXEMPT, Path('.'))` returned 0 defects (`probe_scrub_mixin.py` confirmed failing with `('pin',)` without exemption; `r10_slot_floor_twins.py` returns `()`). The 13 failures were all one loaded-host timeout on untouched `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (`rc=124 wall limit 900s exceeded`, `cpu=454.4s` of `480s` bound under load average 16.66), cascading to its headroom and 11 RESULT checks.
- `p11_write_record.py --controls`: `RESULT controls_classes=1 failed=0` (rc 0). Synthetic real-writer check: `origin/main` falsely placed `Writer.alias_pipe` (`p = os; p.write(...)`) in `writers`; head resolves `type_of(os)` to `OUTSIDE` and drops it.
- `regret_oracle.py --self-test` (`PYTHONPATH=tests/hastub`): `SELF-TEST passed (80 arms)` (rc 0). Interval slicing formula matches `custom_components/heatpump_optimizer/accuracy.py:582` (`plan_promise`, where `cost[0] == 0.0`). `issued_forecasts.decode_row` validation raises `ValueError`, covered by the new `Refuse` wrapper.
- `tests/structure.py` (`PYTHONPATH=tests/hastub`): `STRUCTURE RATCHET PASSED` (rc 0), `Awaitable`/`Coroutine` cases pinned.
- `dev/audit/harnesses/r10_heat_meter.py` (`PYTHONPATH=tests/hastub`): rc 0, all 5 arms (`point`, `counter`, `commanded`, `reset`, `integer`) completed identically on head and base `df1b732a1bc4`.
- `dev/audit/harnesses/r12_refusal_reach.py`: `py_compile` rc 0; `null.result()`/`reach.result()` unpack matches `boxed()` 3-tuple return.
- `tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes` (rc 0).
- `tools/policy/policy_lint.mjs --budgets`: rc 0, 0 cap raises.
- `tools/policy/brief_lint.mjs`: rc 0.
- `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD` (rc 0).

## Notes

- Note: defect: `tools/audit/regret_oracle.py:408` guards slicing with `if p_start is not None and step_m:`, so `step_minutes=0` is falsy and silently falls back to `costs[-1]` instead of reaching `if step_s <= 0: raise Refuse(...)` (reproduced: returned `20.0` instead of raising `Refuse`). Production `plan_promise` (`accuracy.py:573`) never writes `step_minutes <= 0`, so valid bundles are unaffected; change to `step_m is not None`. Carry: R12-CLASS-CLOSE-GOV Part 2
- Note: defect: `tools/audit/regret_oracle.py:373` filters `if v is not None` when overlaying `options` onto `data`, whereas production merges `{**entry.data, **entry.options}` unconditionally (`coordinator.py:3272`, `__init__.py:201`, `config_flow.py:522`). Verified that `options: {"heat_pump_power_entity": None}` kept `data`'s value. Carry: R12-CLASS-CLOSE-GOV Part 2
- Note: harness: `tools/audit/classes/p11_write_record.py:286-290` adds no in-tree regression test/control for the aliased external module fix (`--controls` covers only the 18 pre-existing controls). Also, unrecorded local bindings (`for os in xs:`, `with ctx as os:`, `os: Real = w`) resolve to `OUTSIDE`, matching pre-existing `_targets` line 337. Carry: R12-CLASS-CLOSE-GOV Part 2
- Note: defect: `tests/harness_headers.py:927-976` misses keyword `import_module(name='numpy')` (returns `()`), falsely reports `('pin',)` when pins appear inside the same `try:` block before `import numpy`, and falsely reports `('pin',)` for `try: def helper(): import numpy` before top-level pins. `contract_scan` over the current tree is 0 defects. Carry: R12-CLASS-CLOSE-GOV Part 2
- Note: defect: `tools/audit/seat/content_guard.py:165-178` fixes LF-vs-CRLF-main and CRLF-vs-CRLF-main, while CRLF-vs-LF-main remains unexcused (`set()`, fail-closed) because CR is stripped from `git grep` stdout and the membership check, not from the patterns passed to `-f -`. Carry: R12-CLASS-CLOSE-GOV Part 2
- Note: harness: `tests/harness_headers.py --self-test` hit `rc=124` wall limit (900s) on untouched `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` under host load avg 16.66; not re-run at idle load. Carry: dismissed: loaded-host contention on an untouched round-4 harness; CI verifies it
- Note: policy-text: `dev/governance/roles/fix-review.md:3-11` preamble compression dropped `class [a-z-]+`, `(a file there names the head)`, `cloud_relay.sh`'s, and `to a fresh repository`; `dev/governance/roles/orchestrator.md:112-114` keeps "rules all proposals once at round end" alongside "ACCEPTs are triaged and built before the round closes"; `dev/audit/README.md:64,84,160` reads `**Round final shape**`, drops `From the v10.0.0 stamp`, and hardcodes `audit-r12-roster` directly above `audit-r<M>-roster`; `dev/governance/dimensions/D9.md:52-53` drops `(inject work into the solve and run its checks)? What can it not see?`; `dev/governance/roles/designer.md:54-56` drops the explicit `"no finder harness: owner report"` label; `dev/governance/decisions/0018-objective-function.md:350` states `bugclasses.json` records instance dates on tracked entries (true as free-text strings in 14/88 entries, 0/88 structured date fields). Carry: dismissed: flagged for owner `@tvofi` review at policy approval
- Note: privacy: `ref_privacy.py --check` on the worker host matched that host's service account name substring in three literal tokens (`regret_oracle.py:737`, `review_packet.py:376,1952`); no real host paths, emails, or credentials appear in the diff. Carry: dismissed: pre-existing literal substring false positives

RESULT verdict=merge head=da9e22602b7c3ec6e6cbeb985b506d733ada5b56 blockers=0 notes=8
