Design review: approve 4e70edba68c29e2e4fffecf57d038e7f67677f8d

Round 2 of three, against `design-verdict/R11-OUTSIDE-DHW-SHORT-CHARGE` 0a4b0a70e5. Code read at origin/main d81251b243; no file under `custom_components/` differs from the note's base 4fc133a3e5 there, so every `path:line` the note cites holds. Nothing was rerun.

Round-1 points:
1. product-tradeoff-regression: answered. design.md section 3, change 1 now cuts R1's run only at its entry (a non-idle slot whose left slot belongs to an idle step, or slot 0 of a stopped plan) and keeps today's end, so an idle step still continues a run to its right (`duty_legs.py:155-158`, the forward fill in `_mode_runs`). Point 1's case, rule "space", step 1: the hot-water slot's left slot is the same step's heating slot, never an entry, so its run keeps today's 5 + 30 min and R1 leaves it at dhw 5. The case is named in section 1 and pinned by the failing test; the sweep and the null now cross rule {"dhw", "space"} and the stopped flag; the invariant is corrected (section 3, "A leg followed by idle steps keeps today's run length").
2. class-open: answered. Section 4's grep now catches positional calls and names `duty_switch.py:569`. Change 2 keeps the flag on `_Record` beside `solve_before`, set in `_fields` (`duty_switch.py:696`) from `running_signal.running_now` (`running_signal.py:164`, already read by `duty_switch.py:521` and `:648` through the record's own `signal`), and both `entry_rule` callers (`duty_switch.py:569`, `optimizer.py:279`) pass it. The parity test (`_fields` -> `optimizer._leg_rule` equals `duty_switch.leg_rule`, `served_leg` at step 0 against `plan_legs`) kills either caller dropping the flag.

Steps 1-6:
- Seam: `duty_legs.py` owns the rule; `duty_switch.py` writes only its own `_Record`; `optimizer.py` gains one config field beside `optimizer.py:2823`. No new write path into another module's state.
- Shape: the only behaviour that moves is a split step whose hot-water share is entered from an idle step or a stopped start, which #3805 names; the step-0 stopped case is the same class at the plan's left edge.
- Siblings: the note's grep reproduces at origin/main (`duty_legs.py:45,67,98,101,145,193,213,359`; `duty_switch.py:481,517,518,569,612,614,621,626,696,698,700`; `optimizer.py:275,277,279,299,366,462,465,2823`). `optimizer.py:462` (`switch_weight(..., _leg_rule(opt))`) is a reader the note's list omits beside `:465`; it reads `_leg_rule` unchanged, so it is no revise point.
- Evidence: the failing case fails at the base (round-1 verdict's reproduction); null and control separate; no finder harness exists for an outside report and the note says so; goldens by `env_drift.py --all`.
- In flight: of the open `design/*` refs, only `design/R11-OWNER-MODE-LEGS` (merged as #3869, stale ref) and `design/r11-outside-dhw-short-charge-r2` f6af5a1f96 name this seam's symbols; the latter's design.md is byte-identical to this one (`git diff 4e70edba f6af5a1f96` is empty), so no second design claims the seam.
- Cost: three production files and tests, size M; serial after #3907 for the `optimizer.py` hunks, as section 6 says.

Non-blocking notes:
- The note's new fixer item for the `optimizer.py` structure payment reuses id d4, which round 1's d1-d5 already holds; the fixer cites it as d7 or quotes both. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE (item d4)
- `optimizer.py:462` joins section 4's list of unchanged `_leg_rule` readers when the fixer re-runs the grep. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE (item d6)

No decision is routed: none is open.

Seat tokens: the harness reports none for this seat.
