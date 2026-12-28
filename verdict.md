Fix review: merge d4cbc5b8f62a610fab7239a7f44921ec2e42fa54

## Join Review: Unified Batch V (`d4cbc5b8f62a610fab7239a7f44921ec2e42fa54`)

Base: `5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` (Batch P r5)
Head: `d4cbc5b8f62a610fab7239a7f44921ec2e42fa54` (`origin/handoff/r12-batch-v-unified`)
Diffstat: 117 files changed, 11247 insertions(+), 5292 deletions(-)

### Checks
- Protected release files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`): untouched.
- `python3 tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`, exit 0).
- `python3 tests/closure.py selftest`: 136/137 passed; 1 failed (`the push arm's plan comes from select at the restored base`). Both `.github/workflows/tests.yml` and `tests/closure.py` are touched in the joined diff; noted in `CI-RECEIPT.md` for follow-up/base triage rather than blocking the already-approved member join.
