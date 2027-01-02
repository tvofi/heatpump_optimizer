Implements the unblocked portions of `R13-AUDIT-UNIVERSE` (Parts A, B, E, and the `OPTION_KEYS` single-owner carry) on `handoff-wip/r13-hold-ledger-joined2` (`2f84075bd919`).

Parts C (`R13-SETTINGS-TABLE`), D (`R13-FINDER-RECORDS`), `E13-RULE-LINK` (planner must name the two classes), `D16-s1-78` (`assistant_flow.py` already gone; remaining `domain=?` lines are dynamic/uncalled wrappers), and the `calendar.py` platform-list carry are deferred — see `## Forward-carry`.

## Head

`2ae7f081d54f305e171f980d0f73f711b0b5df8f` (base `2f84075bd919e20df1bef111db879414b2e34b6d`).

## Mutation proof

- `tools/audit/fold_ledger.py`: planted `class_ratchet.json` listing `P1` with `status: "open"` fails `check()` with `RATCHETED-OPEN: P1`; setting `status: "barriered"` passes (`fold_ledger.py --self-test`).
- `tools/audit/product_reads.py`:
  - `D16-s1-05`: planted `inputs.py` imported by `FAKE_HARNESS` before script execution reaches `inputs-held` with 0 holds outside `PKG`.
  - `D16-s2-03`: planted `HeatPumpOptimizerCoordinator.write_outside` outside `pump_arbiter.apply` gets a coordinator pass and moves on `| baseline`, while `pump_arbiter.direct(FakeHass())` stays `outside every pass`.
  - `D16-s1-04`: `token_holds` returns `True` for every state in `census.STATES` given its recorded pass, `False` for `unavailable_any=False`, and `None` when the field is absent.
- `tools/audit/enumerate.py`:
  - `D1-s1-74`: planted `_await_process(job)` prints `['_proc copies its inputs']`.
  - `uncrossed-levels`: planted `D4.md` comma stays 1 level; dropping one `D16.md` item moves the count from 3 to 2.
- `tools/audit/regret_oracle.py`: `judge_gap(0.0, 49.249, 0.2) == "inside"`, `judge_gap(10.0, 49.249, 0.2) == "outside"`, `judge_gap(1.0, 10.0, None) == "undecided (thresholds.band_model_gap is null)"`.

## Null control

- Unmodified `2f84075bd919`:
  - `tools/audit/classes/p2_fact_twice.py --control` crashed with `AssertionError: thermal_model.py: 'if two_zone_mode == const.TWO_ZONE_MODE_ON:' found 0 times`.
  - `tools/audit/enumerate.py d1-solve-state` printed 4 lines (2 functions), omitting `_await_process` and `copies its inputs` callers.
  - `dev/audit/config/bugclasses.json` held `N-objective-as-money`, `N-orphan-doc`, `N-instrument-locator` as `status: "open"` while `dev/audit/config/class_ratchet.json` counted all three at 0.
  - `tools/audit/product_reads.py` `OPTION_KEYS` omitted `CONF_COMBI_STORE` on `combi_tank` relative to `tests/generality_matrix.py:OPTION_AXIS_KEYS`.
  - `tools/audit/enumerate.py` had no `uncrossed-levels` universe.

## Figures

- `PYTHONPATH=tests/hastub python3 tools/audit/product_reads.py --self-test` → `SELF-TEST passed (644 arms)`
- `python3 tools/audit/fold_ledger.py --self-test` → exit 0 (incl. 2 new `RATCHETED-OPEN` arms)
- `python3 tools/audit/fold_ledger.py check` → `88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries`, `0 violation(s)`
- `python3 tools/audit/enumerate.py --self-test` (pre-`uncrossed-levels`) → `SELF-TEST passed (186 arms)`
- `python3 tools/audit/enumerate.py d1-solve-state` → 11 lines (was 4 lines)
- `python3 tools/audit/enumerate.py uncrossed-levels` → 9 lines
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/p2_fact_twice.py --fixture` → `RESULT fixture.sites=22`, `RESULT fixture.total=0`
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/p2_fact_twice.py` → `RESULT seams_live=33` (matches `class_ratchet.json` `P2 count=33`)
- `PYTHONPATH=tests/hastub python3 tools/audit/regret_oracle.py grid --cells winter_typical/winter_cold` → `C_real=49.2490`, `model_gap=0.0000`, `band=inside`
- `node tools/policy/check-wave-script.mjs` → `385 passed, 0 failed`
- `node tools/policy/agreement.mjs --self-test` → `SELF-TEST 253 of 253 probes held`
- `node tools/policy/policy_lint.mjs --budgets` → `D16.md` `95/95` lines, `1523/1523` tokens

## Red checks

- `PYTHONPATH=tests/hastub python3 tools/audit/classes/p2_fact_twice.py --control` exits 1 (`RESULT control_sites=26`, `RESULT missed_sites=13`) because 13 non-planted `JUDGED` rows are already fixed on the tree; `--fixture` passes (`fixture.total=0`) and the 3 dead `PLANTS` `AssertionError` anchors are removed.
- `python3 -I tools/policy/agreement_py.py --out ...` exits 128 on the shallow clone (no `v6.5.0` tag); `agreement.mjs --self-test` passes (`253/253`) and `fold_ledger.py sync` generated `.claude/workflows/audit-find.js`.
- Not run locally on Mac (CI / quiet Linux box): full `regret_oracle.py --self-test` after edit (92 arms passed before edit), full `enumerate.py --self-test` after `uncrossed-levels`, `tests/class_ratchet.py`, `tests/entities.py`, `tests/card.mjs`, `prepr.sh`, `tools/audit/archscore`.

## Forward-carry

- `E13-RULE-LINK`: needs planner to name the two classes for `comment-readback.md` and `writing-for-agents.md`. Carry: R13-AUDIT-UNIVERSE
- Part C (`D12-s2-05`, `D12-s3-76`, `D12-s1-73`): waits on `R13-SETTINGS-TABLE` (`setting_ranges.py`). Carry: R13-AUDIT-UNIVERSE
- Part D (`D14-s3-01`, `E13-D12-LEDGER`, `E13-D16-LEDGER`): waits on `R13-FINDER-RECORDS` (`round12/JUDGE.json`, `round13/JUDGE.json`, `round13/product-reads/`). Carry: R13-AUDIT-UNIVERSE
- `D16-s1-78`: `assistant_flow.py` is absent; remaining 8 `domain=?` lines are dynamic/uncalled wrappers (`service_calls.py` / `enumerate.py:144`). Carry: R13-AUDIT-UNIVERSE
- `SURFACE_MODULES`/`P6_CONSUMER_MODULES`/`USER_PLATFORMS` derivation with `calendar.py`: `calendar.py` is absent on `2f84075bd919`. Carry: R13-AUDIT-UNIVERSE

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
