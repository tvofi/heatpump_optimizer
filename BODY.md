test(seat): the `agy_compact_done.sh` self-test names the refusal for an unset `HPO_STATE_DIR` (part of #4623).

The existing check passed with the refusal removed, because a later guard also refuses. It now requires the guard's own message.

## Head

28951e8b493ecb3e4c4b17ff3db87b8d8378dd57

## Mutation proof

Hand mutant: `if [ -z "$S" ]; then` -> `if false; then` in `tools/audit/seat/agy_compact_done.sh`, then `bash tools/audit/seat/agy_compact_done.sh --self-test`: `FAIL refuses unset HPO_STATE_DIR`, 6 checks, 1 failed, rc=1.

## Null control

At the base the same mutant leaves the self-test green. At the head, unmutated, the self-test is 6 checks, 0 failed, rc=0.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
