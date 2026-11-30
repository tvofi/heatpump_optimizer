Fix review: blocked 39e7f7d13e1156d9d14e68bbe7d56f5693ba684c harness: mutants-stale: dev/audit/harnesses/r11_owner_fault_hold_mutants.py exits 2 at the head, 3 of its 41 mutant texts no longer match the tree

bus-nonce: fe653420599f12bdc8c621db822fae2f

## Block

- The PR's committed mutation harness, `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD`, the command the body cites for `RESULT mutants=41`, `RESULT survived=0`, exits rc=2 at this head: `STALE ledger faulted mark (pump_arbiter.py): the mutant's text is not on this tree once`, after 23 KILLED lines. The other 18 mutants never run (`ev/mutants-harness.txt`).
- Three mutant texts are stale. All three come from the seventh merge (`472583b60c` / `c42a2b8c37`, at `ad71969758`), and the harness has not changed since `2c26ee5a86`:
  - `ledger faulted mark`: `faulted=faulted)` is now `faulted=faulted,`, because `frost=held.frost_holding` follows it.
  - `switch gate wired`: `fault_hold.gate(..., supply_hold.hold_supply(` is now `fault_hold.gate(..., frost_hold.gate(`.
  - `cut-off entry wired`: `async_on_unload, entry=self.entry)` is now `..., entry=self.entry, frost_off=`.
- The body's figure for this harness was measured at `d8961f7a99`, before the merge that staled it. That makes the body's proof older than the tree it claims.
- Remedy: re-text those three mutants in the committed harness and re-run the harness at the new head. With exactly those three edits (`ev/harness-patch.diff`, a copy built by this reviewer, not the finder's), the run at this head reads `BASELINE 0 failing`, `RESULT mutants=41`, `RESULT survived=0`, rc=0 (`ev/mutants-patched.txt`). Each of the three re-texted mutants is KILLED (2, 2 and 1 failing). The production code is therefore proven at this head. Only the instrument that lands with the PR is broken.

## Findings

- Note: stale-figure: the body's `## Raise justification` quotes `lines` 105814 -> 106416 (at `787c13cefa`). At this head, main's manifest reads 105813 and the branch's reads 106415. `wc -l tests/features.py` reads 106415 and `git diff --numstat 908956ba3c HEAD -- tests/features.py` reads `609 7`, so +602 is unchanged and earned. `features_freeze.py --check` reads `HOLDS (0 refusal(s))`. Carry: dismissed: body figure, restated by this PR's next body
- Note: merge-undescribed: `18bad066a6` (origin/main `fd489d1698`) is not the automatic merge of its parents. Its own message names conflicts in `tests/features_frozen_budgets.json` and `tests/features_plan.py`, but the body's `## Head` gives no resolution for it. I read the resolution myself. T2x stays ahead of main's `#3795` section in `tests/features_plan.py`, and both sides are kept. The manifest reads 106415. Carry: dismissed: body paperwork, restated by this PR's next body

## Evidence

- Scope: the earlier `merge` verdict at `1dad6a1d4a` does not carry. `review_carry.py 1dad6a1d4a 39e7f7d13e` printed `FRESH-REVIEW` (`18bad066a6 is not the automatic merge of its parents`). I reviewed the delta (step 12) plus the committed harness. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- The delta is the automatic `git merge-tree` of `1dad6a1d4a` with origin/main `908956ba3c`, compared against this head. The resolutions are:
  - the `config_flow.py` option order: `fault_hold` after main's `heat_pump_fault_text_entities`;
  - the `diagnostics.py` import union, with `pump_arbiter`, `replay_doc` and `room_record` still imported on line 81;
  - `strings.json` and the translations, plus `docs/configuration.md` and `docs/architecture.md`: main's FAULT-TEXT rows, with the hold sentence added;
  - the D6 C35 `fault_log.py` entry, the `features_surface.py` closure gaining `fault_hold.py`, and T2x in `features_plan.py`;
  - carry 1 (`c162078be5`, `bd884fb019`).
- Carry 1 mutation proof (`ev/carry1-mutants.txt`): `tests/doc_claims.py` passes unmutated (`ALL 447 checks PASSED`). Stripping the hold sentence from the sv pre-fill rows gives `1 of 447 checks FAILED`, naming `config.device_prefill` and `options.modbus_prefill`. Stripping it from the `configuration.md` pre-fill row gives `1 of 447 checks FAILED`.
- Option-order mutant (`ev/order-mutant.txt`): the fault-hold block passes unmutated (`ALL 64 FEATURES BLOCK PASSED`). Moving the `fault_hold` field back directly after the fault alarm gives `1 of 64 FEATURES BLOCK FAILED`, the failing check being "after the fault alarm and its fault text".
- Cheap checks at the head (`ev/cheap-checks.txt`):
  - `git merge-tree --write-tree origin/main 39e7f7d13e` gives rc=0.
  - `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched.
  - `STRUCTURE RATCHET PASSED`.
  - The claim file adds one `config_flow` line under `claims-for: 10.1.11` (= `VERSION`). The only golden fixture that moved is `tests/golden/config_flow.json`. I did not re-run `env_drift.py --all`; that is CI's heavy lane.
- CI: classify still printed `WAIT 39e7f7d13e... pending: gate red: none` (rc=3) after about 27 minutes of polling (`ev/classify-log.txt`). The live check-runs at the head were `prelude` queued, `cancel-superseded` queued and `arm` skipped. No red is owed an answer at this head. `merge_train.py owed-reds` prints coverage-ratchet, fast (3.14), mutation, typing and validate-hacs.
- Round: ninth verdict on this PR (five earlier blocks: 7086861799, 7163644215, 7182878159, 7185782166, 7246301033; three merges). Each block was a distinct finding, not a repeat.
