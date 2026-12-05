Fix review: merge aa887ab897d2695a613654a8a4f7d70875bbf4c5

bus-nonce: 308be7d386c2b674697811eb0639fd61

This is round 3 of this PR's review, a delta round over the reviewed head 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb. The delta (`git diff 06b97f28 aa887ab8`) touches only `tests/boost_duration.py` (+50) and `tests/block_duty.py` (+20). It has no production delta, so the scope does not widen (fix-review.md step 12).

## Evidence

- RESULT round-2 block resolved: the new rows kill the two mutants that survived round 2. M1 (`... if held.block_active(one, now)) or entry`) now fails E4 and E6 in `tests/boost_duration.py` (`2 of 72`) and E9 in `tests/block_duty.py` (`1 of 249`). M2 (`if extending and len(entry) > 1:`) fails E6 (`1 of 72`) and E9 (`1 of 249`). M3 (`if False:`, the filter off) fails six boost_duration rows and E9. The null control E5 (tankless, space block live) stays green under M1, M2 and M3 (`ev/mutants.txt`).
- RESULT body mutants: I spot-checked three. M4 (key presence) fails E7 alone, M6 (`and len(entry) > 1`) fails E5 alone and M7 (`block_in_force`) fails E10 alone, as the body's table states (`ev/mutants_body_spot.txt`).
- RESULT D12 matrix: the body enumerates the DHW axis through tank and tankless entries, and cooling at the supply link (E9 with its live null control). Its rule (the awk/grep over `_block_targets`/`set_block`) yields `has_hot_water` as the only setup read. Rows E1 to E10, C2 and X3 are each tested or argued equivalent with a cited line. The previously missing rows, tankless freed-space extend and tank both-freed extend, are now E6 and E4, each driven through `set_boost` after the switch's `async_turn_off`. I found no reachable row that is absent.
- RESULT tests at the head: `ALL 72 BOOST DURATION CHECKS PASSED` and `ALL 249 BLOCK DUTY CHECKS PASSED`, matching the body (`ev/tests_head.txt`). `tests/closure.py select --diff 06b97f28` (the head's own script) prints `MODE: SCOPED -- 4 script(s) run, 36 scoped out`, matching the body.
- RESULT probe: `vacuous_probe.py --base a181b498` prints `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`). Round 2's 26 rule-C lines are now answered in the body.
- RESULT CI: `merge_train.py classify aa887ab8... --pr 4097` prints `GREEN aa887ab897d2695a613654a8a4f7d70875bbf4c5 pending: none red: none` (`ev/classify.txt`). With no red, no `## Red checks` answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main aa887ab8` against origin/main 004f30d3 exits 0 (`ev/merge_tree.txt`).
- RESULT head: REST `pulls/4097` reads head aa887ab897d2695a613654a8a4f7d70875bbf4c5, the head I measured (`ev/HEAD.txt`).
- `review_packet.py render` refused `head-ready` only because GraphQL is unreadable from a cloud session (HTTP 403). I read the head and checks over REST and classify instead. The packet's carry_audit reported 0 items, and figure_lint reported 22 resolved and 2 not verified (git flags).
- Not re-derived: the body's "6 of 71" figure for the head tests on 7aa7a9a4 production. M3 at this head, which is the filter off and equivalent to that revert for these rows, reds the same six freed-row checks plus E9.
- Roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is not empty (it adds step 6's D12 clause, among other edits). The role pack was rendered from the origin/main checkout, so I applied the current contract.
- I did not run the `--kernels` sweep this round: the delta has no `custom_components/` line, and round 2 ran it on the unchanged production code and was red on no kernel.
