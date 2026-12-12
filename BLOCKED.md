Question: brief item (4) says to port the merge-order prototype's blast-rank batch ordering into tools/audit/seat/merge_train.py, citing the prototype and its replay. That prototype (r11/proto/merge-order/merge_order.py, in the orchestrator's state directory) is on no origin ref, so this seat cannot read the blast-rank rule. Will you push the prototype and its replay to an origin ref (e.g. proto/merge-order) for a follow-up part, or rule (4) out of this group?

Second, a reading for you to confirm: brief item (3), "push only when a real conflict resolved or a red main fixed; never because GitHub shows DIRTY alone". I read it as already held at the base: decide() pushes only on a text conflict confined to driver paths that the drivers resolve, and DIRTY with no text conflict is skip-no-text-conflict. I added no "red main fixed" push path, because that would add absorbs. Say if (3) meant to narrow the driver-resolved push further. The null control "a head without a merge verdict is still merged by the bot as today" argues against narrowing it.

Built (items 1, with 2 and 3 held at the base): code head ac7794bbed4a87273d67d48de0c2287ec3729d31 on handoff/r11-ci-mergemain-verdict-safe, body on handoff-body/r11-ci-mergemain-verdict-safe.

Refusing command: git ls-remote origin | grep -i "merge-order\|merge_order\|mergeorder\|proto"
Last lines:
5fde75d4c2a674f8e50534fbd2413f8b942554db	refs/heads/proto/round-notes
e7db02429587b46767cf0c10d4defbdd33d437c3	refs/heads/proto/vacuous-probe
e7bced8fb8295f4f1864b46075392e1e1139a938	refs/tags/archive/wip-sync/ext-proto-3a3dc18d
