Fix review: blocked baa13de515e4454a47240fea417de131ed2d02d8 code-defect: regret_oracle.py step_minutes=0 bypasses step_s<=0 Refuse guard (returns 48.0), len(costs)==1 yields 0.0, and bool/non-finite/string/naive promise inputs misparse or raise raw errors; harness_headers.py misses import_module(name=...) and loop-body numeric imports before pins

bus-nonce: 0ed3bf11b521d8e1f260aaa017e714d8

Round 5 (re-cut owed per dev/governance/roles/fix-review.md line 136).
Reviewed head: baa13de515e4454a47240fea417de131ed2d02d8
Merge base: 555db4e38bb400f5d30012912511ef78b0aa6c05
origin/main: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af (zero dev/governance/roles/ drift vs merge base)
git merge-tree --write-tree origin/main baa13de515e4454a47240fea417de131ed2d02d8: clean (exit 0, tree 21f10d14674424aa9f664f61e790012432d1290f)
Prior review: 71c861ea41cc81a644c1e791b0d03503ee53b9f5 (refs/heads/probe/rev-4955-05188dad), Round 4 blocked at e01f282811dec197be5ee1788e5ccb76dd4eeec1.
review_carry.py e01f282811dec197be5ee1788e5ccb76dd4eeec1 baa13de515e4454a47240fea417de131ed2d02d8: FRESH-REVIEW (exit 1; e33257563eb4fab5a20ccd15e9b8c80faeeb7898 is not the automatic merge of its parents).
Merge resolution check (e33257563e; tree identical to baa13de515e4454a47240fea417de131ed2d02d8):
- dev/governance/decisions/0018-objective-function.md retains both bugclasses.json and fold_ledger.py yield / session_yield.py clauses.
- dev/governance/dimensions/D7.md drops last_buffer_trajectory matching 555db4e38b.
- dev/governance/roles/designer.md retains fixer.md step 17.
- dev/governance/roles/orchestrator.md retains deferred, refused or logged with numbers.
Forbidden paths (custom_components/, VERSION, *manifest.json, RELEASE_NOTES.md, claimed_drift files, *budgets.json): empty diff vs merge base.

## Blocking defects (unresolved from Round 4 plus newly probed input paths)

1. tools/audit/regret_oracle.py:412-416 (falsy zero guard and unvalidated promise timing/step)
   - Line 412 checks `if p_start is not None and step_m:` before `if step_s <= 0: raise Refuse(...)`. Because 0 and 0.0 are falsy, step_minutes=0 and step_minutes=0.0 bypass the guard and fall through to `else: c_model += float(costs[-1])`, returning 48.0 on the midnight-crossing bundle instead of raising Refuse (control step_minutes=-60 raises Refuse).
   - Simulated patch `step_m is not None` raises Refuse for step_minutes=0.
   - Additional unvalidated dated-promise inputs outside the try/except block (lines 368-381) diverge from custom_components/heatpump_optimizer/accuracy.py:663: step_minutes=True is accepted as 1.0 min (returns 10.0), step_minutes=nan/inf/'abc' raise raw ValueError instead of Refuse, and naive p_start vs tz-aware window raises raw TypeError instead of Refuse.
   - Fix: trigger dated-promise parsing on `p_start is not None and step_m is not None`, reject bool and non-finite/non-positive step_minutes and naive/unparseable start timestamps with Refuse, and pin each case in self_test().

2. tools/audit/regret_oracle.py:417 (single-point dated promise silently returns 0.0)
   - `for i in range(len(costs) - 1):` accumulates 0.0 when start and step_minutes are set with len(costs)==1 (malformed per custom_components/heatpump_optimizer/accuracy.py:664, which requires len(cost) >= 2).
   - Fix: raise Refuse when len(costs) < 2 inside the dated-promise branch and pin in self_test().

