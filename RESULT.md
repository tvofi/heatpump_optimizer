# probe-quota-1 RESULT

Run (UTC): 2026-12-24 17:58

1. GH_TOKEN: set. GITHUB_TOKEN: set. gh: present (/usr/local/bin/gh).
2. curl unauthenticated, repos/tvofi/heatpump_optimizer/contents/VERSION:
   HTTP/1.1 200 OK; X-Ratelimit-Limit: 15000; X-Ratelimit-Remaining: 12810; X-Ratelimit-Used: 2190; X-Ratelimit-Resource: core
3. gh api -i (same path):
   HTTP/1.1 200 OK; X-Ratelimit-Limit: 15000; X-Ratelimit-Remaining: 12808; X-Ratelimit-Used: 2192; X-Ratelimit-Resource: core

VERDICT: PASS
