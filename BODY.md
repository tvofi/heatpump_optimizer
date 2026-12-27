Round 12 `R12-CLASS-CLOSE-GOV` Part 1 (independent, non-conflicting carries): lands standalone tooling, harness, and policy-text carries on `origin/main` (`df1b732a1bc4`) without touching `custom_components/`, `tests/closures.json`, `tests/structure_budgets.json`, `dev/governance/dimensions/D15.md`, `dev/programme/RULINGS.md`, `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`, and without raising any `policy_budgets.json` cap.

### Tooling, harness, and test fixes (9 files)
- `tools/audit/seat/review_packet.py`: strip trailing newline from `git rev-parse --git-common-dir` in `unread_state()` and pin in self-test.
- `tools/audit/seat/content_guard.py`: strip CR endings in `on_main()` so unchanged CRLF lines on main are not re-charged, skip passing NUL-bearing lines into `git grep -f -` (fail-closed with path reported instead of aborting with `unreadable git grep`), include paths on genuine `git grep` failure, and pin both in self-test.
- `tools/audit/regret_oracle.py`: guard `issued_forecasts.decode_row` to raise `Refuse` on malformed rows; merge `entry.options` over `entry.data` in `read_bundle` (M9-1); slice dated day-ahead promises by `start`/`step_minutes` across `[w0, w1)` so midnight-crossing 24 h windows do not double-count both days (M9-2); pin all three in self-test.
- `tools/audit/classes/p11_write_record.py`: resolve unshadowed external module names in `Package._type` to `OUTSIDE` so `os.write` is not misread via a namesake package field named `write`.
- `tests/harness_headers.py`: detect `importlib.import_module` and `__import__` numeric imports and check module-level compound statements (`try:`, etc.) in execution order before later pins; exempt frozen round-10 evidence `dev/audit/rounds/round10/catchup/arch-s2/probe_scrub_mixin.py` in `LEGACY_CONTRACT_EXEMPT`; pin in self-test.
- `dev/audit/harnesses/r10_slot_floor_twins.py`: add the thread pin loop before imports (caught by the tightened `contract_scan`).
- `dev/audit/harnesses/r12_refusal_reach.py`: include the failing check tail output when `null` or `reach` exits non-zero.
- `dev/audit/harnesses/r10_heat_meter.py`: update stand-in `Gate` with `self._config = {}` and `**_kwargs` on `_learning_frozen` so all 5 arms run cleanly.
- `tests/structure.py`: add `Awaitable` and `Coroutine` annotated cases pinning `annotation_shape`.
- `tools/audit/archscore/ABOUT.md`: clarify C26 follows labels across modules "by a relative import".

### Policy, decision, dimension, and playbook text (15 files, zero cap raises)
- `dev/governance/decisions/0018-objective-function.md`: drop "from round 12" gating wording and update the `rule` row note on instance dates.
- `dev/governance/roles/proposal-triage.md`, `dev/governance/roles/orchestrator.md`: owner order (2026-12-26) that proposals are triaged and built before round close; drop "From round 11" in `orchestrator.md` section 2b. (Cited `docs/decisions/` paths in `orchestrator.md` and `fixer.md` are intentionally retained because `policy_lint.mjs` `EXCLUDED_BECAUSE_CITED` keys on those canonical paths.)
- `dev/governance/roles/designer.md`, `design-review.md`, `fix-review.md`: owner orders (2026-12-25 and 2026-12-26) on simple/general solver and control changes, D7/D12 check pointers, and the verbatim mechanical-check-before-AI rule.
- `dev/governance/roles/COMMON.md`: test-house rule (own config path, coordinator settings, settled start, 30 min re-plan with 2 h form maximum beside it).
- `dev/governance/roles/standing-dispatch.md`: three-queue routing rule referencing `queue_pre_flight.py`.
- `dev/governance/dimensions/D0.md`, `D2.md`, `D7.md`, `D8.md`, `D9.md`, `D12.md`: owner decisions (2026-12-26) — forecast departure, money-scale invariance & zero/negative/mixed solves, special-case enumeration (referencing `audit/r12-special-cases-judge`), sensor role plausibility, alternating real-house release speed comparisons, and matrix non-regression/coverage reporting.
- `dev/audit/README.md`: replace closed `#201` references with `#3394`, point live roster wording at `handoff/audit-r12-roster`, remove stale round-10/v10.0.0 wording from standing headings (keeping `standing-roster.md` untouched until R8 deletes it with its references).

### 48-carry disposition table (0-based indices on `R12-CLASS-CLOSE-GOV`)

