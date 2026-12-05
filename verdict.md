Fix review: merge e75d9e93879b269703668f23c0a3fa76b25b815e

bus-nonce: b8072b094135ab937f4a7951c5e734e7

Round 1 (first round, full scope). Record-only diff: one line in dev/programme/delivery/4041.md.

## Evidence

- RESULT head: e75d9e93879b269703668f23c0a3fa76b25b815e, the body's stated head; one commit over origin/main 7eec6bb935 changing only dev/programme/delivery/4041.md (ev/diff_stat.txt, ev/HEAD.txt).
- RESULT API facts: #4041 state closed, merged true, merge_commit_sha d81251b24362c0fb2249a48e90a6e35e839915de, merged_at 2026-12-04T04:50:27Z, title "R11-D3-PINS-actuation: D3 test pins for actuation"; d81251b is an ancestor of origin/main.
- RESULT row: tools/audit/seat/record_row.py row_line(4041, <API title>, <merge sha>, R11-D3-PINS-actuation) is byte-identical to the file at the head (cmp; ev/row_line.txt, ev/row_at_head.txt); shape matches the neighbouring merged row 4040.md.
- RESULT figure: python3 tests/delivery_status.py at the head: "DELIVERY STATUS OK — 8 rowed, 0 pending, 0 overdue" (ev/delivery_status.txt).
- RESULT mutation proof: n/a, no production, test or check code in the diff; no mutant to draw. Null control n/a, no quantified production claim.
- RESULT D12: diff touches neither custom_components/** nor www/**; no combination matrix owed.
- RESULT VERSION, manifest version, RELEASE_NOTES.md untouched (three-dot diff over them empty).
- RESULT claim files untouched; no fixture moves.
- RESULT merge-tree --write-tree origin/main head: rc 0, no conflict (ev/merge_tree.txt).
- RESULT roles current: three-dot diff of dev/governance/roles/ from merge base to origin/main empty.
- RESULT CI: merge_train.py classify --pr 4110: "GREEN e75d9e93879b269703668f23c0a3fa76b25b815e pending: none red: none" (ev/classify.txt); no red, so no Red checks answer owed.
