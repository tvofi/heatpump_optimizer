INCOMPLETE

# Trial for R13-ONE-FACT-ONE-OWNER

Heads stood on: main 33fe6194ce, settings table wip 62509fb9bc, card helpers 4fca91e5d5 (approved) and wip 013acfd5ac, one fit 91cbcb5a3d, honest saving wip 13a949ad93, measures honest b8605d7d6b. "Joined" is the last five merged by hand (the settings branch, one fit, honest saving with card helpers, measures honest).

## 1. Does the group's place in the plan stand? Not its score.
The plan credits this group +0.9773 from `literal_clone_copies`. With R13-SYSID-ONE-FIT (0.3265) and R13-SETTINGS-TABLE (0.3109) that is log2(98/32): 97 copies down to 31.
Measured with the corrected counter of R13-MEASURES-HONEST, copies in classes:

| tree | copies | classes |
|---|---|---|
| main, card helpers + honest saving, measures honest | 90 | 34 |
| one fit | 77 | 28 |
| settings table alone | 25 | 10 |
| joined | 25 | 10 |

The settings branch has already made the joins this group was to make. The 25 left only look alike, and the group's own fitness rule forbids folding them.
Smallest change: move the credit to R13-SETTINGS-TABLE and set this group's to 0. The round's total is not hurt: log2(91/26) = 1.81.
Wrong later if review takes the joins in name_match, const, defrost, store_schema, narrative or sysid out of the settings branch.
