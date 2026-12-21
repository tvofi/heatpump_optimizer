## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-design-review-readiness-r2 model=pro
- Role/Topic: `design-reviewer` / `r12-design-review-readiness-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `5a2e8605d5cacb04498d7b9ebdf53d4e01a0f47f`
- Expected return ref(s): `refs/heads/design-verdict/r12-design-review-readiness-r2`

---

# Task: Design Review Round 2 of 3 for `R12-DESIGN-REVIEW-READINESS` (`design-review.md`)

Read `CLAUDE.md`, `dev/governance/roles/design-review.md`, the Round 1 verdict (`origin/design-verdict/R12-DESIGN-REVIEW-READINESS:VERDICT.md` at `ec550d2215`), and the revised architect note on `origin/design/r12-design-review-readiness-r2` at exact SHA `5a2e8605d5` (`design.md`).
Push your verdict to:
- `refs/heads/design-verdict/R12-DESIGN-REVIEW-READINESS-r2` (containing `VERDICT.md`)

## Focus
1. Verify **every single** blocking revise point (1–8) from Round 1 `VERDICT.md` is cleanly resolved.
2. Verify carries `dr-1`–`dr-6` (including headerless `perpr-A.tsv` / `perpr-B.tsv` line-1 fix).
3. Verify zero bypass holes, zero `bus.sh --self-test` breakage across the PR 1 / PR 2 split, and accurate `CODEOWNERS` / owner decisions.
4. End `VERDICT.md` with `Design review: approve <full-40-hex-sha>` or `Design review: revise <full-40-hex-sha> ...`.
5. Zero host-absolute paths, no opinions, no `Co-Authored-By`.
