Design review: approve 49fe4a31769018bf099cd253b10f86ec044beec7

Round 2. Base 86376ab448247b5e178948834d01d488c32c617a; worktree detached at 49fe4a3176 (one file, design.md). Diff read: 02cb654b37..49fe4a3176 (design.md only). Re-read at base: duty_ledger.py observe (68-105), _advance, close (115-141), _actual (153-158), _against_plan (161-176), step_verdict (179-197); callers of _actual and step_verdict (duty_ledger.py:134, :183 only; tests/block_duty.py:1622-1645).

Point 1 of round 1 (product-tradeoff-regression), resolved: design.md:30-37. On a kind-unread row (dhw_read false: every pass's evidence None, so the row's dhw_mode is False), branch 1 returns dhw on a rise and branch 4 returns dhw on dhw_echo, else space; that is base duty_ledger.py:157 over the same bit, so a planned space, idle or baseline step keeps base actual and verdict on an assumed_state select, flat tank at both ends included (flat with actual space goes to delivered/space-instead at _against_plan, as at base). Branch 3's None is confined to dhw/both steps, which brief item (3) names. The false invariant is replaced (design.md:45-49); rows 4s, 4i, 4b and 11 are in the matrix and in the block_duty.py red/green list (design.md:129-131).
Row 11 (climate heating on a planned space step: delivered -> dhw-instead) is a changed behaviour, and brief item (1) names it: "what overrules what when it disagrees with the select". Red-tested; no routing needed.
Null control holds: readback select with no climate evidence makes dhw_read true every pass and dhw_echo equals dhw_mode, so branches 1-2 are base. No golden carries ledger rows; no claim file touched.
Sibling designs (step 5), beyond round 1's DUTY-LEDGER-KEPT and FAULT-HOLD: R11-OWNER-STEP-KICK (last_duty only), R11-OWNER-FROST-HOLD (row frost, at base), R11-SEAM-actuation-writes and r11-d12-clamped-caps (legionella async_observe) name no part of _actual, _observe's mode evidence or step_verdict. One owner, duty_ledger.py; no new write path.
Cost: 5 hot files over 2 PRs, fits L.

Notes for the fixer:
- design.md:27 with design.md:121-122 -- dhw_last takes evidence is True, so on an assumed_state select with no climate evidence a closed row's dhw_min drops from the echo's minutes to 0 on every step, while rows 4s/4i say "unchanged" and branch 4 can still set actual dhw from the echo on such a row. Pin dhw_min in the 4s/4i/4 cases and state the change in the PR body (it is the finding's mechanism, echo minutes are not hot-water minutes). Carry: R11-OUTSIDE-DHW-EVIDENCE (item 1)
- design.md:28 -- dhw_echo duplicates dhw_mode on a readback select; the mutation target "dhw_echo's fold in observe" is only killable by an assumed_state case (4i echo arm), so name that case as its killer. Carry: R11-OUTSIDE-DHW-EVIDENCE (item 2)

Open decisions: none.
Seat tokens: not reported by the harness.
