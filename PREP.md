# R12-TEXT-comments-tests, second third: D5-k3-141 to D5-k3-168

Ground: main 33fe6194ce6a. One finding is one file. PATCH.diff holds the files no branch in flight touches; PATCH-later.diff holds the same kind of edit for files a branch touches, to be applied after that branch. Every edit keeps the number of lines, so no code line moves.

## State at main
- Repaired already, close with the quote: 142 (floor wording), 148 (the CLAUDE.md quote and prev_base..base), 149 (the comment on `_discover()`), 157 (the figures are dated now), 162 (the 0.20x seed sentence).
- Still false, sentence written: 141, 143, 144, 145, 146, 147, 150, 151, 152, 153, 154, 155, 156, 161, 163, 164, 165, 166, 167, 168.
- Long sentences only: 158, 159, 160. Long sentences also remain in 148 to 157, 161, 162 and 165 to 168.

## Long units left at main, by the gate's own measure (tests/comment_ratchet.py)
lane_skip 4, harness_headers 5, harness 1, ha_floor 1, nightly_status 6, ha_contract 9, nightly_ha 15, env_drift 32, manual_plan 5, mutation_table 60, host_probe 1, issue996_count 1, layout 2, open_meteo 2, optimality 12, replay 20, run.sh 14, structure 31, stress 95.

## Traps
- Measure with tests/comment_ratchet.py; `--text-only <ref>` shows that no code changed and no line moved. The finder's own harness for 149 counts frozen headers (36 before and after), and for 150 it reads 0 under a Python without numpy; neither says the sentence is right.
- 154: main's tuple in option_resubmit names six pages and its docstring five. The assistant's removal takes one away; that branch must name setup_check in the docstring.
