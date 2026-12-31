`ci_probe.py` refuses a dismissal message that would name this host. The self-test had a check for it, but with a probe whose write fails, so a lost refusal still looked like one. The check now uses a probe whose write succeeds, asks for the guard's own message, and asks that nothing was sent. Part of #4625; no code outside the self-test changes.

## Head

`a2044581bb244649652c61808d4624d71c951e99`

## Mutation proof

With the refusal in `do_dismiss` in `tools/audit/seat/ci_probe.py` replaced by `pass`, the self-test ends with exit code 1 and one named failure:

```
  FAIL  a session scratch path in a dismissal message is refused, and nothing is written
```

## Null control

The same mutant at the base commit leaves the self-test green, which is the defect. At this head, unmutated, the self-test is green.

## Figures

`python3 tools/audit/seat/ci_probe.py --self-test`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
