# BLOCKED: R11-RECUT-cop-ask-band (fixer)

Question: Which unblock does the owner choose for option A, and will the owner confirm the 2026-11-21 ruling in dev/programme/RULINGS.md? Until both are answered, no build starts on this group.

Base: 69c36b44489d7f647ab64725fc361f0b33a6f4a2 (origin/main at dispatch; unchanged at this seat's fetch).

Why the seat stops, each read at the base:

1. The approved design is a stop, not a build. design.md at 3466373da4 section 0
   reads "Do not dispatch on this note", and the verdict at
   design-verdict/r11-recut-cop-ask-band 7691fa4c45 reads "Approved as a stop.
   ... It does not cover a build." The verdict says no fixer is dispatched
   before a later verdict quotes the owner's ruling on these two open decisions:
   - choose an unblock: (1) a closed fixture whose production-plan asks stay
     inside FOLLOW_ASK_SPAN and stay unlearned at the base, built as the failing
     test (with item dr-ask-2's justification); or (2) a ruling that the probe's
     verdict itself must leave pending (an ASK_FOLLOWS latch as the acceptance);
   - confirm the 2026-11-21 ruling that option A rests on.
2. The brief's precondition (owner_gate) is unmet. dev/programme/RULINGS.md at
   the base holds the 2026-11-18 ruling (carry 182 kept in round 11) and no
   2026-11-21 entry. The brief says the fixer dispatches once the owner confirms
   it there. Status: pending owner confirmation.
3. The after-edge is open. R11-OUTSIDE-COP-SOURCE (pull request 4013,
   fix/r11-outside-cop-source) has not merged; the brief says outside work lands
   first.

Nothing was built, measured or claimed. Carries 0-2 stay with this group
unchanged; carry 2's re-measure of design/R11-OUTSIDE-SELF-SETTING-PUMP
section 1 is owed at the merge base of the build, once one is dispatched.
