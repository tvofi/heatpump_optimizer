Fix review: blocked e01f282811dec197be5ee1788e5ccb76dd4eeec1 code-defect: regret_oracle.py step_minutes=0 bypasses step_s<=0 Refuse guard (returns 48.0) and len(costs)==1 yields 0.0; harness_headers.py misses import_module(name=...) and loop-body import before pin
bus-nonce: 05188dade30d9624fda6c4401213e284f1e8d32b

Round 4 (re-cut owed per dev/governance/roles/fix-review.md line 136).
Prior PR approvals on GitHub: 1e82db41f389 (mandate 7995383668), f2fb30c029ef (mandate 7995383668), e01f282811de (mandate 7995383668).
Reviewed head: e01f282811dec197be5ee1788e5ccb76dd4eeec1
Merge base: 5058e9d1086f91df5e33afec140ce3120f1197e2
origin/main: 4d5b96bb01332597d49d4138b425ee278c4b6766 (delta vs merge base: tools/ci/selftest_closures.json only; zero dev/governance/roles/ drift)
git merge-tree --write-tree origin/main e01f282811de: clean (exit 0, tree 89a2cc71d18a622c858319574c98925044312904)
Forbidden paths (custom_components/, VERSION, *manifest.json, RELEASE_NOTES.md): empty diff.

## Blocking defects

1. `tools/audit/regret_oracle.py:408-412` (dead zero guard in newly added M9-2 promise slicer)
   - Code checks `if p_start is not None and step_m:` and then `if step_s <= 0: raise Refuse(... "non-positive step_minutes ...")`.
   - Because `0` and `0.0` are falsy, `step_minutes=0` bypasses the `step_s <= 0` guard and falls through to `else: c_model += float(costs[-1])`, double-counting midnight-crossing promises (returns `48.0` instead of raising `Refuse`).
   - Fix: change line 408 to `if p_start is not None and step_m is not None:` (and pin `step_minutes=0` raising `Refuse` in `self_test()`).

2. `tools/audit/regret_oracle.py:413` (unvalidated single-point promise in newly added M9-2 slicer)
   - `for i in range(len(costs) - 1):` silently accumulates `0.0` when `start` and `step_minutes` are set with `len(costs) == 1` (malformed per `custom_components/heatpump_optimizer/accuracy.py:663`, which requires `len(cost) >= 2`).
   - Fix: raise `Refuse` when `len(costs) < 2` inside the dated-promise branch (and pin in `self_test()`).

3. `tests/harness_headers.py:927-936` and `tests/harness_headers.py:964-970` (incomplete newly added pin-order predicates)
   - `_numeric_mod_hits` inspects only `node.args[0]`, so `importlib.import_module(name="numpy")` before pins returns `()` instead of `("pin",)`.
   - `contract_defects` calls `_scan_pin_stmt(stmt, pinned, const_seqs)` before `_first_num_in_node(stmt)`, so `for k in (...): import numpy; os.environ.setdefault(k, "1")` returns `()` instead of `("pin",)`.
   - Fix: check keyword `name` in `_numeric_mod_hits` for `import_module`, and check `_first_num_in_node(stmt)` before `_scan_pin_stmt(stmt, ...)` (or reject numeric imports inside compound pin loops) with tests in `main()`.

## Non-blocking notes

