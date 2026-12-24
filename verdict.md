Fix review: merge 3d236d71863ce5a99326412b4a3040e0ece2f746

pending-ci: gate

Read as a delta from 484125722f45 (`probe/pre-4915-48412572-local`): one file, `tools/audit/enumerate.py`, 11 lines added and 2 changed. The verdicts at a0fcecb38675 and 484125722f45 stand for the rest of the batch.

- **The cause is the batch's own.** `entry_config.FACTORY_KEPT` now tests a key with `endswith(("_entity", "_entities"))`, and the wiring census read a single ending only, so its self-test refused the tree.
- **The repair reads the rule as written.** The census applies the test it read with the same string method, and that method takes a tuple of endings. A new arm plants such a rule and finds a key by either ending.
- **Run here at this head:** `python3 tools/audit/enumerate.py --self-test` passes, 180 arms, return code 0.
- The tool is an instrument, frozen in round 12. This repairs a red required check, which the freeze exempts.

## Notes

- Note: a tuple that holds a name instead of a text ends in a Python error, not in the tool's own refusal. It still stops the run. Carry: dismissed: fails loudly, no such rule exists
- Note: not run by me: the whole suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
