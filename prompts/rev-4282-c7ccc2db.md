## HPO Cloud Seat Dispatch (reviewer / rev-4282)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `c7ccc2db40049d225436f9a46a82e19d69ed75b2`
- Expected return ref(s): `refs/heads/probe/rev-4282-*`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Adversarial fix-review for PR #4282 at head `c7ccc2db40049d225436f9a46a82e19d69ed75b2`.


### Setup & Scope
1. Fetch `origin` with `--no-tags`: `git fetch --no-tags origin main c7ccc2db40049d225436f9a46a82e19d69ed75b2`.
2. Checkout detached at `c7ccc2db40049d225436f9a46a82e19d69ed75b2` and follow `dev/governance/roles/fix-review.md` against `origin/main`.
3. Verify PR checks, `git merge-tree --write-tree origin/main c7ccc2db40049d225436f9a46a82e19d69ed75b2`, `python3 tests/structure.py`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`, `python3 -I tools/audit/carry_audit.py check` (PR #4282), and targeted code/test/mutation proofs for the PR diff.
4. Push `verdict.md` (first line `Fix review: merge c7ccc2db40049d225436f9a46a82e19d69ed75b2` or `Fix review: blocked c7ccc2db40049d225436f9a46a82e19d69ed75b2 <class>: <reason>` + exact `bus-nonce: c7ccc2db40049d225436f9a46a82e19d`) and `ev/` directory to `refs/heads/probe/rev-4282-c7ccc2db` with commit subject `verdict 4282 c7ccc2db40049d225436f9a46a82e19d69ed75b2`.
