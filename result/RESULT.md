VERDICT: FAIL derive_closures.sh rc=1

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
# Planned commands, each with its rc:
- tests/derive_closures.sh (PYTHONPATH=tests/hastub, full, Linux): rc=1
- git diff tests/closures.json: rc=0

# closures.diff: see closures.diff in this ref.
# Entries that would change: see the summary below (from tests/closures.json compare).
# Entries changed vs HEAD: 0

# FAIL lines of run.log (3 lines after each), then last 40 lines of run.log:
# last 40 lines:
    |   [00:29:09] record tests/guard_pins.py 
    |   [00:29:37] done   tests/guard_pins.py (exit 0)
    |   [00:29:37] record tests/assistant.py 
    |   [00:29:42] done   tests/assistant.py (exit 0)
    |   [00:29:42] record tests/features_cycle.py 
    |   [00:29:45] done   tests/features_cycle.py (exit 0)
    |   [00:29:45] record tests/solar_alignment.py 
    |   [00:29:47] done   tests/solar_alignment.py (exit 0)
    |   [00:29:47] record tests/ha_contract.py 
    |   [00:29:48] done   tests/ha_contract.py (exit 0)
    |   [00:29:48] record tests/md_tables.mjs 
    |   [00:29:48] done   tests/md_tables.mjs (exit 0)
    |   [00:35:46] done   tests/entities.py (exit 1)
    |   [00:35:46] record tests/class_ratchet.py 
    |   [00:37:53] done   tests/class_ratchet.py (exit 1)
    |   [00:37:53] record tests/features_actuation.py 
    |   [00:39:39] done   tests/features_actuation.py (exit 0)
    |   [00:39:39] record tests/manual_plan.py 
    |   [00:40:00] done   tests/manual_plan.py (exit 0)
    |   [00:40:00] record tests/debug_collect.py 
    |   [00:40:04] done   tests/debug_collect.py (exit 0)
    |   [00:40:04] record tests/golden.py --only __no_such_scenario__
    |   [00:40:05] done   tests/golden.py (exit 0)
    |   [00:40:05] record tests/typing_ruler.py 
    |   [00:40:41] done   tests/typing_ruler.py (exit 0)
    |   [00:40:41] record tests/frontend.py 
    |   [00:40:41] done   tests/frontend.py (exit 0)
    | 
    | closure: these scripts failed while being recorded, so their
    | closure is only what they reached before stopping:
    |   tests/backtest.py (exit 1) -- see the run output
    |   tests/class_ratchet.py (exit 1) -- see the run output
    |   tests/entities.py (exit 1) -- see the run output
    |   tests/features.py (exit 1) -- see the run output
    |   tests/harness_headers.py (exit 1) -- see the run output
    |   tests/stress.py (exit 1) -- see the run output
    | Fix them, or record and merge in two steps if you have checked
    | that the run still exercised every import and every file read:
    |   ./tests/derive_closures.sh --record-only --out-dir D
    |   python3 tests/closure.py merge --in-dir D --partial --allow-failures

DONE
