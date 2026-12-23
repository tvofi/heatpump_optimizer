Fix review: merge dce744d5af288d2049d784925cfcc224fd717e95

bus-nonce: c7700189f62ca94a5da6ad642a127ff9

Confirms, at the same head, the merge verdict on `probe/pre-4841-dce744d5-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

`gate` on the body-edit run is the one concluded red. Its log says only that the code run was still being judged and that run's gate decides: a deferral, not a finding. 31 check runs succeeded and none of the others failed. Read at 2026-12-23T19:21Z; a refresh before signing was refused by GitHub's rate limit. Unfinished at that reading: `tests / closures`, `tests / coverage-ratchet` and `tests / graders-head-copy`.

## The cloud test

Batch e62f56bbf76f, which contains this head (full mode, every script):

- Parts a, b, c, g and h: PASS.
- Parts e and i, run again as one joined part (e2): PASS, all 135 gated steps plus launch and unread. This replaces their two FAIL records, which came from splitting the replay.
- Part d: PASS (9146feeb).
- Part f: closures: not measured at the batch, both halves of part f running. The merge waits for both halves to pass or for GitHub's closures job to pass at this head. An under-scope found for this head withdraws this verdict.

The head merges cleanly with main at d92805c868dc.

The last posted verdict is a merge at a6a0a90d2398. The only commit since merges main ed93672c0413, with one hand resolution in `tests/entities.py` that keeps both sides whole.

## Notes

- Note: ratchet-red: the red `code-ratchet` of an earlier cloud test came from main and was repaired there by #4874, an ancestor of this head. Carry: dismissed: repaired on main and green in part a's structure run
