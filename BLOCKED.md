# BLOCKED: R11-ADVISOR-BRACKET-DAY (fixer), code head 222d91198af46ca9b114b9638e7fb679e3e281ae, base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072

Question: may this harness-and-data pull request (no product code, by its brief) hand off while `machinery_ratchet.py`'s target refuses every non-production pull request at the current main, or does the orchestrator or owner move the target first (a raise, or the round's re-anchoring), or route it otherwise?

Measured 2026-12-02T13:31Z, origin/main 95e30c6d40:

- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` at 222d91198af46ca9b114b9638e7fb679e3e281ae: every step ok or skip except `REFUSE machinery ratchet`, rc=1.
- `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head <h>`: `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc=1, identically for h = HEAD, h = 6aee1e5b92 (the base, no diff) and h = origin/main. The refusal is the target's, not this diff's.
- `python3 tools/audit/seat/merge_train.py owed-reds` lists `governance / policy-docs`, the check that runs it (ratchet-budgets.md, "A target, not a record"), so the pull request would carry an owed red.

Not taken: paying with production work (outside the brief: audit harness, no product code); the owner's exemption (needs a >20% CI-time, completion-time, right-first-time or token gain, which this change does not claim); a raise (the owner's).

The work is done and verified at 222d91198af46ca9b114b9638e7fb679e3e281ae (PRICES=recorded / recorded_flat / recorded_spread2 in dev/audit/harnesses/r10_advisor_steady_bracket.py, ratio mean-price / realised-price on the recorded day 1.634..2.959, median 2.712; null 1.000; mutant 1.138..1.283). The PR body, prepr-clean but for this step, is ready to push with body_push.sh once the question is answered.
