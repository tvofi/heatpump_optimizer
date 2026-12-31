`agy_compact_done.sh` refuses when no plugin state or root folder is set, but nothing noticed if that refusal was lost. The self-test now runs the real script without those settings and asks for exit code 2 and the guard's own message. Part of #4623; no code outside the self-test changes.

## Head

`a63921f1c29d5095fb5841c6c8587bae2e6eb05c`

## Mutation proof

With the guard's condition in `tools/audit/seat/agy_compact_done.sh` replaced by `if false; then`, the self-test ends with exit code 1 and one named failure (the message is cut here, it goes on with scratch paths):

```
  FAIL refuses unset plugin state and root folders (rc=1: REFUSED: sha 'deadbeef0000' matches neither
```

## Null control

The same mutant at the base commit leaves the self-test green, which is the defect. At this head, unmutated, the self-test is green.

## Figures

`bash tools/audit/seat/agy_compact_done.sh --self-test`

## Red checks

none

## Forward-carry

`tools/audit/seat/agy_compact_done.sh`: the refusal for an unset `HPO_STATE_DIR` has no live control at this head. Carry: #4623

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
