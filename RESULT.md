VERDICT: INCOMPLETE
head=f2af59f1f91d7da1d55335eae35f699adf68cf78
target=refs/heads/ciproxy/hf1111-f2af59f1-blocks
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=f011a9de240ad6601bf2ca7e86de59c5adc91233
PLANNED (every command, rc or NOT RUN):
  block_duty rc=0
  boost_drift_replay rc=0
  boost_duration rc=0
  manual_plan rc=0
  cycle_lane rc=1
  guard_pins rc=0
  config_flow_steps rc=0
  golden rc=0
  typing_ruler rc=0
  wood_advisor rc=0
  solar_alignment rc=0
  assistant rc=0
  debug_collect rc=0
  deployment_shape rc=0
  plan_view rc=0
  card rc=0
  card_drift rc=0
RESULTS:
block_duty rc=0 seconds=16
boost_drift_replay rc=0 seconds=252
boost_duration rc=0 seconds=1
manual_plan rc=0 seconds=16
cycle_lane rc=1 seconds=179
guard_pins rc=0 seconds=11
config_flow_steps rc=0 seconds=45
golden rc=0 seconds=328
typing_ruler rc=0 seconds=21
wood_advisor rc=0 seconds=0
solar_alignment rc=0 seconds=1
assistant rc=0 seconds=3
debug_collect rc=0 seconds=2
deployment_shape rc=0 seconds=3
plan_view rc=0 seconds=2
card rc=0 seconds=229
card_drift rc=0 seconds=5
FAIL LINES:
--- cycle_lane (rc=1) ---
    | FAILED 5 of 25 checks
  last 40 lines:
    |            ^^^^^^^^^^^^^
    | AttributeError: 'dict' object has no attribute 'status'
    | Optimization failed: 'dict' object has no attribute 'status'
    | Traceback (most recent call last):
    |   File "<host>", line 5824, in async_run_optimization
    |     if str(result.status).startswith("failed"):
    |            ^^^^^^^^^^^^^
    | AttributeError: 'dict' object has no attribute 'status'
    | Optimization failed: 'dict' object has no attribute 'status'
    | Traceback (most recent call last):
    |   File "<host>", line 5824, in async_run_optimization
    |     if str(result.status).startswith("failed"):
    |            ^^^^^^^^^^^^^
    | AttributeError: 'dict' object has no attribute 'status'
    | RESULT winter/1z/space solves=1 record=1 limit=1 ok
    | RESULT winter/1z/space payload_b=88668 record=87349 limit=131024 ok
    | RESULT winter/1z/space retained_b_per_cycle=189 record=87 limit=512 ok
    | RESULT winter/1z/space yields=460 record=454 limit=302.7 ok
    | RESULT winter/1z/space loop_calls=21007 record=8621 limit=12932 FAIL
    | RESULT winter/1z/dhw solves=2 record=2 limit=2 ok
    | RESULT winter/1z/dhw payload_b=91704 record=90590 limit=135885 ok
    | RESULT winter/1z/dhw retained_b_per_cycle=183 record=56 limit=512 ok
    | RESULT winter/1z/dhw yields=675 record=736 limit=490.7 ok
    | RESULT winter/1z/dhw loop_calls=21343 record=8716 limit=13074 FAIL
    | RESULT winter/2z/dhw solves=1 record=1 limit=1 ok
    | RESULT winter/2z/dhw payload_b=95721 record=94345 limit=141518 ok
    | RESULT winter/2z/dhw retained_b_per_cycle=189 record=38 limit=512 ok
    | RESULT winter/2z/dhw yields=674 record=764 limit=509.3 ok
    | RESULT winter/2z/dhw loop_calls=22397 record=9071 limit=13606 FAIL
    | RESULT heavy_old/shoulder solves=1 record=1 limit=1 ok
    | RESULT heavy_old/shoulder payload_b=91847 record=91236 limit=136854 ok
    | RESULT heavy_old/shoulder retained_b_per_cycle=182 record=32 limit=512 ok
    | RESULT heavy_old/shoulder yields=550 record=442 limit=294.7 ok
    | RESULT heavy_old/shoulder loop_calls=21313 record=8709 limit=13064 FAIL
    | RESULT winter/cycle solves=1 record=1 limit=1 ok
    | RESULT winter/cycle payload_b=95721 record=94345 limit=141518 ok
    | RESULT winter/cycle retained_b_per_cycle=201 record=62 limit=512 ok
    | RESULT winter/cycle yields=674 record=764 limit=509.3 ok
    | RESULT winter/cycle loop_calls=22397 record=9071 limit=13606 FAIL
    | FAILED 5 of 25 checks
