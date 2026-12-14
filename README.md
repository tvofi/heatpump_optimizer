# Antigravity Cloud Seat Queue (`refs/heads/dispatch/agy-cloud-queue`)

Git-bus coordination queue between the local HPO orchestrator and the Antigravity Cloud dispatcher VMs (`cloud-1`, `cloud-2`).

- `queue/<job_id>.json`: job manifest (`id`, `role`, `model`, `topic`, `pr`, `head`, `repo`, `prompt_file`, `return_refs`, `created_at`).
  - `role`: `fixer`, `reviewer`, `designer`, `design-reviewer`, or `ci-runner`.
  - For `ci-runner`, expected return ref is `refs/heads/probe/ci-<pr>-<head8>` holding `CI-RECEIPT.md` (`PR: #<pr>`, `Head: <head40>`, `Status: PASS|FAIL`, `Checks: <comma-separated checks>`, verbatim pass/fail counts) and `logs/` (no raw build caches).
- `prompts/<job_id>.md`: full rendered seat prompt to execute via cloud subagents.
- `status/<job_id>.json`: written by the Cloud worker session (`state`: `claimed` | `done` | `failed`, `worker`, `worker_conv`, `pushed_refs`, `updated_at`, `note`, optional `"requeue": true`).
- `heartbeats/<worker>.json`: lightweight dispatcher liveness file updated every <=10 minutes and on startup / claim / completion / failure:
  ```json
  {
    "worker": "cloud-1",
    "updated_at": "2026-12-14T15:30:00Z",
    "state": "polling",
    "max_slots": 3,
    "free_slots": 2,
    "active_jobs": [
      {"id": "rev-4291-3858f6e4", "role": "reviewer", "started_at": "2026-12-14T15:25:00Z", "last_activity_at": "2026-12-14T15:29:00Z", "step": "running entities.py"}
    ],
    "load_avg": "0.85",
    "mem_free_mb": 4200,
    "note": "polling queue; 1 active subagent"
  }
  ```
  - **Orphaned-claim recovery**: on startup/resume, if a Cloud VM has `status/<job_id>.json` in `"claimed"` attributed to it with no live subagent/process running for that job, either resume the job and push a fresh `updated_at` + heartbeat, or mark `"state": "failed", "requeue": true, "worker": "<worker>", "updated_at": "<UTC>", "note": "orphaned on <worker>; requeue"` so the other Cloud VM or local orchestrator can pick it up cleanly.
  - Always push updates with `git pull --rebase origin dispatch/agy-cloud-queue` retry on non-FF conflicts.
