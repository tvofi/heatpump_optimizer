# P-R11-83: a rate-limit skip deadlocks the train's re-admission

Observed 2026-11-19 ~01:45Z: train pid 50376 skipped #3723, #3730 and #3740 after 8 merge attempts, each refused by GitHub's GraphQL rate limit. `already_held` re-admits a skip at the same verdict only for [HOLDER] and [BRANCH-POLICY], so `add` answered ALREADY. A fresh review at the carried head (reviewed + delivery-row commit) is a CARRY, so no new verdict head can be minted. That is a deadlock.

Workaround: merge_pr.sh by hand under the deadlock ruling (WORKAROUND P-R11-83, onset 01:45Z).

Proposal: classify a merge refusal naming an API rate limit as an environment skip ([RATE-LIMIT]), re-admitted at the same verdict after the reset, and wait for the reset instead of spending the 8 attempts inside it.
