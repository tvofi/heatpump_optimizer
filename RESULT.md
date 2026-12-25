# ciproxy-muts-cycle-mean-draw-a038757e: unpinned mutation sites of head a038757e

head=a038757e1c262a0cbced0b0100c359b290150371
base=d04e95af87a3d2eb7ca056c58bd5ca99b8766216 (the base the handoff body names: "stacked on d04e95af", batch D's final head; an ancestor of head, so no merge was made)
merged-tree=the head's own tree (no merge)

Command, whole, detached, PYTHONPATH=tests/hastub: `python3 tests/mutation_table.py --base d04e95af87a3d2eb7ca056c58bd5ca99b8766216 --max 0`
rc=1, 4 seconds. The full log is mutation_table.log beside this file.

Result: MUTATION TABLE REFUSED: 1450 unpinned site(s) against 1440 at the ratchet base, 11 of them added by this diff.

Unpinned production sites this diff adds or edits: 11 (all in custom_components/heatpump_optimizer/cycle_draw.py).
Total unpinned against the cap: 1450 against 1440, a rise of 11.

Open sites added by this diff (the tool's ADDED UNPINNED lines; none is recorded under killed_by or survivor_triage):
- custom_components/heatpump_optimizer/cycle_draw.py: 57 BOOLOP; 57 GUARD_OFF; 59 CMP_BOUND; 59 GUARD_OFF; 68 BOOLOP; 70 BOOLOP; 70 CMP_BOUND; 79 RETURN_DEL; 85 RETURN_DEL; 91 GUARD_OFF; 105 GUARD_OFF

Other lines the table printed after the refusal, in files this diff does not touch (not counted as added): __init__.py:157 GUARD_OFF, :166 CMP_BOUND; accuracy.py:124 GUARD_OFF, :161 CONST, :253, :276, :284 GUARD_OFF, :290 CMP_BOUND, :344, :345 (twice), :386, :394 GUARD_OFF, :398, :439, :651 (twice), :801 CONST, :807 (twice) CMP_BOUND. The log prints these after the refusal line and does not say whether they are part of the 1450.

Not run, by this brief: `--pin-killed`. The brief is read-only except this ref, so nothing was recorded and no budget or claim file was touched. The figures above were read from the log by a read-only extractor subagent and checked against the tool's own refusal line.

VERDICT: FAIL
Reason: mutation_table.py rc=1: the table refused, 1450 unpinned against the cap of 1440, 11 added by this diff (the tool's own message: "record it under killed_by or survivor_triage and the count falls back").
