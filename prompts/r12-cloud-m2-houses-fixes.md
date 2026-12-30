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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-houses-fixes model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-houses-fixes`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-houses-fixes`

---

Implement the 3 code/test repairs from `msg-r12-m2-houses-1828` (`origin/probe/pre-t-review-m2j-houses-3321d46d @ 12535f4d79`) cleanly as 3 atomic commits on top of **`3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`** (`origin/handoff-wip/r12-cloud-m2-joined`) on clean Linux cloud hardware!

Fetch `--no-tags origin refs/heads/handoff-wip/r12-cloud-m2-joined` and `origin/probe/pre-t-review-m2j-houses-3321d46d`, checkout `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`, and read `origin/probe/pre-t-review-m2j-houses-3321d46d:RESULT.md` (if present).

## Exact 3 Atomic Commits (NEVER rewrite `..3321d46ddb`, NO budget raises!)

### Commit 1: Repair `tests/features.py` stand-in at line 9239 (NO `isinstance` in production!)
- `tests/features.py` stops with a traceback at line 9239 (`thermal_learning.py:802`) because the test's stand-in hands out a plain `dict` instead of `EntryConfig`.
- **Repair the test stand-in in `tests/features.py` (and any other stand-in in `tests/features.py` hitting the same error) to hand out `EntryConfig`; DO NOT add an `isinstance` branch in `thermal_learning.py`!**
- Run `python3 tests/features.py` WHOLE and record exact unpiped `rc` + verbatim last line!

### Commit 2: Fix `_buffer_load_key` in `thermal_learning.py` (`382a0517a3`) so first start / upgrade without stored key is NOT a house change
- An owner-set buffer standing-loss rate is currently thrown away on first start of an unchanged house.
- Fix cleanly: the key that says *"the house changed"* must compare like with like — an upgrade or first start without a stored key is **no change** of the house. Follow the same one rule used for every other learned/set value (no special case for this one!).
- Add TDD tests covering ALL 4 cases, **each verified FAILING before the repair and PASSING after**:
  1. First start (no stored key -> owner-set standing-loss rate kept!)
  2. Restart (unchanged house -> kept!)
  3. Upgrade from `v11.3.5`'s stored form (no anchor key -> kept!)
  4. Truly changed tank (buffer tank volume changed -> reset!)
- Pin any new changed-line mutants (`mutation_table.py --scope changed --base 3321d46ddb --pin-killed --max 0` `rc=0`)!

### Commit 3: Make the power-feedback loop cap `(33)` pin actually drive the loop past the cap & kill the mutant
- Currently, removing the cap on the power-feedback loop `(33)` (`_feedback_bounds` / `pump_arbiter.py`) leaves all tests green because the new pin's loop never runs.
- Strengthen the pin so it actually drives the power-feedback loop past the cap, and **prove via `mutant_run.py` (or temporary removal) that removing the cap turns the pin RED and restoring it turns it GREEN!**

## Hard Constraints
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>`.
- **NO budget raises** (`tests/structure_budgets.json` untouched!).
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-houses-fixes`**.

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- `python3 tests/features.py` (WHOLE!)
- `python3 tests/features_model.py`
- `python3 tests/features_inputs.py`
- `python3 tests/guard_pins.py`
- `python3 tests/mutation_table.py --scope changed --base 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d --max 0`
- `python3 tests/comment_ratchet.py`, `python3 tests/closure.py canonical`, `python3 tests/closure.py no-copies`
Include the TDD RED->GREEN proof for Commit 2, mutant kill proof for Commit 3, and all exact `rc` + last lines + NOT RUN list in the final commit body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-houses-fixes`, and stop cleanly.
