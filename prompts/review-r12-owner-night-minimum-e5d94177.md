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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-night-minimum-e5d94177 model=pro
- Role/Topic: `fixer` / `review-r12-owner-night-minimum-e5d94177`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e5d941771290027068758b53178637651a472147`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-night-minimum-e5d94177`, `refs/heads/handoff-body/review-r12-owner-night-minimum-e5d94177`

---

# Delta Fix Review (Round 2): `R12-OWNER-NIGHT-MINIMUM` (`e5d941771290027068758b53178637651a472147`)

Role: adversarial round-2 delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-owner-night-minimum`
Body ref: `refs/heads/handoff-wip/r12-owner-night-minimum-body` (`0ce7db189b892436a9cb65bfb9a9e0e67fbb08e1`, `BODY.md`)
Pinned head SHA: `e5d941771290027068758b53178637651a472147`
Stacked base: `1a1ffae66528975692628821187f5be7e50d9f2c` (unmerged D2 candidate, same base as round-1 verdict `64417304` on `df12bb7e673355569dce3f13c76e9da867dd0519`).
Verdict return ref: `refs/heads/probe/pre-owner-night-minimum-e5d94177-local` (orphan commit containing `verdict.md`).

Check out a detached FULL checkout (`--no-tags`, never shallow) at `e5d941771290027068758b53178637651a472147`.

**Scope rule**: Judge ONLY this group's own diff over `1a1ffae66528975692628821187f5be7e50d9f2c` (it cannot merge before D2 lands). Do NOT block on D2-base conflicts against `origin/main` or the `REFUSAL` blob's D2-base stale pins against `5b44b10d9568`.

Verify independently on Linux that all 3 blocking findings from round-1 verdict `64417304` are closed:
1. **Finding 1 (`test-regression`)**: `tests/features_plan.py:11342-11350` (`_nz_bounded`) passes on `e5d941771290027068758b53178637651a472147` with zone night floors unchanged when `zone.min_c is None`.
2. **Finding 2 (`mutation-vacuous`)**: `comfort_band.py:210` `<= COMFORT_TEMP_NIGHT_SELECTOR_MAX` boundary mutant AND `zone_solver.py:127` mutant are both killed by tests (verify via `mutant_run.py` or independent manual mutation check).
3. **Finding 3 (`class-open`)**: D12 combination matrix and one-number independent-plant before/after comparison in `0ce7db189b892436a9cb65bfb9a9e0e67fbb08e1:BODY.md` hold — verify all default null controls are byte-identical and no setup is worse beyond null noise.

Also verify:
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- `python3 -I tools/audit/seat/ref_privacy.py` (zero host paths or local usernames in commits, `BODY.md`, or `verdict.md`).

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Fix review: merge e5d941771290027068758b53178637651a472147`
  or:
  `Fix review: blocked e5d941771290027068758b53178637651a472147 <reason>`
- Push orphan commit with `verdict.md` to `refs/heads/probe/pre-owner-night-minimum-e5d94177-local`.
