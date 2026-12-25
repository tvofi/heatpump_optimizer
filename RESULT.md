# ciproxy-muts-m2-p3-7c0516c9: unpinned mutation sites of head 7c0516c9

head=7c0516c9522b6be76637908cbfed33ffc8168779
base=628118b0f55aeca4bc53e89644f365f8d2ff31d3 (the base the handoff body names as "the base below"; an ancestor of head, so no merge was made; the body's stack P4 ba17cc45 and batch C cc91df78 are both inside it)
merged-tree=90566baa7d17423b7e073369ba71d4cf5ab806ec (equal to the head's tree; no merge)

Command, whole, detached, PYTHONPATH=tests/hastub: `python3 tests/mutation_table.py --base 628118b0f55aeca4bc53e89644f365f8d2ff31d3 --max 0`
rc=1, 6 seconds. The full log is mutation_table.log beside this file.

Result: MUTATION TABLE REFUSED: 942 unpinned site(s) against 912 at the ratchet base, 30 of them added by this diff.

Unpinned production sites this diff adds or edits: 30 (29 log lines; fuse_advisor.py:66 CLAMP_DROP*2 counts as two sites).
Total unpinned against the cap: 942 against 912, a rise of 30.

Open sites added by this diff (each is the tool's ADDED UNPINNED line; the handoff body says each was killed by hand by tests/features_cycle.py or tests/guard_pins.py, but none is recorded under killed_by or survivor_triage, so the table counts them open):
- custom_components/heatpump_optimizer/coordinator.py: 680 GUARD_OFF; 5681 RETURN_DEL; 7923 CMP_BOUND; 7924 GUARD_OFF
- custom_components/heatpump_optimizer/fuse_advisor.py: 43 BOOLOP; 43 GUARD_OFF; 45 GUARD_OFF; 50 CMP_BOUND; 52 GUARD_OFF; 54 CLAMP_DROP; 56 GUARD_OFF; 59 GUARD_OFF; 66 CLAMP_DROP*2
- custom_components/heatpump_optimizer/solve_pipeline.py: 22 GUARD_OFF; 47 RETURN_DEL; 108 GUARD_OFF; 117 GUARD_OFF; 124 GUARD_OFF; 130 RETURN_DEL; 132 GUARD_OFF; 138 GUARD_OFF; 142 BOOLOP; 142 GUARD_OFF; 163 GUARD_OFF; 166 GUARD_OFF; 169 GUARD_OFF
- custom_components/heatpump_optimizer/solve_record.py: 18 GUARD_OFF; 86 CLAMP_DROP; 86 RETURN_DEL

The table's sites are the same 29 lines as the body's "## Unpinned sites" list, checked line for line.

Other lines the table printed after the refusal, in files this diff does not touch (__init__.py, accuracy.py; 20 lines, not counted as added): __init__.py:157 GUARD_OFF, :166 CMP_BOUND; accuracy.py:124 GUARD_OFF, :161 CONST, :253, :276, :284 GUARD_OFF, :290 CMP_BOUND, :344, :345 (twice), :386, :394 GUARD_OFF, :398, :439, :651 (twice), :801 CONST, :807 (twice) CMP_BOUND. The log prints these after the refusal line and does not say whether they are part of the 942.

Not run, by this brief: `--pin-killed` (the recording the table suggests). The brief is read-only except this ref, so nothing was recorded and no budget or claim file was touched.

VERDICT: FAIL
Reason: mutation_table.py rc=1: the table refused, 942 unpinned against the cap of 912, 30 added by this diff (the tool's own message: "record it under killed_by or survivor_triage and the count falls back").
