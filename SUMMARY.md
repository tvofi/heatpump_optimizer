STATUS: PARTIAL

# R12 pre-intake finder: D7 slice 1 (seat D7-s1: steps M1 and M7)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
Slice rule: scopes.json D7 seats [s1,s2,s3]; index 0 (k-1=0) = s1, steps M1+M7 over `**`.
Cells: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D7-s1` -> 128 lines (128 modules x M1+M7).
universe=128 examined=128 for M1 (sub-seat a4 readings.tsv); M7 in progress. findings.jsonl is an interim, un-deduplicated merge of the sub-seats that have written (overlaps a1/a2/a4 on import cycles, private reach, mixin bases pending merge).

Baseline readings: `PYTHONPATH=tests/hastub python3 tests/structure.py` -> STRUCTURE RATCHET PASSED, 21 budget keys, all at budget.
`python3 tools/audit/archscore/vector.py .` -> 25 metrics, 12 at zero.
