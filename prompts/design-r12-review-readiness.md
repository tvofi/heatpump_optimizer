## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-design-review-readiness model=pro
- Role/Topic: `designer` / `r12-design-review-readiness`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-design-review-readiness`

---

# Task: Design Round 12 group `R12-DESIGN-REVIEW-READINESS` (`designer.md`)

Read `CLAUDE.md`, `dev/governance/roles/designer.md`, and `dev/programme/triage/r11-roundend.md` (`P810`, plus `P833`–`P838`, `P847`).
Start from current `origin/main`. This is a **design-only** group — do NOT edit production code.
Push your architect note to:
- `refs/heads/design/r12-design-review-readiness`

## Group spec
- **Group**: `R12-DESIGN-REVIEW-READINESS` (`size=L`, `severity=medium`, `source=proposal-triage`, `gates_finders=false`, `after=[]`)
- **Primary files**: `tools/audit/seat/bus.sh`, `tools/audit/seat/merge_train.py`
- **Brief**: One readiness verdict read by the review gate and the train, the CI sources it accepts (GitHub checks, a ciproxy result at the exact head) and the bot commits a result survives; its inputs (block share, head-to-reviewer median) are re-measured at round 12's start (triage `P810`).

## Deliverables
1. Architect note following `designer.md` covering:
   - Exact verdict schema / single-source-of-truth contract consumed by both the review gate (`bus.sh` / dispatch) and `merge_train.py`.
   - Accepted CI sources (GitHub Actions check runs, cloud CI stand-in / `ciproxy` receipt at exact head SHA) and explicit rules for which bot commits (e.g. `mutation-autofix`, `closures-autofix`, `claimnotes`) a verdict survives vs invalidates.
   - Re-measured Round 12 baseline numbers (block share, head-to-reviewer median, and control/null bounds).
   - Minimal, cohesive implementation plan + test plan + risk/rollback + acceptance checks.
   - Clear list of any owner decisions / policy files touched (`CODEOWNERS`).
2. Zero host paths, no opinions, no `Co-Authored-By`.
3. Do NOT touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
