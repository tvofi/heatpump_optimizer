The `--self-test` of `tools/audit/seat/ci_probe.py` now drives `Probe.record` with a line that names this host, and fails by name if the refusal is removed. Refs #4625.

## Head

`f080455ef07c2fdddd18cb6b3509115932974b0b`

## Mutation proof

With `raise Refuse(f"the log line would publish this host: {why}")` replaced by `pass`:

```
  FAIL  a log line naming this host is refused, and nothing is written
ci_probe self-test: 70 checks, 1 failed
```

## Null control

At the base the self-test is green with the refusal removed: `ci_probe self-test: 69 checks, 0 failed`.

## Figures

- 70 checks, 0 failed at the head: `python3 tools/audit/seat/ci_probe.py --self-test`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
