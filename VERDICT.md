Fix review: blocked d2960e94254ee659097d7e7fc31e27d58b02d045 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 7c4763c02427 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 49857130988,49813982717,49737167716,49520891899,49441102939

bus-nonce: dd2da13426922606aede3f2a2f5689f5

## Block

This is the standing absorb PR (head ref `handoff/selftest-absorb`, diff only `tools/ci/selftest_closures.json`), so steps 1-16 are `selftest_absorb.py verify`. At this head it printed the VERIFY-REFUSED line above, so the contract's verdict is `absorb-verify`. The cause is this seat's network, not the diff: every artifact download went to `*.blob.core.windows.net`, which the cloud agent proxy refused with HTTP 403 (ev/absorb-verify.txt). So no workflow run's artifact could be read here. This verdict does not say the table is wrong; it says this seat could not verify it.

## Evidence

- PR #4318 had already merged (merged_at 2026-12-16T20:27:06Z, merge commit 6e26874a6538) before this seat fired; the head is an ancestor of origin/main (ev/pr-state.json, ev/ancestry.txt). No merge-tree check or classify wait applies to a merged head.
- Diff at the head: `tools/ci/selftest_closures.json`, +3 -1, parent 7c4763c02427 (ev/head-diff.patch).
- Review packet: `review_packet.py render` was UNAVAILABLE because the diff path list is empty now that the head is on main.
