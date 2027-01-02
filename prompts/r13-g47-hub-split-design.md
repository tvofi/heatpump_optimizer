## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=R13-HUB-SPLIT-design model=pro
- Role/Topic: `designer` / `R13-HUB-SPLIT-design`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `2f84075bd919e20df1bef111db879414b2e34b6d`
- Expected return ref(s): `refs/heads/design/r13-hub-split`

---

# G47-3: R13-HUB-SPLIT design note (no code)

- **Group**: `R13-HUB-SPLIT` in `origin/handoff/audit-r13-roster:dev/programme/rosters/wave-r13-groups.json` (and `origin/plan/r13` ADRs).
- **Deliverable**: a complete design note (`dev/audit/rounds/round13/DESIGN/r13-hub-split/design.md`) naming owning module, moves, order, and measured `tools/audit/archscore/score.py` before and after. **NO production code yet.**
- **Push**: `refs/heads/design/r13-hub-split` and `refs/heads/probe/agy-g47-hub-split` (`RESULT.md` <=20 lines, `BODY.md`, `TITLE.txt`, `logs/`).
- **Rules**: `dev/governance/roles/designer.md` on `origin/main`. Commit author `hpo-fixer <70032254+tvofi@users.noreply.github.com>`, no machine paths. Push `PROGRESS` within 10 min and every 30 min.
