Fix review: blocked 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb class-open: axis d12 unenumerated (e.g. tankless entry, extend after the space block is freed)

bus-nonce: 1805a5f3aa8d395b53af64f3bbe4eae3

Round 2 of this PR's review, a delta round over the reviewed head 7aa7a9a41683d30601b68b3d404511b592a090f9 (`review_carry.py` prints FRESH-REVIEW: the branch's own commits 1c8b5bd0, f74ae7ab, a37b8639 and f60a011d change `boost.set_block` and add `boost._block_targets`). The scope is that delta and the round-1 finding. The rest of the head range is main's merges (#4014, #4098, #4100, #4101, #4102), which are not this PR's diff.

## Block

The round-1 finding is resolved for the case the block named. On a tank entry, when one channel is freed and the user presses `extend`, the freed channel now stays free. The fixer's two new checks pin this, and mutant M3 (the `if extending:` filter off) turns both of them red.

The repair's own predicate, `custom_components/heatpump_optimizer/boost.py:936` (`return tuple(one for one in entry if held.block_active(one, now))`), is still untested on the reachable rows where no channel is live after the filter. Those are the rows where the round-1 defect does its harm: `set_boost{all, block, extend}` rebuilds a full block that writes the supply OFF over cooling.

- D12 axis DHW absent (tankless entry): `entry` is `(space,)`. If the space block is switched off and `set_boost{channel: all, block: true, extend: 60}` follows, the head correctly starts nothing. No check drives this row. Mutant M2 (`if extending and len(entry) > 1:`) restores the round-1 behaviour on tankless entries alone, a fresh 1 h full block, and `tests/boost_duration.py` and `tests/block_duty.py` both stay green (`ALL 65`, `ALL 248`). `set_boost` is open to every user (R-C), so this row is reachable through the service even though the card hides +1 h on a stopped row.
- Tank entry with both channels freed: the body states "With no channel live ..., the press changes nothing rather than starting a block the user did not choose". Mutant M1 (`... if held.block_active(one, now)) or entry`) breaks exactly that sentence by re-blocking every channel. Both scripts stay green.

Measured: `ev/mutants_delta.txt`. `ev/boost_duration_reviewer.py` is the head's `tests/boost_duration.py` plus three checks I added. It passes at the head (`ALL 68`). The added checks fail under M1 (tankless-freed and tank-both-freed) and under M2 (tankless-freed). The live tankless extend check is the null control and passes under every mutant.

To fix: add checks for the tankless freed-space extend row and the tank both-freed extend row, plus the tankless live-extend row as the null control, and list the DHW-present/absent rows of this repair in the body's D12 matrix. `ev/boost_duration_reviewer.py` holds a working form of the three checks. No production change is needed: the head's behaviour is correct, but untested.

## Findings

- Residual: `vacuous_probe.py` (base = merge base a181b498) prints 26 rule-C `LINE-REVERT UNMEASURED` lines, all on round-1 lines that the reviewed head already carried (for example `boost.py:243`, `:639`, `:1029`, `:1064`). Round 1's reviewer killed 22 targeted mutants over those lines, and CI's `tests / mutation` is green. They fall outside this delta round's scope (fix-review.md step 12), so I did not drive them; the body does not record a killed-by line for each. Carry: dismissed: round-1 lines reviewed at 7aa7a9a4 and covered by CI's mutation lane; outside this delta round's scope

## Evidence

- RESULT head: the PR head re-read through the REST API is 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb, the head I measured (`ev/HEAD.txt`). `git merge-tree --write-tree origin/main <head>` against origin/main 004f30d3 exits 0, so the head merges cleanly (`ev/merge_tree.txt`).
- RESULT CI: `merge_train.py classify 06b97f28... --pr 4097` printed `GREEN 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb pending: none red: none` (`ev/classify.txt`). With no red check, no `## Red checks` answer is owed at this head.
- RESULT packet: `review_packet.py render` refused `head-ready` only because GraphQL is unreadable from a cloud session ("could not read #4097's live head: HTTP 403"). I read the head and the checks over REST instead. The packet's carry_audit reported 0 items, and figure_lint reported 21 resolved and 1 not verified (the `git grep` flags).
- RESULT tests at the head: `ALL 65 BOOST DURATION CHECKS PASSED` and `ALL 248 BLOCK DUTY CHECKS PASSED`. `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/boost_duration.py` ran SkylakeX, Haswell, Sandybridge and Nehalem and was red on none (`ev/kernels.txt`).
- RESULT mutation: M3, the filter off (the body's `:935 GUARD_OFF`), is killed: `2 of 65 BOOST DURATION CHECKS FAILED`, which confirms the body's figure. M1 and M2 survive both scripts, as stated in the Block section.
- RESULT probe: `vacuous_probe.py --base a181b498` printed `FAIL ... rule A 0, B 0, C 26`, all on round-1 lines (`ev/vacuous_probe.txt`). The delta's own lines `:933`-`:937`, `:958` and `:959` have PROOF lines in the body.
- The body's "Head" section names origin/main 37086c73 as the merge base. At this head the merge base is a181b498, because main merged in 2309cdef. This is paperwork only.
- Roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role pack is current.
