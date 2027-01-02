INCOMPLETE
# Second reader from the home's side: R13-SEAM-READINGS at 044abdd3fafb (base 33fe6194ce6a)

No blocking finding so far. Reading done for 8 of the 14 findings; probes follow.

## Followed and found right, by reading
- The learners' freeze does not ask the slot table (`_freeze_facts` and `_reading_ok` use `health.readings`): a wrong row can hide a notice, never let a dead sensor teach.
- D14-s3-02: `InputReader(` is built only inside `entry_reader`; every production caller hands a clock.
- D1-s2-02: a closing read of None keeps the cycle's mean when half the cycle is metered; the learners still skip that interval.
- D7-s3-10: one `_read_slot` by table. D2-s2-78: a supply below 0 C refuses the estimate.
- D2-s1-73: one verdict per cycle, `seed()` answers the learner too.
- Zone groups: the ratios and the house loss learn only from groups read at both ends, so the first day's step from a carried to a measured temperature is not taught.

## Unread so far
- solar forecast ceiling on short periods, valve target that goes away, hot water off with one store, room source caps, scenario offer, tests named for D1-s3-75 and D14-s3-02.
