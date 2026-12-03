Design review: approve 19ccdd80605cf2ee946e438c24a349a07817582b

Round 2. Design read at 19ccdd8060 (design.md), judged against 60bf20fb40; `git diff --stat 180261f94a 60bf20fb40 -- tools/audit/seat tools/ci tools/pr` is empty, so the note's pins at 180261f94a hold at 60bf20fb40. Group size L.

Point 1 of verdict 5c50916b08 (architecture-unsound, part D (ii)) is answered: section 3 D (ii) takes design/R11-PRE-STANDING-SCRIPTS 375ce7ff3f's per-role stop table and invariant K6, re-pinned. Checked at 60bf20fb40: cloud_dispatch.py:240 and :381-382 ("your result"), :318-322 (reviewer seat-refused push), :335-336 and :340-343 (fixer BLOCKED.md), :375-377 (probe), :558 `part_line`, :620 `round_context`, :656-667 `design_approved`, :778-790 (design routes, `rev-list --count` at :790), self-test nulls :1633-1635, :1654-1656, :1660; bus.sh:189 `verdict_sha`, :2668-2674 `push_design`, :2681 revise grammar `[a-z-]+`, and the verdict commit subject `design verdict: <topic> <first>` (bus.sh:2687), so the ` seat-refused` subject filter keys on line 1 as stated. Section 6 D-stop carries one null per role. The four round-1 notes are answered (section 1 carry 12 and 14 rows, D (v) grammar with this note's own `parts` block, part A `STALE_RE` prefix).

Siblings: of the open design/* refs, only design/R11-PRE-STANDING-SCRIPTS names `part_line`, `round_context`, `design_approved` or a stop channel, and its part 2 is this group's carries 9-19 (the note's round-2 paragraph). Open PR #4060 touches none of cloud_dispatch.py, cloud_relay.sh, body_push.sh, bus.sh, toolchain.py or merge_train.py.

Notes for the fixer (not revise points):
- D (ii) design-reviewer row: `round_context` (cloud_dispatch.py:620) takes the verdict tip's first line as "the last verdict" and the range from the design it names; after a seat-refused verdict that range is empty and the round's previous real verdict is hidden. The round count filter alone does not fix it: the verdict tuple at :789 should be the latest commit whose subject does not end ` seat-refused`, with a self-test arm (a seat-refused tip over a real revise renders the real revise's line and range). Carry: R11-CARRY-TOOLCHAIN (item dr2-round-context-seat-refused)
- D (v): a carry may sit in several parts (carry 1 in p3 and p4); the "every pending index in at least one row" check is the only completeness rule, so add the converse: an index in no pending set and in no `dismissed:`/`owner:` row refuses too, or say in the render why a stale index is harmless. Carry: R11-CARRY-TOOLCHAIN (item dr2-part-block-stale-index)

Decisions routed, open (no fixer dispatches before each ruling it gates is quoted on this verdict):
- decision: owner: who may push refs/heads/toolchain/stable and whether a ruleset holds it fast-forward-only (carry 3). Not found in dev/programme/RULINGS.md at 60bf20fb40 (`grep -i toolchain/stable`: no match). Gates part A.
- decision: owner: carry 16 (PC-1113-06), refused pending a price on R11-PRE-TOKEN-LEDGER's ledger. Gates nothing built here.
- decision: orchestrator: section 2 dispatches D-cut first "with its five carries named by the orchestrator" (10 14 15 17 19), while `part_line` at the base would render `--part 1` as carries 0-4. The orchestrator states how that brief is cut before dispatching part 1.

Tokens: not reported by the harness.

## Rulings (orchestrator, 2026-12-03T23:15Z, mandate 6893738184)
- Part cut: the design's section 2 order binds, not the carry-index cut. Part 1 = D-cut, carries 10 14 15 17 19. Carry 4 (part E) and carry 2's residue (D viii) follow in the next part; carries 0, 1 (part A) wait on the carry-3 ruling.
- Carry 3 (who may push refs/heads/toolchain/stable; ff-only ruleset): owner decision, asked 2026-12-03T23:15Z, pending owner confirmation. Part A is not built until it is quoted here.
