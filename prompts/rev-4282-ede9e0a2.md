## HPO Cloud Seat Dispatch (reviewer / rev-4282)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `ede9e0a22793fa4f4870e291075220e83b12cda7`
- Expected return ref(s): `refs/heads/probe/rev-4282-*`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Scoped delta adversarial fix-review for PR #4282 (`fix/r11-outside-cop-source-card`, `R11-OUTSIDE-COP-SOURCE-CARD`) at head `ede9e0a22793fa4f4870e291075220e83b12cda7`.

Prior review context:
- Round 1 (`refs/heads/probe/rev-4282-0c069eaa`, commit `bd7739343594891d6f74e87fe8c8646b75f76061`) reviewed `2002990e68daf6366bcc1738d538adaa8a83ad30` and returned `Fix review: merge 2002990e68daf6366bcc1738d538adaa8a83ad30` (never confirmed because the head advanced via repair + main merges to `ede9e0a22793fa4f4870e291075220e83b12cda7`).
- Verify the delta from `2002990e68daf6366bcc1738d538adaa8a83ad30` to `ede9e0a22793fa4f4870e291075220e83b12cda7` (and full three-dot diff against `origin/main`), plus all live PR #4282 CI checks (already passed `gate`, `replay`, `mutation`, `closures`, `coverage`, all 4 `fast` shards).

### Setup & Scoped Verification (2-vCPU VM — NEVER run full `tests/run.sh` or full `tests/replay.py`!)
1. Fetch `origin` with `--no-tags`:
   `git fetch --no-tags origin main ede9e0a22793fa4f4870e291075220e83b12cda7 2002990e68daf6366bcc1738d538adaa8a83ad30 refs/heads/probe/rev-4282-0c069eaa:refs/remotes/origin/probe/rev-4282-0c069eaa`
2. Checkout detached at `ede9e0a22793fa4f4870e291075220e83b12cda7` and follow `dev/governance/roles/fix-review.md` against `origin/main`.
3. Verify:
   - Live PR #4282 checks (`merge_train.py classify ede9e0a22793fa4f4870e291075220e83b12cda7 --repo tvofi/heatpump_optimizer --pr 4282 --stage verdict`), `git merge-tree --write-tree origin/main ede9e0a22793fa4f4870e291075220e83b12cda7`.
   - `python3 tests/structure.py`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` (note three-dot vs merge-base if main stamped `v10.4.8`), `python3 -I tools/audit/carry_audit.py check` (PR #4282).
   - Targeted code/test/mutation proofs on the delta since `2002990e68da`: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, `PYTHONPATH=tests/hastub python3 tests/plan_view.py`, `NODE_OPTIONS="--max-old-space-size=4096" node tests/card.mjs`, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` + hand-mutant verification on any repair lines since `2002990e68da`.
4. Push `verdict.md` (first line `Fix review: merge ede9e0a22793fa4f4870e291075220e83b12cda7` or `Fix review: blocked ede9e0a22793fa4f4870e291075220e83b12cda7 <class>: <reason>` + blank line + exact `bus-nonce: d235a35a6a1eee7b86103acc04a9b691`) and `ev/` directory to `refs/heads/probe/rev-4282-d235a35a` with commit subject `verdict 4282 ede9e0a22793fa4f4870e291075220e83b12cda7`.
