D5's text seat s4 held 4486 of its 4500 units, and four production changes are still to come. Two groups of whole files move out of it, in `dev/audit/config/scopes.json` only:

- `custom_components/heatpump_optimizer/r*.py`, 228 units, to s5.
- `custom_components/heatpump_optimizer/l*.py`, 217 units, to s9, whose block is the rest: leaving them out of s4's list is enough.

No cap changes, no file is without a seat, and no brief names the files of these seats.

s7 stays at 4472 of 4500. It holds one file, `tests/features.py`, so no move of whole files can relieve it. That file is frozen in lines, so its units can grow only by a rewording inside it.

## Head

e7e0fafda0edc98507a7be725b9cda82787774cb

On batch B, `f452357c7f3f660bd2367f16ba45f03e7cc067bb`, which merges first.

## Mutation proof

Not applicable: configuration only. `tools/audit/check_scopes.py` is the check that refuses a file with two seats or none and a seat over the cap.

## Null control

Every D5 seat but s4, s5 and s9 reads the same units before and after.

## Figures

`python3 tools/audit/check_scopes.py --repo . --ref e7e0fafda0edc98507a7be725b9cda82787774cb`: rc 0, coverage 22730 tracked files, 0 unclassified.

| D5 seat | before | after | room |
|---|---|---|---|
| s2 | 4353 | 4353 | 147 |
| s3 | 4225 | 4225 | 275 |
| s4 | 4486 | 4041 | 459 |
| s5 | 3925 | 4153 | 347 |
| s6 | 4077 | 4077 | 423 |
| s7 | 4472 | 4472 | 28 |
| s8 | 4079 | 4079 | 421 |
| s9 | 3981 | 4198 | 302 |
| s10 | 4039 | 4039 | 461 |

"Before" is batch B's head, counted with the same `text_ledger.py`.

## Unpinned sites

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) if a file batch B brings into the diff against main asks for it. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
