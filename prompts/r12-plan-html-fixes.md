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
HPO_SEAT_KEY: role=fixer group=r12-plan-html-fixes model=pro
- Role/Topic: `fixer` / `r12-plan-html-fixes`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-plan-html-fixes`, `refs/heads/handoff-body/r12-plan-html-fixes`

---

Owner order (2026-12-21): fix three defects in `tools/plan/replan.py` and `tools/audit/seat/plan_page.py` on Round 12's 131-group `plan.html` (base `origin/main` `8178ae9f36`, roster `origin/handoff/audit-r12-roster`):

1. **Text overlaps in figures and labels (`tools/audit/seat/plan_page.py`)**:
   - Reproduce by rendering Round 12's `plan.html` from `origin/handoff/audit-r12-roster` (`131` groups).
   - Fix all SVG text/label overlaps in the Gantt/timeline, stamp label rows, and summary figures so zero text elements overlap each other or clip outside their SVG containers on desktop and mobile viewports.
   - Add an automated geometry/overlap check (Playwright/Chromium `getBoundingClientRect()` over rendered Round 12 `plan.html` or `plan_page.py --self-test`) demonstrating failure before the fix and zero overlaps after.

2. **Planned stamp spacing (`tools/plan/replan.py`)**:
   - Currently `replan.py` uses `"stamp_every": 3` across all production groups regardless of `kind`.
   - Update stamp scheduling to follow the owner's **3-fix or 1-feature** cadence: every production `feature` group (`kind == "feature"`) triggers its own stamp (`1 feature`), and production `fix` groups trigger a patch stamp every `3` merges (`3 fixes`), with `stamp.next_version` assigning the corresponding minor/patch version.
   - Add failing-first unit tests + mutation proof covering both the 3-fix and 1-feature triggers and null controls (non-production docs/instrument groups do not advance the counter).

3. **Remove stale `v10.*` stamp references (`tools/audit/seat/plan_page.py`)**:
   - Locate and fix the 3 stale `v10.*` occurrences (`v10.0.0`, `v10.2.6`, `v10.4.11`) appearing in Round 12's rendered `plan.html` so Round 12's page derives its version labels from the active round/base (`v11.0.x` / `v12.0.0`) with zero hardcoded `v10.*` leaks.

Follow `dev/governance/roles/fixer.md` strictly:
- Zero edits to `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, or `tests/structure_budgets.json`.
- Run `python3 -I tools/plan/replan.py --self-test`, `python3 -I tools/audit/seat/plan_page.py --self-test`, `python3 tests/structure.py`, `python3 -I tools/audit/seat/ref_privacy.py`, and scoped `GATE_SCOPE=auto` checks.
- Push code to `refs/heads/handoff/r12-plan-html-fixes` and PR body to `refs/heads/handoff-body/r12-plan-html-fixes` (`tools/audit/seat/body_push.sh`).