| Carry | Status | Disposition / proof |
|---|---|---|
| 0 | split | `tests/structure.py` `Awaitable`/`Coroutine` pin fixed in P1; `D7-s1-03`, `D7-s1-04` (needs owner ruling), entry census quoted `Any`, `private_cross_module`, `ABOUT.md` note deferred to P2 |
| 1-9 | deferred-P2 | Archscore scorer halves (`#4672`, `#4677`, `#4683`, `#4685`) — need scorer-wide recalibration at round end |
| 10 | deferred-P2 | `D14-k1-14` / `#4557` (4 synchronous handlers in production modules owned by open PRs) |
| 11 | deferred-P2 | `D9-s3-05` (`tests/cycle_lane.py` lower retained-memory floor needs quieter measurement) |
| 12 | fixed-P1 | `tools/audit/regret_oracle.py` `read_issued_forecasts` guards `decode_row` and raises `Refuse` |
| 13 | fixed-P1 | `tools/audit/seat/review_packet.py` `unread_state()` strips trailing newline |
| 14 | fixed-P1 | `dev/governance/decisions/0018-objective-function.md` `rule` row updated |
| 15 | deferred-P2 | `debugger._trace_cuts` pin in `tests/debug_collect.py` (owned by open PR `#4945`) |
| 16 | fixed-P1 | `tools/audit/classes/p11_write_record.py` `_type()` resolves unshadowed external module names to `OUTSIDE` |
| 17 | fixed-P1 | `tests/harness_headers.py` `contract_defects` catches compound-statement and `importlib`/`__import__` late numeric pins |
| 18 | fixed-P1 | `tools/audit/seat/content_guard.py` `on_main()` handles CRLF and fails closed on NUL bytes with path |
| 19-20 | deferred-P2 | Entry census quoted `Any` spellings and `private_cross_module` dynamic forms in `tests/structure.py` |
| 21 | deferred-P2 | Instrument proposal for `tests/nightly_ha.py` (no change owed before triage) |
| 22 | split | (1) `tools/audit/archscore/ABOUT.md` C26 row fixed in P1; (2) `metrics/common.py` alias-pin check deferred to P2 |
| 23-24 | fixed-P1 | `tools/audit/regret_oracle.py` M9-1 (`options` merge) and M9-2 (midnight-crossing promise slicing) |
| 25 | deferred-P2 | M9-3 running-total energy store on installs older than window (needs dated counter in bundle or M9-1 source decision) |
| 26 | fixed-P1 | Simplicity/generality policy text in `designer.md` and `fix-review.md` (owner reviews before merge) |
| 27 | fixed-P1 | Three-queue routing policy text in `standing-dispatch.md` referencing `queue_pre_flight.py` (owner reviews before merge) |
| 28 | landed-on-main | `#4611` refused by owner (2026-12-25) and closed as not planned; nothing owed |
| 29 | fixed-P1 | `dev/audit/harnesses/r10_heat_meter.py` stand-in `Gate` updated; all 5 arms pass |
| 30 | fixed-P1 | Mechanical-check-before-AI verbatim rule added in `designer.md` and referenced by `design-review.md` |
| 31 | split | `Awaitable`/`Coroutine` pin fixed in P1; 3 harnesses reading learner internals and copy-census spellings deferred to P2 |
| 32 | fixed-P1 | `dev/audit/harnesses/r12_refusal_reach.py` prints failing check output tail on non-zero `null`/`reach` |
| 33 | deferred-P2 | Survey `23fe5d9eac36` (`b1`): 6 permanent rulings from `dev/programme/RULINGS.md` (owned by open PR `#4945`) + 3 homeless rules + remaining doc moves |
| 34 | deferred-P2 | `D7-s1-06` clone rule (`rt_58`/`rt_58b`/`rt_58c`) — routed to tools batch alongside c15 |
| 35-38 | split | Prior `#4924` carries: `#3314`, `#3637`, `#3922`, `#3761`, `#4635`, `#4636` already built per `probe/check-r12-unbuilt-ids-5b44b10d`; `#4616`, `#4621`-`#4629`, `#4631` in flight under `R12-GOV-selftest-refusals`; `#3369`, `#3706`, `#4632`, `#4633`, `#4639`, `#4560`, `#3758`, `#4645` deferred to P2 |
| 39 | fixed-P1 | `D7.md`, `D12.md`, `designer.md`, `design-review.md`, `fix-review.md` updated (zero cap raise) |
| 40 | split | `D0.md`, `D2.md`, `D8.md`, `D9.md`, `COMMON.md` updated in P1; `D15.md` deferred to P2 (owned by open PR `#4945`) |
| 41 | fixed-P1 | `proposal-triage.md` and `orchestrator.md` freeze bullet updated to "before the round closes" |
| 42 | landed-on-main | Strike list confirmed (`#3314`, `#3637`, `#3922`, `#3761`, `#4635`, `#4636` built; `#4616`, `#4621`-`#4629`, `#4631` moved to `R12-GOV-selftest-refusals`); final issue closures wait for P2 |
| 43 | deferred-P2 | Missing real-install combinations for D12 universe and D15 register (`#3225`, `#3289`, `#4001`, `#4242`, `#4244`, `#3616`) |
| 44 | fixed-P1 | `COMMON.md` specifies 30 min re-plan with 2 h form maximum beside it |
| 45 | deferred-P2 | `fix-r12-selftest-time` (`round_metrics.py` pool via `fork_map`) — separate reviewed handoff branch (`handoff-body/r12-selftest-time`) |
| 46 | deferred-P2 | Text rule / `TEXT-PLACEMENT.md` (`D6-s7-21`, `#4394`) — no shared file text modified here |
| 47 | deferred-P2 | `tests/structure.py` dead-code rule following function-local imports (`level_floor_kw`) — deferred to P2 |

