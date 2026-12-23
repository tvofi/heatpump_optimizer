Fix review: merge eea0c94c1778ede9c17eb0b462587f6856899944

bus-nonce: 2c3f03e679313130905e6055e5996d22

Confirms, at the same head, the merge verdict on `probe/pre-4886-eea0c94c-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

No concluded red. Both CI runs were cancelled before any test ran, so the cloud test stands in for them. The Dependabot auto-merge workflow failed to start; it is no check on this head.

## The cloud test

Batch e62f56bbf76f, which contains this head (full mode, every script):

- Parts a, b, c, g and h: PASS.
- Parts e and i, run again as one joined part (e2): PASS, all 135 gated steps plus launch and unread. This replaces their two FAIL records, which came from splitting the replay.
- Part d: PASS (9146feeb).
- Part f: closures: not measured at the batch, both halves of part f running. The merge waits for both halves to pass or for GitHub's closures job to pass at this head. An under-scope found for this head withdraws this verdict.

The head merges cleanly with main at 01d958b47377.

## Notes

- Note: a red shard such as `tests / fast (3.14, 1/3)` is not matched to the required name, so this arm no longer refuses it. Carry: dismissed: `gate`, the required check, refuses the red shard itself
- Note: one comment above the acceptance block describes the old rule. Carry: dismissed: wording only, corrected by the next comment
- Note: tvofi's approving review is owed if the path is code-owned. Carry: dismissed: the code-owner rule asks for it
