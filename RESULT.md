partial: queue triaged, rows saved, 11 test-gap/lot/trial-g1 + 4 local jobs cancelled on dispatch/agy-cloud-queue (26c76e52ef); remote cloud-1/2/3/6 process kill & cloud-5 host restart require owner/worker poll.
Not done: direct SIGTERM on remote cloud-1/2/3/6 workers (no SSH; agy_cloud_dispatch.py has no cancel RPC), cloud-5 recovery (dead since 11:53:41Z, 3 slots lost), 10 remaining unclaimed jobs (G45-C/G31/G37/G43/G45-A/G29/G47x4).
Workers at 17:16Z: cloud-1 ALIVE (17:13:59Z, 0/3); cloud-2 ALIVE (17:15:37Z, 0/3); cloud-3 ALIVE (17:11:38Z, 0/3); cloud-4 ALIVE via workers/cloud-4.json (17:06:35Z, 3/3); cloud-5 DEAD (11:53:41Z, 322.5m stale); cloud-6 ALIVE-STALE (16:49:12Z, 27.0m).
Saved rows (`logs/01-save-rows.log`, rc=0): lot2 100 rows (8e78f2d598); lot3 462 rows+DONE (f95f4d5fd8); lot4 3 rows (85c811a6ae); lot5/6/7 & trial-g1 0 pushed (refs missing); D3-s2 (5ee061e631); D3-s4 (0a488177f5).
Cancelled on queue (`logs/02-update-queue.log`, rc=0, 26c76e52ef): lot2, lot2-r2, lot3, lot4, lot5, lot6, lot7, trial-g1, find-D3-s2-neon-full2, find-D3-s3-neon-full, find-D3-s4-neon-full.
Inbox STOP notes (`logs/03-inbox-stops.log`, rc=0): probe/r13-find-D3-s2-neon-inbox (f8c81ad3f5), probe/r13-find-D3-s4-neon-inbox (0d8fe43d76).
Local pro seats dequeued unclaimed (`logs/02-update-queue.log`, rc=0): r13-job-g38, r13-job-g32, r13-job-g41, r13-job-g30 (all 4 unclaimed at d04371f9f2; removed+cancelled at 17:15:14Z).
Remaining jobs (`logs/04-verify-queue.log`, rc=0 at 8102c6ef3a):
- G45-C (r13-job-g45-C) | UNCLAIMED | queued 15:43:16Z
- G31 (r13-job-g31) | UNCLAIMED | queued 14:15:53Z
- G27-v2 (r13-job-g27-v2) | cloud-4 | claimed 17:06:20Z
- G45-D (r13-job-g45-D) | cloud-3 | claimed 17:11:22Z
- G37 (r13-job-g37) | UNCLAIMED | queued 14:46:05Z
- G43 (r13-job-g43) | UNCLAIMED | queued 15:42:53Z
- G45-A (r13-job-g45-A) | UNCLAIMED | queued 15:43:11Z
- G29 (r13-job-g29) | UNCLAIMED | queued 13:37:00Z
- G47-card-house-zones | UNCLAIMED | queued 15:47:13Z
- G47-what-if-page | UNCLAIMED | queued 15:46:57Z
- G47-step-input-design | UNCLAIMED | queued 15:47:02Z
- G47-hub-split-design | UNCLAIMED | queued 15:47:08Z
