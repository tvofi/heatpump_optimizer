Design ready: ea37d07963c89fa2a4b2757acb62217c725e5ecc
# design-r13-hybrid-source-2 (`design/r13-hybrid-source`: design.md, spike/EVIDENCE.md)
Both blocking rules are changed, prototyped and measured; the third, the evidence, is supplied. #5170 is out of the order of commits.
1. A charge belongs to the order it began under: unasked is only one that begins after a control pass has written the gate under a Yes. Real coordinator, houses with a false hand-back, first round and now: charge under way at the change 2 and 0; after a boost 4 and 0; after a disinfection cycle 2 and 0. A charge the pump really starts itself is still caught. Carry: R13-HYBRID-SOURCE
2. Handed back, the source gets one try a day: the idle step stays at the gate until the tank reads within 3 K of the minimum, then the full set-point for 24 h. Carry: R13-HYBRID-SOURCE
3. Driven tank, 30 days, pump's own thermostat, real planner, source from 48 C, no supply switch (time trusted, pump kWh a day): charge under way at the change 0.1 %, 4.00 before and 100 %, 0.02 now; out for one day 34 %, 2.70 and 92 %, 0.32. The test, red on the old wording in 4 rows: `spike/test_charge.py`. Carry: R13-HYBRID-SOURCE
## The price, for the reviewer
- A source dead for good costs such a house 0.31 K h a day under the minimum in the use windows (second pattern 0.36; 0.03 in the first round, 0 today). Trying at every idle step costs 0.97; trying outside the use windows only never brought the source back. Carry: R13-HYBRID-SOURCE
## Notes answered
- Free solar power does not go into a held tank; the option's text says so. Carry: dismissed: the plan has no price for the source's heat
- The three kinds of house left out: tank sensor unavailable, combi tank in tank, Off with the option off; all the same to the digest. Carry: dismissed: accounted for in the note
- Reason codes: translated states and README's row, commit 4. Carry: R13-HYBRID-SOURCE
- Home Assistant's stop leaves the set-point at the gate; an orderly stop without the relay time is not covered there. Carry: R13-SAFE-STOP
- Time not booked in a hybrid house cut in mid-solve: a floor of 3 minutes in the books, not the hot water. Not measured again, the base lacks that group. Carry: R13-HUB-SPLIT
## Limits named in the note
- A pump that is not steered and starts above the source, a source that holds the tank within 3 K, and one that starts late and under 3 K above the minimum (trusted 54 %) keep today's plan, wholly or in part. Carry: R13-HYBRID-SOURCE
- The unsteered pump is shown in the pure test only, not in the real coordinator. Carry: R13-HYBRID-SOURCE
Checks on the prototype: score dS 0.0000, structure within budget, features_actuation 764 and features_dhw 240 pass; it applies to main 463533c559. Other suites were not run.