Note: class-open: `tools/policy/brief_lint.mjs:1067` `PLAYBOOK_STATELESS_RULES` `playbook round` regex `/\b(?:round[- ]?\d+|(?:audit|wave)-r\d+)\b|\bR\d+-[A-Z0-9]+/gi` misses underscore spelling `round_12` and bare `r12` (it catches `round 12`, `round-12`, `round12`, `audit-r12`, `R12-TEST`, subsections, versions, dates, and issue/PR numbers).
Note: ci-wait: at review time CI run `52138794968` on `e01f282811de` still had `governance / instrument-self-tests`, `tests / closures`, and `tests / coverage` in progress; two earlier `gate` runs (`52138795059`, `52138807554`) failed solely with `FAIL run(s) [52138794968] at this head are still being judged; their gate decides`; `tests / nightly-status` failed for pre-existing `main` nightly run `52033890447` (`slow`, `aa618b5`).
Note: carry-missing: PR #4955 body `## Head` contains stale duplicated recarry notes for `f2fb30c029ef`, while `dev/programme/HANDOVER.md:3` still records `updated-for: df1b732a1bc45d6b2878ac481414872bb517ddec` (paperwork only, C5).
Note: harness: `tools/audit/seat/content_guard.py --self-test` hung when stdin was kept open on a non-tty background shell (passes in 8 s with `</dev/null`; pre-existing `g("hash-object", "-w", "--stdin")` behavior, not introduced by this PR).
Note: harness: `dev/audit/harnesses/r10_slot_floor_twins.py` exits 0 (`unclassified_seams=0`) with pre-existing `pump_arbiter._observe (ledger row) -> AttributeError` on 10 probes (unchanged by the thread-pin header addition).

## Verified clean

- `e01f282811de` (`fix-review.md:8`): restores `<nonce first 8>`; `cloud_relay.sh --self-test` passed `601 checks, 0 failed` including `the probe layout fix-review.md states relays`.
- `b083927a4cfa` (`D7.M9`): `rotation.json` and `scopes.json` (`s3`) both list `M9`; `check-wave-script.mjs` passed `329 passed, 0 failed`; `check_scopes.py --repo .` passed (`seats=81`, `unclassified=0`).
- `f2fb30c029ef` (`tests/entities.py` `#2227`): `dev/governance/` now cites only `dev/audit/rounds/round4/D11/dora_keys.py` by full path (`COMMON.md:52` shortened `D12/units.py`); live floor `>= 1` keeps `dora_keys.py` live and planted `units.py`/`codeowners_gap.py` controls intact.
- `regret_oracle.py:373` (`if v is not None` on `options`): matches `custom_components/heatpump_optimizer/entry_config.py:504` (stored `None` is no value under v4.0.0 T3).
- `policy_lint.mjs`: `0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`.
- `policy_lint.mjs --budgets`: all per-file and aggregate caps pass (`fix-review.md`: `140/140 lines`, `~2719/2775 tokens`; `corpus`: `~70496` within `71488+500`; `always-loaded`: `~3581` within `3349+500`).
- `brief_lint.mjs`: `0 error(s) across 43 file(s)` and playbook stateless fixtures pass.
- `role_pack.py check`: all 8 roles `ok`.
- `ref_privacy.py --check`: `0 refused`; `tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `.claude/hooks/stop-selfcheck.sh --self-test`: `42 passed, 0 failed`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25).
- `harness_headers.contract_scan(None, LEGACY_CONTRACT_EXEMPT, Path('.'))`: `[]` (`probe_scrub_mixin.py` calls `importlib.import_module("heatpump_optimizer.entity")` and is frozen round-10 evidence).
- `p11_write_record.py --controls`: `RESULT controls_classes=1 failed=0`.
- `review_packet.py --self-test`: passed (via background task before structure ratchet).
- `regret_oracle.py --self-test`: `SELF-TEST passed (80 arms)`.
- `content_guard.py --self-test </dev/null`: `SELF-TEST PASS`.
- `r10_heat_meter.py`: exit 0 (all 5 arms).
- `carry_audit.py --repo . check`: `CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)` (exit 0).
- `policy_lint.mjs --pr-body`: `PR-BODY: 0 error(s)`.
- Targeted mutation proofs all killed (see `evidence/mutations.txt`): `ro_M9_1_options`, `ro_M9_2_slice`, `ro_decode_row`, `cg_nul`, `cg_crlf`, `r10_hm_config`, `r10_hm_kwargs`, `hh_try_late`, `hh_imp_late`, `brief_lint` (`section_off` and each rule), `p11_write_record` `OUTSIDE`, `review_packet.unread_state` `.strip()`.

RESULT verdict=blocked
RESULT head=e01f282811dec197be5ee1788e5ccb76dd4eeec1
RESULT class=code-defect
RESULT round=4
RESULT blocking_defects=3
