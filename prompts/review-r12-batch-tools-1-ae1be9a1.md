## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=review-r12-batch-tools-1-ae1be9a1 model=pro
- Role/Topic: `fixer` / `review-r12-batch-tools-1-ae1be9a1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `ae1be9a1a5625b8e26bf8c814eec446c51745d99`
- Expected return ref(s): `refs/heads/handoff/review-r12-batch-tools-1-ae1be9a1`, `refs/heads/handoff-body/review-r12-batch-tools-1-ae1be9a1`

---

# Delta Review: Tools Batch 1 (`ae1be9a1a5625b8e26bf8c814eec446c51745d99`)

Target ref: `refs/heads/fix/r12-batch-tools-1` (open PR)
Head SHA: `ae1be9a1a5625b8e26bf8c814eec446c51745d99`
Base SHA: `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Previously reviewed join: `caae0c237afcb494f33e333465153ef1a6e18062` (`probe/pre-batch-tools2-caae0c23-local` at `7571c1f875`, verdict `MERGE`)
Verdict ref: `refs/heads/probe/pre-batch-tools-1-ae1be9a1-local`

Review ONLY the post-`caae0c237afc` delta in a detached full checkout at `ae1be9a1a5625b8e26bf8c814eec446c51745d99` (never shallow):
1. `805bd3c81fae`: merge of main (batch F, `334371f242b`) into the tools batch; unioned `tools/ci/selftest_closures.json`.
2. `33a9a0e73d92`: named `tools/policy/platform_antigravity.md` in the three `tools/ci/selftest_closures.json` rows that read it.
3. `ae1be9a1a562`: clean merge (`MECHANICAL` in `batch_build.py check`) of `origin/main` (`d8f38327b872`, v11.3.1), resolving `tests/closures.json` via `ledgermerge` (`inert_reads.tests/class_ratchet.py`, 1997 entries). Confirm zero diff on `custom_components/`, `VERSION`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt`.

Verify against box evidence already run on `33a9a0e73d92`:
- `ciproxy/batch-tools-33a9a0e7` (`629f9573`): `fold_ledger check rc=0`, 4/5 `wave-script rc=0` (expected `rc=1` driving deleted `web-decomp-stage.js`), `policy_restore rc=0`.
- `ciproxy/batch-tools-33a9a0e7-cont` (`a6508395`): `structure`, `check_scopes`, `arch_score`, `prepr_self_test`, `class_ratchet`, `typing_ruler`, `comment_ratchet` all `rc=0`.
- `ciproxy/batch-tools-predict-null-33a9a0e7` (`3c003d5e`).

Rules:
- Scan all output and pushed files for host paths (do NOT leak any absolute home directory path or local username).
- Push verdict to `refs/heads/probe/pre-batch-tools-1-ae1be9a1-local` with line 1 carrying the FULL 40-char SHA:
  `Fix review: merge ae1be9a1a5625b8e26bf8c814eec446c51745d99`
  (or `Fix review: blocked ae1be9a1a5625b8e26bf8c814eec446c51745d99` naming exact blocking defect).
