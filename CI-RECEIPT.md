# CI-RECEIPT: Batch V Unified (`d4cbc5b8f62a610fab7239a7f44921ec2e42fa54`)

- Job: `r12-post1500-w3-rev-and-ci-batch-v-unified`
- Base: `5a5f6dc28df219bb0f54747f84b64c0a28dbbda7`
- Head: `d4cbc5b8f62a610fab7239a7f44921ec2e42fa54`
- Diffstat: 117 files changed, 11247 insertions(+), 5292 deletions(-)

## Results
| Check | Result | Notes |
| --- | --- | --- |
| Protected files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`) | PASS | None touched |
| `python3 tests/structure.py` | PASS | `STRUCTURE RATCHET PASSED` (exit 0) |
| `python3 tests/closure.py selftest` | FAIL (1/137) | `FAIL the push arm's plan comes from select at the restored base` |
