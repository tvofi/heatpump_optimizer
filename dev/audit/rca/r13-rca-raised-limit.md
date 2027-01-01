# r13-rca-raised-limit: a raised lower limit was published without its source (#5066)

**Cause.** `comfort_floor.raised_floor` joins the setting, the margins, the room lift and the mold guard into one array and returns only the result to the plan. `slot_drivers._missed_floor` published that value as `limit_c`, and the card printed it as "its minimum".
**Process state.** (a).
**Countermeasure.** None new. #5077 publishes the setting and the source and checks both. The one list of limits with their reasons is R13-CAPS-AND-FLOORS. One line for D4's brief is proposed.

## Reproduction

`probes/p5066.py` on `refs/heads/probe/pre-t-rca-r13-hotfixes`: the reported house solved, lower limit 19.5 °C, target 21 °C.

| tree | mold guard on | null: guard off |
|---|---|---|
| v12.0.0 | limit 21.0, setting and source not published | limit 19.5, not published |
| fix, 4989674191 | limit 21.0, setting 19.5, `mold_guard` | limit 19.5, setting 19.5, `none` |

## Which change brought it

#4937 (`326a15010f`, v11.3.1), which wrote the sentence and the `floor` field. The mold guard has raised the floor since #52 (v4.0.0), without a sentence that gave the number.

## Process state: (a)

No rule asked for it. D4's criteria cover layout, contrast, targets, keyboard, field help and defaults (P1 to P4, F1 to F4, I1 to I3). None says that a number shown as the user's limit must be the one they set, or say what moved it. D8 checks that a value is sane, and 21 °C was the right value. The card's test data had `limit_c: 18` with no setting beside it, so no test could see a difference.

Found by: the owner on a live installation; no finder. Owner: D4. The brief lacks a step: put each limit a sentence names beside the setting, in a house where something raises it.

## Reach

#5077 lists the places that show a raised floor. The repair notice had the same fault and is repaired there. In the card at the fix, `limit_c` is read only by the why-now sentences, and the other texts with a raised floor carry no number.

## Cost test

Minutes of wall-clock per release. Open 7.0 h from report to fix; one escape in the 6 releases that had the sentence, an estimate: 70 min. The two solves of the probe cost 1.2 s, 0.8 min over 42 runs. The shipped check pays. A general rule on the card's wording is not priced, since nothing measured says how often it would fire.
