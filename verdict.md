Fix review: merge 45a2f8b85663cc80a5a7d1a8ba4c2da4e7e5eed3
pending-ci: gate

Group R12-OWNER-POWER-SWITCH-ON-STOP. This replaces the blocked verdict at the same head, `probe/pre-power-switch-on-stop-df511d10-local` (7c31586274). That review stands: no code was read again or run for this one. Its only block was finding A, class owner-confirmation, and it names no other open condition: "If tvofi confirms that the switch-on at a stop stands although some rows get dearer, this is `merge` at the same head."

## The condition

Met on 2026-12-25, about 08:33Z. tvofi: "Yes, the power switch cost is still OK". The answer is taken from the coordinator's record of it, not seen by this reviewer first hand. The question gave these figures: at most 0.07 kr for a 15-minute stop, 1.67 kr for eight hours, and 21 of 73 setups slightly dearer at a two-hour outage.

Those are the figures of the fixer's plant, and the two amounts are for rows where the pump left off missed neither hot water nor the minimum. The blocked verdict also holds higher ones, which the question did not give:

| outage | fixer's plant, dearest | first reviewer's own plant, dearest |
|---|---|---|
| 2 h | +1.37 | +2.56 |
| 8 h | +1.67 (body draft, every row: +1.72) | +9.35 |
| 24 h | +1.51 (body draft, every row: +5.14) | +14.88 |

In neither plant does the switch-on add an hour of cold tap or an hour under the minimum, and the median row gets cheaper or stays level, but for +0.007 at 2 h in the second plant.
Carry: dismissed: tvofi confirmed the cost; the higher figures are reported to the coordinator with this verdict

## Notes carried from that review

- B. After a failed stop, a switch that is unavailable at the start and comes back on keeps the hold until the optimizer's next on write.
Carry: R12-SEAM-actuation-feedback
- C. A late off that arrives in one write with a person's set-point is read as the person's.
Carry: dismissed: stated limit, the state holds no way to tell
- D. The published body was the first round's. It must name this head, and its two figures at 8 h and 24 h (+1.72, +5.14) are not printed by the committed harness.
Carry: R12-SEAM-actuation-feedback

## Not run for this verdict

Every suite, the mutants, the plants and the rows on a real Home Assistant. Their results at this head are in the replaced verdict. The full gate is still owed, and so is the join with the batch that takes this group.
