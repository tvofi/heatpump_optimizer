# BLOCKED: fixer-r11-whatif-pair-scatter

Question: the carry this seat was dispatched for (item f9a20486, the pair's hour scatter for a hot-water window, quiet-hours or wood-slot ask sent alone) is already built on main by PR #3951, merged at 83cb59373f, the base this payload names. Is R11-WHATIF-PAIR-SCATTER to be marked delivered (re-dispatch of a merged group), or is there a residue beyond #3951 this seat should build?

Evidence, at 83cb59373f:
- `git show --stat 83cb59373f` is "Merge pull request #3951 from tvofi/fix/r11-whatif-pair-scatter".
- `dev/audit/harnesses/r11_advisor_measures.py` carries `arm_alone` and `ALONE_ASKS`: dhw_windows (two asks), quiet off, quiet silent, wood slot, with the comfort_weight reference row and a resent-window null; each row asserts `whatif.schedule_days(...) is None` (the pair branch), which is the carry's precondition and control.
- `docs/dashboard-card.md` changed in the same merge (commit 1a9f4b04da: the card names windows, quiet hours and wood).
- `dev/programme/delivery/3951.md` records the PR; `refs/heads/handoff/r11-whatif-pair-scatter` is at 1a9f4b04da, an ancestor of main.

No code was written; nothing else was pushed.
