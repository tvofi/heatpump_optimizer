Fix review: merge 96cb06eb1fb287f4a7e8ecb333de2017b459e58a

bus-nonce: 82bf5e4e6e6c37bb41ac97e94e2e0cd8

Round 1 (full review; no earlier verdict). Reviewed from a detached worktree at 96cb06eb1fb287f4a7e8ecb333de2017b459e58a, merge base 99d5cea938fce3eb7836ee9f6c272274def7d642.

## Notes

- Note: root-cause-unanswered: `tests / coverage-ratchet` went red on an earlier run in the range and `## Red checks` does not name it; `pr-contract / pr-contract` is red at the head for that reason alone (its log: "check `tests / coverage-ratchet` is red and `## Red checks` does not name it"), and `gate` is red only because `pr-contract` is (gate log: "FAIL pr-contract / pr-contract: failure (this run)"). This is a body fix and needs no head move. `coverage-ratchet` is green at the head (id 154864424525). Carry: dismissed: body paperwork resolved at merge by the orchestrator's body edit (card C5)

## Findings

- Residual: `MonthlySavingsSensor._waiting_for`'s `None if self._open_saving() is not None else ...` guard is redundant. Removing it leaves the harness at `RESULT checks=8 failed=0`, an equivalent mutant: `savings_wait_reason` already returns None for any open row whose `savings_sek` is not None. One edge differs between the two predicates. A non-finite `savings_sek` (NaN or inf) gives `payload_number` -> None, so the state is unknown, while `savings_wait_reason` -> None, so `waiting_for` is empty. The card then reads the row as neither waiting nor valued. The ledger does not emit a non-finite saving on any path this review drove, so nothing reaches it today. Carry: dismissed: equivalent mutant on an unreachable input; no defect at this head

## Evidence

- Mutation proof (step 1), re-run by hand against the finder's in-tree harness `dev/audit/harnesses/r11_monthly_savings_sensor.py` (ev/mutants_harness.txt):
  - L720 BOOLOP: failed=6.
  - L721 GUARD_OFF: crashes, rc 1.
  - L722 coverage->settled: failed=1.
  - L723 GUARD_OFF: failed=1.
  - L725 GUARD_OFF: failed=1.
  - L727 below_floor->fuel: failed=1.
  - L727 fuel->below_floor: failed=3.
  - `available` BOOLOP: failed=1.
  - `available` with the rows term dropped: failed=1.
  - Only the equivalent mutant above survives.
- Production revert: `sensor.py` reverted to the merge base, with the head's ledger, gives `RESULT checks=8 failed=6` (rc 1). The five withheld-open-month rows read `available False`, `waiting_for 'open_month_coverage'`, and the rollover row also fails. This matches the body's null control.
- Base null control (step 2/3): the harness on a `git archive` of the base's custom_components exits 1. It prints 5 FAIL (available False, waiting_for open_month_coverage), then an AttributeError on `savings_wait_reason`, which the base lacks. This matches the body. At the head: `RESULT checks=8 failed=0`.
- Card: `node tests/card.mjs` at the head exits 0 (`ALL CARD CHECKS PASSED`), with the four `savings learning row names its wait reason` checks ok. Under the body's mutant (`false &&` on the SAVINGS_WAIT_CODES branch): 4 CARD CHECK(S) FAILED. Dropping `fuel_unpriced` from SAVINGS_WAIT_CODES: 1 failed. Logs are in ev/card_*.log.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0`.
- D12 matrix (step 6): the body's 10-row table was checked against the R11-MONTHLY-SAVINGS block.
  - wood rows: basis missing, unpriced, priced, and old closed basis.
  - hybrid row: unpriced.
  - no-secondary rows: old basis, meter floor, and priced.
  - rollover and fresh-install rows.
  - Each row drives a real `MonthlyLedger` and is a check that passed above.
  - The other axes reach the sensor only through the row fields `estimated`, `savings_sek`, `old_basis` and `below_meter_floor`, which `savings_wait_reason` reads alone. I found no reachable row missing.
- Class (step 6): the class is waiting sensors that go unavailable while their attributes carry more than the missing value. The enumeration is subclasses of `_WaitsForEvidenceMixin`: six remain (ObservedCOP, PredictionAccuracy, PredictedIndoorTemp, ContractComparison, FrequencyAdvisor, WoodBurnAdvisor). That equals the body's six and the census's lowered `>= 6`, and none carries a multi-month table. The card's Savings tab (`_savingsPageHtml`) reads `attributes.savings_months` without gating on state, so an unknown, available sensor renders the closed rows.
- Claims and versions (steps 4/5): the three-dot diff touches no golden, no claim file, no `VERSION`, no manifest and no RELEASE_NOTES. The ciproxy run's scoped `tests/golden.py` passes (ev/ciproxy-RESULT.md). I did not run `env_drift.py --all`: its invocation here tried to add baseline worktrees and refused, and no fixture moved in the diff.
- Moved numbers (step 14):
  - Two `sensor.py` killed_by pins were deleted. They anchor lines of the removed `_waiting_for` body, so the deletion is earned.
  - Six new `ledger.py`/`sensor.py` pins come from `mutation-autofix`.
  - `closures.json` gains the new harness.
  - The structure and archscore figures come from ciproxy (`structure rc=0`); the body states dS +0.0000 NULL.
- Actuators (step 16): no actuator write path touched.
- Conflict (step 13): `git merge-tree --write-tree origin/main 96cb06eb` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`).
- CI: cloud CI ref ciproxy/4340-96cb06eb reads `VERDICT: PASS` at this exact head (`MODE: SCOPED -- 32 script(s) run`, selftests rc 0, structure rc 0). The brief has it replace the GitHub gate. `merge_train.py classify` reads `RED 96cb06eb1fb287f4a7e8ecb333de2017b459e58a pending: none red: gate` (rc 1). That red is the pr-contract body red noted above.
- Red checks outside the owed set: `tests / replay` and `tests / nightly-status` are red, are not in `merge_train.py owed-reds`, and are neither answered nor a block.
- Head (step 7/12): the PR head read via REST is 96cb06eb1fb287f4a7e8ecb333de2017b459e58a, the same head the body names and the one measured here.
- Carry: the body's Forward-carry is `none`, and its one Friction item is dismissed with a marker.
- Comms: seat_comms.sh init printed nothing; heartbeat ran.
