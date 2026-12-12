Question: R11-D0-GUESS-ENERGY-SEED's seam lives only on the unmerged #4240 head. Should this group get `after: R11-D0-SOLVER-BASINS-P2` (start from main once #4240 merges), or does the orchestrator rule a different base?

Seat: fixer-r11-d0-guess-energy-seed, group R11-D0-GUESS-ENERGY-SEED, base dc0facbae733e874449a7733d8f349964c8c68a0 (= origin/main at fire time).

What refused: the brief names the seam `_dhw_space_starts` in optimizer.py, but it is not on the base this seat must cut from (fixer.md: a worktree cut from origin/main).

    $ grep -n "def _dhw_space_starts" custom_components/heatpump_optimizer/optimizer.py   # at dc0facbae7
    (no output, exit 1)
    $ git show origin/fix/r11-d0-solver-basins-p2-optc-r2:custom_components/heatpump_optimizer/optimizer.py | grep -n "def _dhw_space_starts"
    2232:def _dhw_space_starts(guess: np.ndarray, init_base: np.ndarray, reference_power: np.ndarray,
    $ gh api repos/tvofi/heatpump_optimizer/pulls/4240 --jq '{state,merged,head:.head.sha,mergeable_state}'
    {"head":"ee1f4a5ee894e51138e9ff032dee5eaa4f9a22e2","mergeable_state":"blocked","merged":false,"state":"open"}
    $ git merge-base --is-ancestor 923da81333 dc0facbae7 || echo not-on-base
    not-on-base     (also 9c0110ab69 and 56d9f8b504: the race comment and the DHW-path space start set the brief cites)

The brief's own figures (308922ce70, b1b40f8de5, 923da81333's race comment in tests/optimality.py) are all on #4240's branch. The roster entry reads `After: none`; finding-propagation.md ("Needs what only a handed-off, unmerged predecessor holds") sends a dependent stage to start from main once the predecessor merges, never from its frozen head. No code was written; no handoff/ or handoff-body/ ref was pushed, since there is no diff to hand off.
