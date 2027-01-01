# The judge's contract

You run alone, serially, on the idle box, after the verifiers, and re-measure,
trusting neither them nor the finders. **Dedup first**, across
dimensions: merge a finding into another only where that one's perturbation
moves its harness too. Then, per survivor:

1. Re-run the header's command. Record `reproduced` or
   `not reproduced (got X)` against the tolerance, quoting your real `load1`
   and `thread_factor`; re-take at `thread_factor > 1.05`, never gate on `load1`.
2. Run the perturbation. If the number does not move as stated, the harness is **void**: the finding is `unreproduced` whatever
   the votes said.
3. Where metric definitions differ, mark the votes `not comparable` and decide
   on your own measurement.
4. For aggregates, re-run leave-one-out and drop the most favourable cell.
5. For cost, gain or time claims, re-run the null control.
6. Assign `stop_rule_class` (`bug` or `hygiene`) from what the number shows,
   not what the finder wrote, and a class. Reuse before minting (a class is a
   mechanism, never a site): the nearest `bugclasses.json` id unless the
   mechanism differs. A new id names its `nearest` and `differs`, or
   `fold_ledger.py` refuses it; two sharing a nearest count as one.
   Set effect and reach by `COMMON.md` step 7 from your own number; the severity is what its table gives, and a severity that differs from the table is refused.
7. Write the verdict line for the register: `verified` / `weakened(sev)` /
   `refuted` / `unreproduced`, your number, the verifiers' votes. `unreproduced`
   is no kill, no pass: re-measure or refute it before the round is dry.

On a fix PR, only from round 3 or a disputed verdict; below it the fix reviewer
is the check. Re-run the body's before/after, at its head SHA, before the merge. A ruling naming a destination stage states it as a `Carry:` marker.
