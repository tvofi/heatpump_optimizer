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
HPO_SEAT_KEY: role=fixer group=r12-seam-card-visual model=pro
- Role/Topic: `fixer` / `r12-seam-card-visual`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-card-visual`, `refs/heads/handoff-body/r12-seam-card-visual`

---

Round 12 Wave 1 group `R12-SEAM-card-visual` (base `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

**Files in scope:** custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js

**Roster brief:**
The card paints from its tokens: slot-editor lanes and the savings chip at 3:1 or better, tick labels and Configure chip lines apart, Tab order by drawn position, type tokens for every text, helper text on the editor's fields. Hot-file order behind round 11's R11-OWNER-SETUP-PROCESS-VIEW if it is carried. 7 issues (0 merged in), 8 finding ids, size M; class tags P9. Plan: ADR-R12-012 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Revision 5: closes class roll-up(s) #4741 (R12-P9), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

Follow `dev/governance/roles/fixer.md` strictly (failing test first, mutation proof, null control, scoped `GATE_SCOPE=auto` checks, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, zero host paths).
Push code to `refs/heads/handoff/r12-seam-card-visual` and PR body to `refs/heads/handoff-body/r12-seam-card-visual` (`tools/audit/seat/body_push.sh`).
