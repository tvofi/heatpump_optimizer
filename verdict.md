Fix review: merge 604d2b937e0ba9a22510cbeb3bc7c207fe8c8a0e

bus-nonce: 31d499957259ee110c82429d3fe51887

Confirms, at the same head, the merge verdict on `probe/pre-4848-604d2b93-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

Read at 2026-12-23T21:07Z: 37 check runs succeeded, `gate` and `tests / closures` among them, 18 were skipped, none failed and none is unfinished.

## The cloud test

Batch e62f56bbf76f, which contains this head (full mode, every script):

- Parts a, b, c, g and h: PASS.
- Parts e and i, run again as one joined part (e2): PASS, all 135 gated steps plus launch and unread. This replaces their two FAIL records, which came from splitting the replay.
- Part d: PASS (9146feeb).
- Part f: closures: not measured at the batch, both halves of part f running. GitHub's closures job passed at this exact head. An under-scope found for this head withdraws this verdict.

The head merges cleanly with main at d92805c868dc.

The last posted verdict blocked c8d0f60023de. All five of its findings are resolved at this head by the earlier verdict's own runs.

## Notes

- Note: `selftest_scope.py --self-test` counted 173 checks on the earlier reviewer's machine against the body's 185. Carry: dismissed: 0 failed in both, and the body's figure is from Linux
- Note: the diff changes `.github/workflows/governance.yml`, so tvofi's approving review is owed. Carry: dismissed: the code-owner rule asks for it
