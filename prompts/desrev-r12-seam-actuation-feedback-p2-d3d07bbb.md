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
HPO_SEAT_KEY: role=fixer group=desrev-r12-seam-actuation-feedback-p2-d3d07bbb model=pro
- Role/Topic: `fixer` / `desrev-r12-seam-actuation-feedback-p2-d3d07bbb`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d3d07bbbeab89109a24387e3f54da35b3f5cff37`
- Expected return ref(s): `refs/heads/handoff/desrev-r12-seam-actuation-feedback-p2-d3d07bbb`, `refs/heads/handoff-body/desrev-r12-seam-actuation-feedback-p2-d3d07bbb`

---

# Design Review (Round 2): `R12-SEAM-ACTUATION-FEEDBACK` Part 2 (`d3d07bbbeab89109a24387e3f54da35b3f5cff37`)

Role: adversarial round-2 `design-review` (`dev/governance/roles/design-review.md`).
Target ref: `refs/heads/design/r12-seam-actuation-feedback-p2-fresh`
Pinned head SHA: `d3d07bbbeab89109a24387e3f54da35b3f5cff37`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/design-verdict/r12-seam-actuation-feedback-p2` at `14bff3d6c6` (always fetch with `+refs/heads/design-verdict/r12-seam-actuation-feedback-p2:refs/remotes/origin/design-verdict/r12-seam-actuation-feedback-p2` because verdict commits are orphan/non-fast-forward).
Return ref: `refs/heads/design-verdict/r12-seam-actuation-feedback-p2` (override any generic fixer return ref; orphan commit containing `verdict.md` and `ev/HEAD.txt`).

Check out a FULL checkout (`--no-tags`, never shallow) at `d3d07bbbeab89109a24387e3f54da35b3f5cff37`.
Read in full: `design.md`, `results.txt`, `spike.patch`, `dev/audit/harnesses/m5_level.py`, `dev/audit/harnesses/m6_solver.py`, and prior verdict `14bff3d6c6`.

## Verify independently on Linux

1. **Acceptance test (main's upper bound across Flow and Return)**:
   - Does keeping `origin/main`'s upper bound (heating ceiling + controller's limit) clear every Flow and Return row across pump sizes with zero setup worse under the owner's 25 December rule (bill + comfort terms with the product's own weights + priced store end-heat; a row is worse when it rises beyond null-control noise; missed hot water or a broken hard limit is never bought with money)?
2. **Real solver & matrix**:
   - Real solver run on Flow units; full matrix enumerated in the design (not deferred to the fixer); product's own solve intervals (30 min, with 2 h beside it); each house's settings proven read, coordinator's own settings, settled start; `#4654` folded cleanly.
3. **Simplicity & generality (owner 2026-12-25 ruling)**:
   - No gate, threshold, or branch added for a single failing row; every rule and constant justified by physics, user setting, or measured budget.
   - Verify the claimed `archscore` delta (`dS=+0.0006`) by running `tools/audit/archscore/` on `spike.patch` applied to `origin/main` (`d8f38327b872`).
4. **Hygiene**:
   - Verify cited `origin/main` line numbers against `d8f38327b87267b91f14ac81d5583ce166e986e0`.
   - Run `python3 -I tools/audit/seat/ref_privacy.py` (zero host paths or local usernames in `verdict.md` or `ev/`).

## Verdict & evidence format (strict)

- Orphan commit pushed to `refs/heads/design-verdict/r12-seam-actuation-feedback-p2` containing:
  - `ev/HEAD.txt` holding the exact 40-char SHA `d3d07bbbeab89109a24387e3f54da35b3f5cff37` (and NO other `ev/` file differing only by case).
  - `verdict.md` whose line 1 is exact:
    `Design review: approve d3d07bbbeab89109a24387e3f54da35b3f5cff37`
    or:
    `Design review: revise d3d07bbbeab89109a24387e3f54da35b3f5cff37: <concise reason>`
- Every finding item (notes included) MUST carry a line `Carry: <group>`, `Carry: #<issue>`, or `Carry: dismissed: <reason of two words or more>` (`Carry: none` is refused by the bus).
