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
HPO_SEAT_KEY: role=fixer group=r12-seam-blueprints model=pro
- Role/Topic: `fixer` / `r12-seam-blueprints`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-blueprints`, `refs/heads/handoff-body/r12-seam-blueprints`

---

Round 12 Wave 1 group `R12-SEAM-blueprints` (base `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

**Files in scope:** docs/automations.md, blueprints/automation/notify_on_manual_plan.yaml, tests/manual_plan.py, custom_components/heatpump_optimizer/inputs.py, custom_components/heatpump_optimizer/ledger.py, dev/audit/rounds/r12pre/D4-k2/C/blueprints.py

**Roster brief:**
Blueprints behave as documented: notify_on_manual_plan sends once per change, the notifications blueprint takes a future timestamp and renders the wood-without-price sentence, and entity selectors carry the integration filter. Prework: prework/r12/4459 READY is the start. 4 issues (0 merged in), 4 finding ids, size M; class tags P1. Plan: ADR-R12-011 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4459 (READY); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta.

Follow `dev/governance/roles/fixer.md` strictly (failing test first, mutation proof, null control, scoped `GATE_SCOPE=auto` checks, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, zero host paths).
Push code to `refs/heads/handoff/r12-seam-blueprints` and PR body to `refs/heads/handoff-body/r12-seam-blueprints` (`tools/audit/seat/body_push.sh`).
