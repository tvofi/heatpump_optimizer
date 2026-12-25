VERDICT: FAIL
head=32ae616ba0b6417f140332b352d3b14cf1afbd12 (merged with main as CI does: 1e3d3750247c346e796e20cfcdc13db612ed33ff)
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
Steps: 025 = governance.yml step "Show the App push refusing its own fixtures" (id app-push); 134 = step "Refuse a self-test read set the committed table misses" (id drift). The brief's numbers are not step ids in this tree (no 025/134 in governance.yml or selftest_scope.py); mapped by their descriptions.
app-push rc=0 seconds=104
drift rc=1 seconds=19
app-push: app_push self-test: 238 checks, 0 failed. No FAIL lines.
drift: "selftest_scope check: 135 gated step(s), 136 refusal(s)". Cause: only these two steps ran here, so the drift check had a trace for the app-push step alone and reports every other gated step as UNMEASURED. That is a consequence of running two steps, not a read-set finding about this diff. CI runs the whole job before this step, so this step's rc=1 here does not show that D1 has a read-set gap; it shows that 134 cannot be graded from two steps. Not run here: the rest of the job's self-test steps.
Full logs: logs/app-push.log, logs/drift.log (host paths replaced by <box>/<home>).