3. tests/harness_headers.py:924-933 and tests/harness_headers.py:961-967 (incomplete pin-order predicates)
   - _numeric_mod_hits inspects only node.args[0], so importlib.import_module(name='numpy') and __import__(name='numpy') before thread pins return () instead of ('pin',). Control positional import_module('numpy') returns ('pin',).
   - contract_defects calls _scan_pin_stmt(stmt, pinned, const_seqs) before _first_num_in_node(stmt), so both `for k in (...): import numpy; os.environ.setdefault(k, '1')` and partial-pin `for k in (...): os.environ.setdefault(k, '1'); import numpy` return () instead of ('pin',).
   - Fix: inspect keyword `name` in _numeric_mod_hits for import_module / __import__, and check _first_num_in_node(stmt) before crediting pins from _scan_pin_stmt(stmt, ...), with assertions in main().

## Non-blocking notes

Note: class-open: tools/policy/brief_lint.mjs PLAYBOOK_STATELESS_RULES `playbook round` regex misses underscore `round_12` and bare `r12` (confirmed returning [] while `round-12`, `round12`, `audit-r12`, `R12-TEST` are refused).
Note: harness: bash tools/audit/seat/cloud_relay.sh --self-test timed out at 600s under concurrent CPU load (stopped inside ledger: dispose); static inspection confirms tools/audit/seat/cloud_relay.sh:1326 substitutes `<nonce first 8>`, matching dev/governance/roles/fix-review.md:8.
Note: harness: full tests/entities.py, full tests/harness_headers.py, and ci_predict.py were not re-run in this review; live CI check-runs were not queried because gh is out of scope for this cloud review seat.
Note: carry-missing: dev/programme/HANDOVER.md:3 records updated-for: df1b732a1bc45d6b2878ac481414872bb517ddec and handoff-body/r12-pr4955-r2:BODY.md names a24ac9edbf0b414bde5b54cfc8a3ce1a3b096608 (paperwork only, C5).

## Verified clean

- Policy/governance: rules_sync.mjs --check (rc=0), policy_lint.mjs (rc=0, 0 errors across 58 policy files, 98/329 fixture pins), policy_lint.mjs --budgets (rc=0; fix-review.md 140/140 lines, ~2720/2775 tokens; always-loaded ~3595 <= 3849; corpus ~70378 <= 71988), brief_lint.mjs (rc=0, 0 errors across 43 files, PLAYBOOK ok), check-wave-script.mjs (rc=0, 329 passed, 0 failed), check_scopes.py --repo . --ref HEAD (rc=0, seats=81, D7 universe=145, unclassified=0, harness citations=0), role_pack.py check (rc=0, 8/8 ok), ref_privacy.py --check (rc=0, 0 refused), tmp_paths.py --check (rc=0, 0 refused), stop-selfcheck.sh --self-test (rc=0, 42 passed, 0 failed).
- Structure/claims/carry: tests/structure.py (rc=0, STRUCTURE RATCHET PASSED), tests/env_drift.py --claims-only origin/main (rc=0), carry_audit.py --repo . check --body <r2-body> (rc=0, 1 routed, 0 unrouted, 0 bad destinations), policy_lint.mjs --pr-body <r2-body> (rc=0, 0 errors; red-history skipped without --head).
- Tool self-tests & harnesses: regret_oracle.py --self-test (rc=0, 80 arms), content_guard.py --self-test </dev/null (rc=0, PASS), p11_write_record.py --controls (rc=0, failed=0), review_packet.py --self-test (rc=0, 168 checks, 0 failed), dev/audit/harnesses/r10_heat_meter.py (rc=0, 5 arms), fold_ledger.py check (rc=0, 0 violations), harness_headers.contract_scan live tree ([]).
- In-memory mutations (ev/mutations.txt): ro_M9_1, ro_M9_2, ro_M9_1_none_override, hh_try_late, hh_imp_late all killed; review_packet.unread_state strips trailing newline.
- #2227 check: dev/governance/dimensions/D13.md retains full path dev/audit/rounds/round4/D11/dora_keys.py.

RESULT verdict=blocked
RESULT head=baa13de515e4454a47240fea417de131ed2d02d8
RESULT class=code-defect
RESULT round=5
RESULT blocking_defects=3
