VERDICT: FAIL
head=3d236d71863ce5a99326412b4a3040e0ece2f746
branch=ciproxy/rec-3d236d71-1
setup: pip check rc=0; strace present; node v22.24.0
note: one consolidated commit after the start commit. Box checkout paths in the raw recordings' recorded argv were replaced by <repo> and <tmp>/ placeholders; nothing else changed.
planned commands (rc or NOT RUN):
  tests/harness_headers.py rc=0
  tests/boost_drift_replay.py rc=0
  tests/arch_score.py rc=0
  tests/optimality.py rc=0
  tests/backtest.py rc=0
  tests/edge.py rc=0
  tests/features_inputs.py rc=0
  tests/layout.py rc=1
  tests/block_duty.py rc=0
  tests/card_drift.mjs rc=1
  tests/debug_collect.py rc=0
  tests/features_cycle.py rc=0
  tests/golden.py rc=0
  tests/typing_ruler.py rc=0
  tests/open_meteo.py rc=0
failures:
FAIL tests/layout.py rc=1
  log tail:
      heavy slot: taken slot=0 label=derive-21463 expires_at=2026-12-24T14:51:04.519315+00:00
      [14:21:04] record tests/layout.py 
      [14:21:32] done   tests/layout.py (exit 1)
    
    recorded into <scratch>/out/tests_layout_py; tests/closures.json left untouched (--record-only)
FAIL tests/card_drift.mjs rc=1
  log tail:
      heavy slot: taken slot=0 label=derive-22284 expires_at=2026-12-24T14:52:01.490425+00:00
      [14:22:01] record tests/card_drift.mjs 
      [14:22:01] done   tests/card_drift.mjs (exit 1)
    
    recorded into <scratch>/out/tests_card_drift_mjs; tests/closures.json left untouched (--record-only)
DONE part 1
