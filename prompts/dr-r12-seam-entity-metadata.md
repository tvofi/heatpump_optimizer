## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=dr-r12-seam-entity-metadata model=pro
- Role/Topic: `design-reviewer` / `dr-r12-seam-entity-metadata`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `cdc0068ede8bd0fb5e51b6218b7c3ba8314b1f29`
- Expected return ref(s): `refs/heads/design-verdict/dr-r12-seam-entity-metadata`

---

Independent adversarial design review (`dev/governance/roles/design-review.md`) for Round 12 group `R12-SEAM-entity-metadata` (`size=L`, unblocks `R12-NZONE-CYCLE-SURFACE`).
Design ref: `refs/heads/design/design-r12-seam-entity-metadata` (commit `cdc0068ede`, base `origin/main` `89df4c1b29d87e25e92ff3b0a435cff51c461535`).

Review `design.md` thoroughly against:
1. Owning seam/module boundaries and whether every issue/site in the group brief is covered cleanly.
2. Correctness of HA entity metadata (no reserved `unknown` option, `ENUM` where appropriate, units/device classes/state classes, translations).
3. Completeness of planned mutation proofs, null controls, and regression tests.
4. Architecture score (`tools/audit/archscore/`) impact and structural ratchet compliance (zero unapproved budget raises).
5. Clean scope (no production code edits, no absolute host home paths, no `VERSION`/manifest/`RELEASE_NOTES.md` edits).

Push your orphan `verdict.md` to `refs/heads/design-verdict/R12-SEAM-entity-metadata` with line 1:
- `Design review: approve <full-40-hex-design-sha>` OR
- `Design review: revise <full-40-hex-design-sha> <reason>`
Do not open any PR.
