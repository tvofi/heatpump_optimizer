## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-evaluation-m1 model=pro
- Role/Topic: `fixer` / `r12-evaluation-m1`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4801`
- Target base/head SHA: `c69fec7a348223bb56143051ddeefaf319d4c894`
- Expected return ref(s): `refs/heads/handoff/r12-evaluation-m1`, `refs/heads/handoff-body/r12-evaluation-m1`

---

Merge-main conflict fixer for PR #4801 (`fix/r12-evaluation`, head `c69fec7a348223bb56143051ddeefaf319d4c894`, critical-path `<BASE>` pin prerequisite 2/3) against `origin/main` (`89df4c1b29d87e25e92ff3b0a435cff51c461535`, after #4802 merged).
Known conflict: `tests/closures_recorded/tests/class_ratchet.py.json` (plus `tests/closures.json` auto-merged by LEDGER-MERGE).
Task:
1. Merge `origin/main` (`89df4c1b29d87e25e92ff3b0a435cff51c461535`) into `c69fec7a348223bb56143051ddeefaf319d4c894` (do NOT rebase or rewrite existing commits).
2. Resolve `tests/closures_recorded/tests/class_ratchet.py.json` by unioning both sides sorted unique entries (preserve valid JSON formatting matching the closure recorder) and verify `tests/closures.json` is valid JSON with both sides entries kept.
3. Preserve all `dev/audit/rounds/round12/evaluation/` and `dev/audit/yardstick/` files byte-identical to `c69fec7a348223bb56143051ddeefaf319d4c894` (especially `EVALUATION.json` reviewer sign-off).
4. Push the merged commit to `refs/heads/handoff/fix/r12-evaluation-m1` and push no PR.
