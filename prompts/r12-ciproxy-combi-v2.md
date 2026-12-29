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
HPO_SEAT_KEY: role=fixer group=r12-ciproxy-combi-v2 model=pro
- Role/Topic: `fixer` / `r12-ciproxy-combi-v2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `4b95f09360dbd9dbb76c38bab3f86179adf8cce1`
- Expected return ref(s): `refs/heads/handoff/r12-ciproxy-combi-v2`, `refs/heads/handoff-body/r12-ciproxy-combi-v2`

---

FULL XEON CIPROXY CERTIFICATION (timeout 2400 per step, NO 600s kill!) for Combined Batch R + R12-OWNER-COMBI-LAYERED (refs/heads/handoff/r12-batch-r-plus-combi-layered @ 4b95f09360dbd9dbb76c38bab3f86179adf8cce1):
1. Merge origin/main (b9ff3afe386d9757ec42672c0ca2a583fd4bfdfb, includes #5009 + #5006 + #5013) cleanly into 4b95f09360dbd9dbb76c38bab3f86179adf8cce1.
2. Verify:
   - stamp.restore_suspended() on tests/golden/claimed_drift.txt (check stale=[] — if suspended may-drift notes missing, report exact missing names!)
   - python3 tests/typing_ruler.py --mypy (check Platinum 0 errors!)
   - python3 tests/structure.py (0 raises)
   - python3 tests/closure.py selftest & no-copies
   - python3 tests/cycle_lane.py (30/30)
   - python3 tests/env_drift.py --all (Xeon AVX-512 full check!)
   - python3 tests/entities.py (timeout 2400)
   - GATE_SCOPE=auto BASE_REF=origin/fix/r12-d2-combi-v1133-pr bash tests/run.sh (timeout 2400)
3. Push receipt/updated branch to refs/heads/handoff/r12-ciproxy-combi-v2 and report exact PASS/FAIL summary.
