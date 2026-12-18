# update-pr-recorded-base

Raised by fix-3812-r2 on 2026-11-21, on #3812.

Symptom: `tools/audit/seat/update_pr.sh` refused with `REFUSE figure blocks  figure_block verify: 1 block(s), 1 refused`, followed by `app_push: REFUSE: the body did not pass tools/pr/prepr.sh`. The pushed head (code df92ad2b55 merged onto live head f417726d) contained a newer `origin/main` (a8efe1d1) than the PR's recorded `base.sha` (689f33e2).

Cause: `upd_figures` (update_pr.sh, around line 103) renders the block with `--base "$(pr_recorded_base ...)"`, which is the PR's `base.sha` as GitHub records it. GitHub moves that value only when the next push lands. app_push's prepr then verifies the same block with `--base origin/main` (prepr.sh `figure_block_check`), so the `mb=` it renders differs and the block is refused. This happens every time a fixer merges a newer main than the PR's last push, which is exactly when `update_pr` is needed.

Overlay: `~/hpo-orch/r10s6/r11/proto/update-pr-recorded-base/gh`, placed first on PATH. It answers `git rev-parse origin/main` for the single call `gh api repos/<o>/<r>/pulls/<n> --jq .base.sha`, and every other call reaches the real gh. Its second line is `# hpo-gh-shim`, so the seat gh shim skips it when it searches PATH for the real gh. Without that line the shim found the overlay again and looped. After the push, `base.sha` read a8efe1d1, the value the overlay had answered. Minutes lost: about 45. That covers the first refused run (about 5 min) and a second run that spun in the shim loop the unmarked overlay caused (41 min, stopped by PID).

Countermeasure proposal for round-end triage: `upd_figures` should render against the base the head is about to have. That is `origin/main` when the run merged main (or when the head contains `origin/main`), and the recorded `base.sha` otherwise. The alternative is for prepr's verify to take the same base update_pr used. Add a self-test row: a PR whose recorded base is behind a merged main renders and verifies one block. Also document in the gh shim that an overlay `gh` must carry `# hpo-gh-shim` on line 2.
