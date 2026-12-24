VERDICT: INCOMPLETE
Stage published after cycle_lane.py; comment_ratchet.py not yet run.

head=139858e66b6d99e83b0952e17694190f6b140898
target=refs/heads/handoff-wip/r12-batch-b-lm (detached, no merge)
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=214877f9d737c236e9189c6f5ceff019853a7cc7

Commands (planned, rc):
  tests/cycle_lane.py (PYTHONPATH=tests/hastub, whole) rc=0
  tests/comment_ratchet.py (PYTHONPATH=tests/hastub, whole) rc=NOT-RUN

== cycle_lane: FAIL lines with 3 lines after, and last 40 lines
  last 40 lines:
    | 
    | === Stress and economics ===
    | RESULT winter/1z/space solves=1 record=1 limit=1 ok
    | RESULT winter/1z/space payload_b=88664 record=87349 limit=131024 ok
    | RESULT winter/1z/space retained_b_per_cycle=45 record=87 limit=512 ok
    | RESULT winter/1z/space yields=460 record=454 limit=302.7 ok
    | RESULT winter/1z/space loop_calls=11025 record=8621 limit=12932 ok
    | RESULT winter/1z/dhw solves=2 record=2 limit=2 ok
    | RESULT winter/1z/dhw payload_b=92022 record=90590 limit=135885 ok
    | RESULT winter/1z/dhw retained_b_per_cycle=45 record=56 limit=512 ok
    | RESULT winter/1z/dhw yields=744 record=736 limit=490.7 ok
    | RESULT winter/1z/dhw loop_calls=11139 record=8716 limit=13074 ok
    | RESULT winter/2z/dhw solves=1 record=1 limit=1 ok
    | RESULT winter/2z/dhw payload_b=95924 record=94345 limit=141518 ok
    | RESULT winter/2z/dhw retained_b_per_cycle=41 record=38 limit=512 ok
    | RESULT winter/2z/dhw yields=772 record=764 limit=509.3 ok
    | RESULT winter/2z/dhw loop_calls=11658 record=9071 limit=13606 ok
    | RESULT heavy_old/shoulder solves=1 record=1 limit=1 ok
    | RESULT heavy_old/shoulder payload_b=92655 record=91236 limit=136854 ok
    | RESULT heavy_old/shoulder retained_b_per_cycle=45 record=32 limit=512 ok
    | RESULT heavy_old/shoulder yields=448 record=442 limit=294.7 ok
    | RESULT heavy_old/shoulder loop_calls=11110 record=8709 limit=13064 ok
    | RESULT winter/cycle solves=1 record=1 limit=1 ok
    | RESULT winter/cycle payload_b=95924 record=94345 limit=141518 ok
    | RESULT winter/cycle retained_b_per_cycle=34 record=62 limit=512 ok
    | RESULT winter/cycle yields=772 record=764 limit=509.3 ok
    | RESULT winter/cycle loop_calls=11658 record=9071 limit=13606 ok
    | ALL 25 checks PASSED

