Question: tests / closures stays red on PR #4223 for a cause outside this diff. Who adds the INERT_EXCEPT entry for tools/audit/seat/verify_eight.py in tests/closure.py: the orchestrator or closures-autofix on main, or this branch (a gate-file edit that makes the PR's gate FULL)?

Seat fixer-r11-outside-dhw-restart-heating-cut-4223-remerge3. Code head e3f5e45023ae2efeca70cef7b5feff73af39c5f4 is handed off as usual (handoff/ and handoff-body/ under this topic). This file only carries the one red the brief's two answers cannot repair.

Refusing command, run on Linux at the handoff head:
  ./tests/derive_closures.sh --single tests/entities.py
Last lines:
  [19:40:33] record tests/entities.py
  [20:20:11] done   tests/entities.py (exit 0)
  closure: files on the INERT list are actually read by tests:
    tools/audit/seat/verify_eight.py
    remove them from INERT in tests/closure.py, or except them,
    then re-run this merge -- check refuses this pair on CI.
  (exit 1; tests/closures.json unchanged)

Origin: main commit 0cd09e404c (the verify_eight early_cutoff swap) added the tests/entities.py check that reads verify_eight.py's worker. This diff touches none of tests/entities.py's verify_eight span, verify_eight.py or tests/closure.py. CI's tests / closures at 10cce3c1f5 (job 149374804275) reads the same file.
