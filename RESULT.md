# probe-quota-2 result

Read-only GitHub quota probe, run from the cloud seat on the `haiku` queue.

| step | window (UTC) | outcome |
|---|---|---|
| 1. 100 x `gh api` (git/ref/heads/main) | 18:46:31 to 18:47:10 | 100/100 HTTP 200 |
| 2. sleep 120 | 18:47:10 to 18:49:10 | - |
| 3. 100 x `git ls-remote` (refs/heads/main) | 18:49:10 to 18:49:44 | 100/100 succeeded |
| 4. 1 x `gh api` | 18:49:44 | answered |

Rate-limit headers (`X-Ratelimit-*`, core REST):

- Step 1 first answer: limit 15000, used 219, reset 1798141102
- Step 1 last answer: limit 15000, used 443, reset 1798141102
- Step 4: limit 15000, used 891, reset 1798141102

Caveat: the token's quota is shared with other seats, so the `used` deltas include traffic that was not from this probe. The reset epoch did not change during the run.

VERDICT: PASS
