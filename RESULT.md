INCOMPLETE

Review of 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d. Heading for `changes needed`, for one small thing:

tests/env_drift.py --all against e6494df9 ends with rc 1: six coord_* fixtures moved (four leaves each, two texts of the setup catalogue from L1 part B) and tests/golden/claimed_drift.txt claims none of them. With six claim lines added it ends with rc 0. Every other whole run that has ended is green; tests/entities.py is being run again in a clean tree.
