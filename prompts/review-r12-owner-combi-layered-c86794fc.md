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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-combi-layered-c86794fc model=pro
- Role/Topic: `fixer` / `review-r12-owner-combi-layered-c86794fc`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c86794fcd91d83cc76ff5f66b7d6b6427775bede`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-combi-layered-c86794fc`, `refs/heads/handoff-body/review-r12-owner-combi-layered-c86794fc`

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
HPO_SEAT_KEY: role=reviewer group=review-r12-owner-combi-layered-c86794fc model=pro
- Role/Topic: `reviewer` / `review-r12-owner-combi-layered-c86794fc`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/probe/pre-owner-combi-layered-c86794fc-local`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-reviewer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Before pushing run `ref_privacy.py guard`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `review-r12-owner-combi-layered-c86794fc`.

---

# review-r12-owner-combi-layered-c86794fc

Adversarially review **`R12-OWNER-COMBI-LAYERED`** (`refs/heads/handoff/r12-owner-combi-layered` at **`c86794fcd91d83cc76ff5f66b7d6b6427775bede`**, body `refs/heads/handoff-wip/r12-owner-combi-layered-body` at **`71198a5f54abe90e26dedd52263a395c51862265`**), base `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`), live `origin/main` `60032bc8ebd4111caea1bf870c59f3c9be7a737d`.

## Context & Parallel Boxes

Two dedicated `ciproxy` boxes run in parallel to finish the long-running measurement legs left open by the fixer's 600s VM command cap:
- `ciproxy-combi-layered-null-and-eof`: full 478-install non-combi null control + EOF runs of `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, and `tests/features_plan.py`.
- `ciproxy-combi-layered-gate-194`: design section 6 / verdict `ce4fcc18` settled pre-merge gate at 30 min and 2 h across active combi installs + second plant with 25 Dec single-number scores and null-noise spreads.

Judge code, design fidelity, tests, mutants, structure, goldens, and privacy independently here, and explicitly list those external `ciproxy` legs under `## Pending external verification` rather than blocking solely because they run on those boxes.

## Required Checks

1. Detached worktree at `c86794fcd91d83cc76ff5f66b7d6b6427775bede`. Read in full:
   - `71198a5f54abe90e26dedd52263a395c51862265:BODY.md`
   - `origin/design/r12-owner-combi-layered:design.md` (`dad7d929e6fbe8794882e03f4d0ed72e1da1b932`)
   - `origin/design-verdict/r12-owner-combi-layered:verdict.md` (`ce4fcc18810ec15776569a6dcc3eed2df3a87c34`)
2. Verify all 3 binding owner rulings in code and tests:
   - **Option 1B**: existing active combi stores migrate with `combi_store = "unasked"` and plan as `layered` (share `0`) until user answers the repair notice; new setups preselect `layered`.
   - **Option 2A**: clean general two-tank model with zero per-setup special-case off switches (only the 4 small residual cells accepted in `ce4fcc18`).
   - **Decision 3**: `tank_in_tank` stays at share `0`.
   - Check design verdict notes **F1–F6, F10, F11**, `outlet_bounded_kw` handling, `store_as_two_tanks` idempotence, and 6-language translations (`da`, `de`, `en`, `fi`, `nb`, `sv`).
3. Adversarial mutation checks (using `tools/audit/seat/mutant_run.py` or targeted in-memory mutations):
   - `store_as_two_tanks`, `valve_store.buffer_charged`, `ThermalParameters.combi_read_lower_probe`, `CombiStoreRepairFlow`, `_combi_store_values`, and `_merge_options` (plus `entry_config.py` / `issues.py` / `_clamp_effectiveness` added after the fixer's earlier `dhw`/`actuation`/`block_duty` passes!).
4. Verification commands:
   - `python3 tests/structure.py` (confirm zero budget raises, 5 lowered).
   - `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` (verify zero stale pins; verify the 99 deleted pins match removed lines; note any `ADDED UNPINNED` sites vs fixer's `BODY.md`).
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py` (verify 50/57 byte-identical and inspect the exact 7 changed scenarios `config_flow` + 6 `coord_*` `split_method` strings; verify `claimed_drift.txt` untouched).
   - `node tests/card.mjs && node tests/card_drift.mjs`
   - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_model.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_surface.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`
   - Confirm `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched.
   - Confirm `git merge-tree --write-tree 60032bc8ebd4111caea1bf870c59f3c9be7a737d HEAD` exits `0`.
   - Run `python3 -I tools/audit/seat/ref_privacy.py guard` over the verdict commit.
5. Push `verdict.md` starting with `Fix review: merge c86794fcd91d83cc76ff5f66b7d6b6427775bede` or `Fix review: blocked c86794fcd91d83cc76ff5f66b7d6b6427775bede <short cause>`, plus `ev/HEAD.txt` (`c86794fcd91d83cc76ff5f66b7d6b6427775bede`), to `refs/heads/probe/pre-owner-combi-layered-c86794fc-local`.
6. Post comms `DONE` with the verdict SHA and outcome, run `bash $HOME/seat_comms.sh done finished`, end cleanly.

Comms topic `review-r12-owner-combi-layered-c86794fc`
