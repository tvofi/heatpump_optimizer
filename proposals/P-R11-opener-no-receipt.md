# P-R11-opener-no-receipt
open_pr.sh / app_push.sh --reuse falls back to a full prepr (MODE: FULL, heavy slot, 38+ min) when the tip of handoff-body/<topic> carries no `Prepr: <sha> <tree>` trailer, which is the case when the fixer ran only a scoped prepr.
Seen opening r11-seam-comments-production (body tip 60a38416); overlay: re-run open_pr.sh with PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1. Countermeasure to triage: a scoped-prepr receipt form --reuse accepts, or open_pr passing the skip env itself when the brief says the fixer ran scoped prepr.
