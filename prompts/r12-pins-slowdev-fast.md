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
HPO_SEAT_KEY: role=fixer group=r12-pins-slowdev-fast model=flash
- Role/Topic: `fixer` / `r12-pins-slowdev-fast`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `503fab534bdaa337eaddc4c062f84d6242e5fbf6`
- Expected return ref(s): `refs/heads/handoff/r12-pins-slowdev-fast`, `refs/heads/handoff-body/r12-pins-slowdev-fast`

---

FAST PURE-LEDGER MUTATION PIN SWEEP for R12-OWNER-SLOW-DEVICE-FALLBACK (refs/heads/handoff/r12-slow-device-over-4962r7 @ 503fab534bdaa337eaddc4c062f84d6242e5fbf6).
Parent base is origin/handoff/r12-pr4962-r7-over-4951r7 (or git merge-base with it; if absent use HEAD~1 or parent commit of Slow-Device commits).
1. Run ONLY fast scripts (NO features_plan.py!):
   python3 tests/mutation_table.py --scope changed --base HEAD~2 --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/features_freeze.py,tests/features_surface.py
   (First check git log --oneline -n 8 to pick the exact base commit right before Slow-Device commits so only Slow-Device own sites are pinned!)
2. Commit ONLY tests/mutation_ledger/killed_by/* changes as tvofi <70032254+tvofi@users.noreply.github.com>.
3. Run python3 tests/mutation_table.py --scope changed --base <base> --max 0 and report exact pinned + remaining count.
4. Push to refs/heads/handoff/r12-pins-slowdev-fast.
