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
HPO_SEAT_KEY: role=fixer group=desrev-r12-owner-setup-tests-40810414 model=pro
- Role/Topic: `fixer` / `desrev-r12-owner-setup-tests-40810414`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `40810414ff427966bb50d2bd6d5de59c5a650f43`
- Expected return ref(s): `refs/heads/handoff/desrev-r12-owner-setup-tests-40810414`, `refs/heads/handoff-body/desrev-r12-owner-setup-tests-40810414`

---

# Design Review (Round 3): `R12-OWNER-SETUP-TESTS` (`40810414ff427966bb50d2bd6d5de59c5a650f43`)

Role: adversarial round-3 `design-review` (`dev/governance/roles/design-review.md`).
Target ref: `refs/heads/design/r12-owner-setup-tests`
Pinned head SHA: `40810414ff427966bb50d2bd6d5de59c5a650f43`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/design-verdict/r12-owner-setup-tests` at `a8e3ac01` (always fetch with `+refs/heads/design-verdict/r12-owner-setup-tests:refs/remotes/origin/design-verdict/r12-owner-setup-tests` because verdict commits are orphan/non-fast-forward).
Return ref: `refs/heads/design-verdict/r12-owner-setup-tests` (override any generic fixer return ref; orphan commit containing `verdict.md` and `ev/HEAD.txt`).

**Binding orchestrator ruling:** **Option A** (`1/7` nightly, `24` houses/night, `~13.0 CPU h`/night, 4–6 runners, max 21-week rotation) was ruled over Option B (`88.3 CPU h`/night). Verify `design.md` implements Option A cleanly; do NOT treat Option A vs Option B as an open decision.

Check out a FULL checkout (`--no-tags`, never shallow) at `40810414ff427966bb50d2bd6d5de59c5a650f43`.

## Verify independently on Linux

1. Check every revise point of `a8e3ac01` against `design.md` and `spike/r3/*` (`README.txt`, `combi_check3.py`, `gen3.py`, `house3.py`, `house3_fast.py`, `read3.py`, `verify_days3.py`, `measured_r3*.jsonl`, `i119_probe.txt`, `rows3.json`).
2. Independently run `spike/r3` verification scripts (`combi_check3.py`, `verify_days3.py`, `read3.py` / spot checks) to confirm outputs match the committed `.out` / `.jsonl` files and no silent setting or axis drop exists.
3. Check simplicity & generality (owner 2026-12-25 ruling): no special-case threshold/gate added for a single test row; every cited `origin/main` line number matches `d8f38327b87267b91f14ac81d5583ce166e986e0`.
4. Run `python3 -I tools/audit/seat/ref_privacy.py` (zero host paths or local usernames in `verdict.md` or `ev/`).

## Verdict & evidence format (strict)

- Orphan commit pushed to `refs/heads/design-verdict/r12-owner-setup-tests` containing:
  - `ev/HEAD.txt` holding exact `40810414ff427966bb50d2bd6d5de59c5a650f43` (NO case-colliding `ev/` files).
  - `verdict.md` whose line 1 is exact:
    `Design review: approve 40810414ff427966bb50d2bd6d5de59c5a650f43`
    or:
    `Design review: revise 40810414ff427966bb50d2bd6d5de59c5a650f43: <concise reason>`
- Every finding item (notes included) MUST carry `Carry: <group>`, `Carry: #<issue>`, or `Carry: dismissed: <reason of 2+ words>` (`Carry: none` refused).
