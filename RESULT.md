# ciproxy-4897-168acf8e-c4 result

head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611
stage=done

## commands
class_ratchet rc=0
deployment_shape rc=0
arch_score_head rc=0
boost_drift_replay rc=0
plan_view rc=0
card.mjs rc=0
card_drift.mjs rc=0
harness_headers rc=1

## FAIL lines
FAIL harness_headers rc=1 (log: /home/user/r12-4897/harness_headers.log)


## origin/main alone (same script, 0bd38e01a5251f362eaae2743c6cb3df727f6787)
harness_headers rc=1
    FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=243.5s against 240s (50% of its 480s bound)]
  1 of 112 HARNESS HEADER CHECKS FAILED
VERDICT: FAIL
