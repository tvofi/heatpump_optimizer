Question: the guess-energy 0.20x seam (the block at 9c0110ab69) has no receivable carry destination. Cut a group or a carry file for it, or rule that R11-D0-SOLVER-BASINS-P2 re-derive tests/optimality.py's #921 stop-rule check with the seed added?

Way (a) was measured: the seed in `_dhw_space_starts`, two-zone only (b1b40f8de5), closes the flat cell (108.632169 -> 108.459112, Haswell). It also turns `the production stop rule (ftol) buys a materially better plan` red on SkylakeX and Haswell: loosened 78.47 against production 80.22, where the seven-start set reads 81.60. So the handoff takes way (b): the production tree is 308922ce70's, and the seam's per-kernel measurement is in the race comment.

Refusing command:
  python3 tools/audit/carry_audit.py check --body BODY.md --pr-group R11-D0-SOLVER-BASINS-P2
Last lines (carry `#3785`, then `R11-D0-SOLVER-BASINS-P2`):
  BAD-DEST body item 8b73d0da: #3785: #3785's roster owner R11-CLOSEOUT-CLEANUP (resume.stage carries-open), which takes no carry; a carry goes to the live group owning the seam, else the producing group keeps the fix; valid targets: none live after R11-D0-SOLVER-BASINS-P2
  BAD-DEST body item eefc4577: R11-D0-SOLVER-BASINS-P2: R11-D0-SOLVER-BASINS-P2 is done (resume.stage done); a carry goes to the live group owning the seam, else the producing group keeps the fix; valid targets: none live after R11-D0-SOLVER-BASINS-P2

The code head 1dff68fc01c8fd3b0bea6a5547175f20ba533aa8 (e328f958a1 merged with the PR live head 9e483860a5, the bot's main merge) is handed off with the line marked `Carry: dismissed: no live destination; ...` (prepr.sh scoped rc=0), so the review can proceed.