Note: class roll-up issue closures (`#4730`-`#4759`, `#3746`-`#3787`) and final `tools/audit/classes/ratchet.py == 0` sweep wait for Part 2 after all member groups merge.

## Approval

Pending owner approving review (`@tvofi`) before merge for the 14 policy files under `dev/governance/` (plus `dev/audit/README.md`). Owner rulings implemented here are cited from the `R12-CLASS-CLOSE-GOV` roster carries (2026-12-25 and 2026-12-26); zero `policy_budgets.json` or `*_budgets.json` caps are raised.

## Head

`da9e22602b7c3ec6e6cbeb985b506d733ada5b56`

## Mutation proof

- `python3 -I tools/audit/seat/content_guard.py --self-test`: `SELF-TEST PASS` (includes new checks: unchanged CRLF line on main is not charged again; NUL-bearing matching line fails closed with path instead of `unreadable git grep`).
- `python3 -I tools/audit/seat/review_packet.py --self-test`: `review_packet self-test: 168 checks, 0 failed` (includes new `unread_state` newline-strip check).
- `python3 tests/harness_headers.py --self-test`: new `contract_defects` assertions (`try_late`, `imp_late`, `imp_good`) passed; `contract_scan(None, LEGACY_CONTRACT_EXEMPT, Path('.'))` returned `0 defects` after pinning `dev/audit/harnesses/r10_slot_floor_twins.py` and exempting frozen round-10 `dev/audit/rounds/round10/catchup/arch-s2/probe_scrub_mixin.py`.
- `p11_write_record.py` synthetic `os.write` vs `self.write` check: passed (`writers: [('a.py', 'Writer.send')]`, `pipe_write` excluded); `python3 tools/audit/classes/p11_write_record.py --controls`: `RESULT controls_classes=1 failed=0`.
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r10_heat_meter.py`: exited `0`, all 5 arms (`point`, `counter`, `commanded`, `reset`, `integer`) completed.
- `python3 -m py_compile dev/audit/harnesses/r12_refusal_reach.py`: passed.
- `PYTHONPATH=tests/hastub python3 tools/audit/regret_oracle.py --self-test`: `SELF-TEST passed (80 arms)` (includes `decode_row` -> `Refuse`, M9-1 options-only sensors, and M9-2 midnight-crossing promise slicing).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (with `Awaitable`/`Coroutine` pinned in `annotation_shape` self-test).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`.
- `node tools/policy/brief_lint.mjs`: exited `0`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `git merge-tree --write-tree origin/main HEAD`: clean.

## Null control

- `origin/main` (`df1b732a1bc4`) fails `r10_heat_meter.py` with `AttributeError: 'Gate' object has no attribute '_config'`, passes `try_late` and `imp_late` in `harness_headers.contract_defects`, leaves `unread_state()` with a trailing newline, aborts `content_guard.on_main` with `Unread("git grep")` on NUL bytes and re-charges unchanged CRLF lines, leaves `read_issued_forecasts` unguarded on malformed rows, drops `options` sensors in `read_bundle`, and double-counts midnight-crossing promises.
- `ref_privacy.py --check` on the worker host matched that host's service account name substring inside three pre-existing repository string literals (schema tag in `regret_oracle.py:737` and state filename in `review_packet.py:376,1952`); zero real host paths, emails, or credentials appear in the diff.

## Figures

none

## Red checks

none

## Forward-carry

- Carry: R12-CLASS-CLOSE-GOV (Part 2 tail): carries marked `deferred-P2` or `split` in the table above, final `ratchet.py == 0` verification, and issue closures (`#4730`-`#4759`, `#3746`-`#3787`) once member groups and open PRs (`#4871`, `#4945`, `#4947`, `#4949`) merge.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
