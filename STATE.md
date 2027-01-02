# poc-r13-join-python, state at 01:36Z on 2 January 2027
- Hand join: 15 of 22 in order.txt, through R13-SEAM-FEEDS, commit d12b1a693c9 on base c30f79a4c50.
- Rule-only join of all 22: commit 0339627f249, for counting only (coarse.txt says where it guessed).
- POC.md and RESULT.md carry the answers; the last line of each says what is left.
- Run again from a worktree of the repository at the base: recon.sh (A, B, C), join.sh then next.sh (hand join), coarse.sh (the rest by rule), attrs.py (private attributes read and set nowhere).
