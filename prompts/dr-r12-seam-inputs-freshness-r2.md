## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-seam-inputs-freshness-r2 model=pro
- Role/Topic: `design-reviewer` / `r12-seam-inputs-freshness-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design-verdict/r12-seam-inputs-freshness-r2`

---

You are a Round 12 `design-reviewer` reviewing Round 2 of `design.md` for `R12-SEAM-inputs-freshness` at `refs/heads/design/r12-seam-inputs-freshness-r2` (`cdbd256069664b3b68c373aae27713d44ae7678c`, previous draft `0930470b11` received `Design review: revise class-open, architecture-unsound, harness` at `origin/design-verdict/R12-SEAM-inputs-freshness`).

Task:
1. Fetch `origin/main`, `origin/design/r12-seam-inputs-freshness-r2`, and `origin/design-verdict/R12-SEAM-inputs-freshness`.
2. Verify all 5 Round 1 revise points are cleanly addressed:
   - `class-open`: `ledger.py:436` and `scenario_savings.py:303` added to §2.C, §6, and §10 (no `0.0` fabrication when `pending["grid_fee"]` is `None`).
   - `architecture-unsound`: `tools/audit/classes/n_staleness.py:90` widened to `n.endswith(("_ENTITY", "_SENSOR"))`.
   - `architecture-unsound`: `inputs.py:1211` future-stamp bypass resolved (fixed independently of `limit` or properly carried/retracted).
   - `architecture-unsound`: `quiet_windows.compose` forwards `reader`, `measured_ceiling_kw` routes through `_power_entity_kw(..., reader=r)`, and standalone `_POLLING_SOURCES` limitation documented.
   - `harness`: `r12pre/find/D1-k2: D/meter_age_bypass.py` verification contract executes cleanly after `2026-12-10`.
3. Verify fixer notes are carried, Option A/B on `#4493` is cleanly documented, zero production edits, zero budget raises, and zero host path leaks.
4. Push your full verdict to an orphan commit under `refs/heads/design-verdict/R12-SEAM-inputs-freshness-r2` with headline `Design review: approve <full-sha>` or `Design review: revise <full-sha> <reasons>`. Never include literal host home paths.
