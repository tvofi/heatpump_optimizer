Fix review: blocked 3622752e77969772d3a72e20a5174f9040053948 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 352b31b69402 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 51217836759,51121504960,51019957685,50981740610,50945929195

bus-nonce: 2404eaa5c5a81d7c43b5989cbd07d18e

## Block

- absorb-verify: the contract's one check for the standing absorb PR did not print `SELFTEST-ABSORB VERIFIED`, so `merge` is not available. The refusal is this seat's environment, not a defect found in the diff: the five runs' artifacts exist unexpired, but the seat's network policy refuses (HTTP 403) the blob hosts `gh run download` is redirected to. Byte-identity with the regeneration is therefore UNVERIFIED here, neither confirmed nor refuted. To clear it, run `verify` at this head from a machine that can download Actions artifacts.
- The required context `gate` is red at this head: `RED 3622752e77969772d3a72e20a5174f9040053948 pending: none red: gate`. It concluded `cancelled`, not failed: both runs carry the annotation "The run was canceled by @tvofi". No check run at this head concluded `failure`. It needs a completed run before a merge.

## Findings

None in the diff.

## Evidence

- RESULT verify: `SELFTEST-ABSORB VERIFY-REFUSED regeneration at 352b31b69402 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 51217836759,51121504960,51019957685,50981740610,50945929195` (rc 1). ev/verify.txt, ev/proxy-refusal.txt, ev/source-runs.txt.
- RESULT grows, run directly on the parent's and head's tables: `selftest_scope grows: 0 read(s) of the old table the new one drops` (rc=0). ev/grows.txt.
- RESULT table: 19 entries added to 7 steps claimed by the body; my own flat comparison (a reviewer-built check, not the finder's) counts added 19 dropped 0, over 7 steps. Every added path is tracked at the head. ev/table-check.txt.
- RESULT scope: the diff against its parent and against the merge base is `tools/ci/selftest_closures.json` alone; the commit message's `--at` equals the parent. VERSION, manifest, notes and claim files are untouched.
- RESULT source runs: all five named runs are pushes to main holding one unexpired `selftest-closures` artifact each. ev/source-runs.txt.
- RESULT merge-tree: merges cleanly with origin/main c696b9e58040d25d704f583691d8702669dd70e4 (rc 0). ev/merge-tree.txt.
- RESULT CI: classify exits 1; cancelled checks and annotations are in ev/check-runs.txt and ev/cancel-annotations.txt.
- The rendered packet also refused `head-ready`, because it reads GitHub GraphQL, which this session does not serve. ev/packet-render.txt.
- Not run: mutation proof and D12 matrix, which the absorb rule replaces with `verify`.
- The live head was re-read before this return: live head: 3622752e77969772d3a72e20a5174f9040053948 open.
