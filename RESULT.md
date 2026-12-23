head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
merged=d0ad2466fa74a5b30a39d3974a651aaf3547d26b (origin/main merged cleanly into the detached head)
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
main_tree=eac262f8f6df9f48b1f35111b14a8c7e66342fa6
tree=b129f8237f2bd0cee219221c50339edc27540611

## Run 1 (python3 3.14.7, no homeassistant)
class_ratchet rc=0 secs=61
deployment_shape rc=0 secs=2
arch_score_head rc=1 secs=0
boost_drift_replay rc=1 secs=0
plan_view rc=1 secs=1
card_mjs rc=1 secs=0
card_drift rc=1 secs=0
harness_headers rc=1 secs=0
DONE

## Run 2 (venv with tests/requirements-ci.txt; homeassistant absent)
arch_score_head rc=1 | boost_drift_replay rc=1 | plan_view rc=1 | card.mjs rc=1 | card_drift.mjs rc=1 | harness_headers rc=1
requirements-typing.txt (pins homeassistant==2026.12.3) fails pip resolution: ResolutionImpossible (rc=1)

## Passed
class_ratchet rc=0 (RESULT classes=18 controls_run=15 void=2 failed=0)
deployment_shape rc=0 (ALL DEPLOYMENT SHAPE CHECKS PASSED)

## Not run / cannot verify
arch_score_head, boost_drift_replay, plan_view, card.mjs, card_drift.mjs, harness_headers: ModuleNotFoundError homeassistant (run 1 and run 2). card.mjs and card_drift.mjs also need plan_view's payload. No code result either way.
FAIL lines from code: none observed.

VERDICT: NOT RUN (environment: homeassistant unavailable; 2 pass, 6 did not run)
