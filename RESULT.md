Token publish: works

Command (run at origin/main 9fdad610, CLAUDE_CODE_SESSION_ID set):

    python3 -I tools/audit/seat/token_ledger.py publish-cloud --session-id "$CLAUDE_CODE_SESSION_ID"

Exit code: 0

Output:

    token_ledger: published 1 cloud row(s) and yield counts for h-f216b592a2573148 to refs/heads/cloud-telemetry 54ed1dff831deb035554c96c38cb477fa7afc98d

Cloud telemetry ref (`git ls-remote origin refs/heads/cloud-telemetry`):

    54ed1dff831deb035554c96c38cb477fa7afc98d	refs/heads/cloud-telemetry

Files on the ref:

    sessions/h-f216b592a2573148/tokens.tsv
    sessions/h-f216b592a2573148/yield.json

This seat's row (counts only; no seat key, so seat=-):

    seat_class=cloud  tokens=239710  input=8  output=1466  cache_creation=38268  cache_read=199968  model=claude-haiku-5-5  telemetry=recorded

Change in tree: none beyond this file.
