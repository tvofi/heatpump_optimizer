# Antigravity Cloud Seat Queue (`refs/heads/dispatch/agy-cloud-queue`)

Git-bus coordination queue between the local HPO orchestrator and the Antigravity Cloud session.

- `queue/<job_id>.json`: job manifest (`id`, `role`, `model`, `topic`, `pr`, `head`, `repo`, `prompt_file`, `return_refs`, `created_at`).
- `prompts/<job_id>.md`: full rendered seat prompt to execute via uncapped cloud `invoke_subagent`.
- `status/<job_id>.json`: written by the Cloud worker session (`state`: `claimed` | `done` | `failed`, `worker_conv`, `pushed_refs`, `updated_at`, `note`).
