# `body_push.sh`

- `body_push.sh` — publishes a handoff's BODY.md on the orphan ref
  `handoff-body/<topic>` (plus RESUME.md), parentless first commit,
  fast-forwards after. When: every fixer handoff — the body must never enter
  the code head's ancestry (`prepr.sh` step 1a refuses that). Refusal: a
  head `tools/pr/ci_predict.py` predicts a closures or `fast` red on, or a
  checkout with no predictor (R10-HANDOFF-PREPR-BOUNCE M2), is refused
  before anything is pushed, with each arm's repair printed; so is a PR body
  `review_packet.py handoff` refuses (P256); a fetch that
  half-failed leaves a parentless commit the push refuses as a
  non-fast-forward — a rewrite is never forced through; the body commit it
  wrote is read back through `ref_privacy.py guard --commits`, message and
  identity, before the push.
  A PR body's commit (a `handoff/<topic>` exists) ends its message in a
  trailer line `Code: <handoff/<topic> tip>`, the sha the script has proved
  equal to the checkout's HEAD; a result body writes none. `cloud_relay.sh`'s
  handoff arm reads it: a body naming another head is held as
  `handoff-body-stale`, and a body naming a tip the PR head already holds is
  applied body-only (`update_pr.sh` with code `-`).
- Refusals through `refuse()` (predictor, body-lint, review packet, carry landing, `head-stale`) keep the body on `handoff-wip/<topic>-body` beside `REFUSAL`: the refusing step's output verbatim, its `body_push:` lines (`body_push: REFUSED <KIND>`), and `exit <rc>` last; a missing `tools/pr/ci_predict.py`, unreadable or mismatched `handoff/<topic>`, `ref_privacy.py guard` failure on the code commits, or a body/record failing `ref_privacy.py body-lines` exits 1 without keeping. `cloud_relay.sh`'s carry-fold arm reads the kinds from `REFUSAL`, never from the seat's BLOCKED.md.
- Refuses `head-stale` (exit 1, body kept at `handoff-wip/<topic>-body`) when the body's `## Head` does not name `handoff/<topic>`'s code sha: a repair body kept the previous handoff's head (#3212, #3230, #3231; R10-PROCESS-SLIM carry 1).
- Writes no figure into the body: a body stores no figure block (`pr-contract` renders the registered figures), and the lint this script runs (`prepr.sh --body-check`, `figure_block.py verify`) refuses a body that carries one.
