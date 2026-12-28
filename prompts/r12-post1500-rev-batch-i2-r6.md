## HPO Cloud Seat Dispatch: FIX-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites unless explicitly requested.
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fix-review.md` (review adversarially from a detached worktree at the pinned head SHA; verify code, tests, mutations, and harnesses independently).
- Never run `bus.sh` (local orchestrator only). Push your orphan verdict commit (`verdict.md` + `ev/`) to your assigned `refs/heads/probe/rev-*` ref (mandatory) and `refs/heads/review/<pr>` when fast-forward/permitted.

--- SEAT ---
HPO_SEAT_KEY: role=reviewer group=r12-batch-i2-r6 model=pro
- Role/Topic: `reviewer` / `r12-batch-i2-r6`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3c285eac260128bc8b6c4408a8900382a870a7db`
- Expected return ref(s): `refs/heads/probe/rev-batch-i2-r6-*`

---

### Assignment: Independent adversarial detached-worktree join-review of `Batch I-2 r6` and `Batch Q-AG r2`

Fetch with `--no-tags`:
- `Batch I-2 r6`: `origin/handoff/r12-batch-i2-r6` (`3c285eac260128bc8b6c4408a8900382a870a7db`, `R12-SIMPLIFY-P08/P10/P14`)
- `Batch Q-AG r2`: `origin/handoff/r12-batch-q-ag-r2` (`f9c868602598706976a4755bc5451708dc9a0ff0`)
- Base: `origin/main` (`b1664ef07e3fa44f15db86339a46a1a063e71bfd`)

Review from detached worktree(s) per `dev/governance/roles/fix-review.md`.

Verify:
1. Clean semantic preservation across both `Batch I-2 r6` (`R12-SIMPLIFY-P08/P10/P14`) and `Batch Q-AG r2`, and check whether they join cleanly with no semantic or file conflicts.
2. Run and record verbatim results for:
   - `python3 tests/structure.py`
   - `python3 tests/closure.py no-copies`
   - `python3 tests/guard_pins.py`
   (on each head and on the trial join).
3. Publish your orphan verdict commit (`verdict.md` + `ev/`) to `refs/heads/probe/rev-batch-i2-r6-<nonce8>` and update `status/r12-post1500-rev-batch-i2-r6.json` on `dispatch/agy-cloud-queue`.
