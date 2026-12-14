## HPO Cloud Seat Dispatch (fixer / r11-d12-tank-ambient-entity-4154-mergemain-c)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4154`
- Target base/head SHA: `017574aa8654f77946d947b89e381c2122618f67`
- Expected return ref(s): `refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain-c`, `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain-c`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Rebase/merge-resolve PR #4154 (`fix/r11-d12-tank-ambient-entity`, `R11-D12-tank-ambient-entity`) onto current `origin/main` (`902112c32f`, post-`#4273`) so it clears `DIRTY` and passes CI cleanly.

### Setup & Checkout
1. Fetch `origin` with `--no-tags`:
   `git fetch --no-tags origin main 017574aa8654f77946d947b89e381c2122618f67`
   (or check `git ls-remote origin refs/heads/fix/r11-d12-tank-ambient-entity` and verify `017574aa8654f77946d947b89e381c2122618f67` is the base to merge `origin/main` into).
2. Create/checkout a detached worktree at `017574aa8654f77946d947b89e381c2122618f67` (`git checkout --detach 017574aa8654f77946d947b89e381c2122618f67`).
3. Install the repository `claimnotes` merge driver before merging `origin/main` (e.g. `bash tools/pr/claim_driver.sh` or `.gitattributes` merge driver setup per repo tools).
4. Merge `origin/main` (`902112c32f`) into `HEAD`: `git merge --no-edit origin/main`.

### Exact Conflict & Verification Requirements
1. **Resolve conflicts cleanly (`tests/golden/config_flow.json`, `tests/golden/claimed_drift.txt`, and any code/budget conflicts)**:
   - Re-record float-free `tests/golden/config_flow.json`:
     `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --record --only config_flow`
   - Resolve `tests/golden/claimed_drift.txt` (`# claims-for: 10.4.6` matching `VERSION`): keep all `# may-drift:` lines from `origin/main` byte-identical, keep **ONLY** `#4154`'s own `config_flow:` claim (`R11-D12-tank-ambient-entity`), and remove `#4273`'s inherited claim that was already merged into `origin/main`.
   - Do **NOT** widen any structural budget without justification; verify `#4154`'s existing budget changes still satisfy `python3 tests/structure.py`.
2. **Fetch & update PR `#4154` body**:
   - Read live PR `#4154` body (`gh pr view 4154 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4154.md`).
   - Preserve `## Raise justification` and all existing routing/figure sections intact; update `## Head` / `## Red checks` (note the `#4273` `DIRTY` merge resolution and earlier `tests / replay` `synthetic-dhw-only.json` runner-noise note if applicable).
3. **Required checks (FAST & SCOPED ONLY — DO NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`)**:
   - `python3 tests/structure.py`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
   - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
   - `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`
   - `python3 tools/policy/budget_raise_gate.py --check-body --body-file /tmp/body-4154.md` (if supported, plus `prepr.sh`)
   - `PYTHONPATH=tests/hastub:tests:custom_components PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4154.md`
4. **Push Return Refs**:
   - Push code commit to `origin refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain-c`.
   - Push updated body via `bash tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain-c` (or orphan commit containing the single `.md` body file).
   - Verify both `git ls-remote origin refs/heads/handoff/r11-d12-tank-ambient-entity-4154-mergemain-c refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-mergemain-c` before finishing.
