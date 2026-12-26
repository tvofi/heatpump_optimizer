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
HPO_SEAT_KEY: role=fixer group=review-r12-class-close-product-p2b-8fa0b155 model=pro
- Role/Topic: `fixer` / `review-r12-class-close-product-p2b-8fa0b155`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44`
- Expected return ref(s): `refs/heads/handoff/review-r12-class-close-product-p2b-8fa0b155`, `refs/heads/handoff-body/review-r12-class-close-product-p2b-8fa0b155`

---

## HPO Cloud Seat Dispatch: REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fix-review --out <scratch>/role-pack.md` before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fix-review.md`.

--- SEAT ---
HPO_SEAT_KEY: role=reviewer group=review-r12-class-close-product-p2b-8fa0b155 model=pro
- Role/Topic: `reviewer` / `review-r12-class-close-product-p2b-8fa0b155`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/probe/pre-class-close-product-p2b-8fa0b155-local`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-reviewer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Before pushing run `ref_privacy.py guard`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `review-r12-class-close-product-p2b-8fa0b155`.

---

# review-r12-class-close-product-p2b-8fa0b155

Adversarially review the slow-computer update **`R12-CLASS-CLOSE-PRODUCT` `p2 + p2b`** (`refs/heads/handoff/r12-class-close-product-p2b` at **`8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44`**, body `refs/heads/handoff-body/r12-class-close-product-p2b` at **`caba32f9a74e87c2f435d45199d0f5188549b7d6`**), base `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`), live `origin/main` `60032bc8ebd4111caea1bf870c59f3c9be7a737d`.

## Focus Checks (do NOT skip!)

1. **Detached worktree at `8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44`**; read `caba32f9a74e:BODY.md` in full and inspect `git diff d8f38327b87267b91f14ac81d5583ce166e986e0...8fa0b15572a7`.
2. **Test gaps explicitly left un-re-run by the fixer**:
   - Run `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (especially covering the edits at lines 11084 and 11248 — confirm both pass cleanly, and check that the clock mock at line 11084 does not hide a real bug).
   - Run `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` and `python3 tests/guard_pins.py`.
3. **Slow-machine pacing & fuse advisor port**:
   - Verify `fuse_advisor.py` holds the single copy of `advice_stands` and `fuse_advice` (zero duplicate copy in `whatif.py`), preserves `main`'s verdict-month check alongside `p2`'s timestamp-month check and 1-day error retry, and handles future timestamps safely (`0.0 <= elapsed`).
   - Run `python3 dev/audit/harnesses/r12_whatif_fit.py day --plan-min 9 --hours 12 --interval-min 15 --fuse` (confirm `cut=0`, `most_solves_per_interval=1`).
   - Run `python3 tests/cycle_lane.py` and check `tests/cycle_budgets.json` against `origin/main` (remember tvofi approved the `v11.1.1` `loop_calls` budget raise ONLY on condition that this slow-machine update fixes it — verify exact numbers!).
   - Verify `whatif.can_bind` and `_build_data_dict` ordering inside `solve_gate.async_publish_solved` and `part.announce` (cannot suppress/delay a new plan or drop refreshed readings / `sensor_advisor`).
4. **Single-pass reads & mutation/structure/privacy**:
   - Adversarially mutate key new guards (`whatif.can_bind`, `solve_gate` `TURN_SOLVES * plan_s >= limit_s`, `advice_stands` future-stamp / 1-day error retry, `InputReader` `Mapping`). Confirm mutants are killed.
   - Run `python3 tests/structure.py` (zero budget raises vs `origin/main`).
   - Run `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` — confirm zero stale pins and verify whether the 29 unpinned sites are all genuine `ADDED UNPINNED` (for `mutation-autofix`) vs any stale/broken pin.
   - Run `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only d8f38327b87267b91f14ac81d5583ce166e986e0` and verify `VERSION`, `manifest.json`, `RELEASE_NOTES.md` untouched.
   - Confirm `git merge-tree --write-tree origin/main HEAD` (`60032bc8ebd4`) is clean.
   - Run `python3 -I tools/audit/seat/ref_privacy.py guard` over the verdict commit.
5. **Publish verdict**: write `verdict.md` starting with `Fix review: merge 8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44` or `Fix review: blocked 8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44 <short cause>`, plus `ev/HEAD.txt` (`8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44`), push ONLY to `refs/heads/probe/pre-class-close-product-p2b-8fa0b155-local`.
6. Post comms `DONE` with verdict SHA and outcome, run `bash $HOME/seat_comms.sh done finished`, end cleanly.

Comms topic `review-r12-class-close-product-p2b-8fa0b155`
