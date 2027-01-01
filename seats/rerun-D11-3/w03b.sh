#!/bin/bash
# s7-03: jobs_empty with the detectors REPORT.md's Method names, field_coverage left to a grouped second step
cd /root/audit-r13-D11-s7 || exit 1
rm -f /root/rerun-D11-3/J.tsv
python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py --uses --out /root/rerun-D11-3/J.tsv \
 --control "KNOWN=dev/audit/rounds/round13/D11/s7/known_taint.txt python3 dev/audit/rounds/round13/D11/s7/ent_slice.py --taint '\.github/|_workflow_job\(' 25500" \
 --control "node tools/policy/policy_lint.mjs" \
 --control "python3 -I tools/ci/selftest_scope.py --self-test" \
 --control "python3 tools/release/stamp.py --self-test" \
 --control "python3 tools/audit/seat/selftest_absorb.py --self-test" \
 --control 'python3 -I tools/policy/agreement_py.py --out $TMPDIR/ag.json && node tools/policy/agreement.mjs --py-json $TMPDIR/ag.json'
