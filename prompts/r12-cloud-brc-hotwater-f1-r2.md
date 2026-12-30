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
HPO_SEAT_KEY: role=fixer group=R12-BRC-HOTWATER-F1-R2 model=pro
- Role/Topic: `fixer` / `R12-BRC-HOTWATER-F1-R2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1-r2`

---

# FAST RE-DISPATCH (r2): r12-cloud-brc-hotwater-f1-r2
**CRITICAL SPEED INSTRUCTION**: The prior attempt stalled for ~2h. Do NOT run any slow `mutation_table.py` loop or `stress.py` or `optimality.py`!
1. Apply the patch + all 7 decisions below cleanly on `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab`).
2. Run ONLY fast targeted verification: `python3 tests/features_dhw.py`, `python3 tests/features_plan.py`, `python3 tests/physics_metamorphic.py`, `python3 tests/structure.py`.
3. Push IMMEDIATELY to `refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1-r2` and report exact `HEAD`, unpiped `rc`, and verbatim last line of each script run + list every script NOT run.

---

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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-hotwater-f1 model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-hotwater-f1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1`

---

Apply Opus's Finding 1 hot-water repair (`origin/probe/pre-t-patch-brc-combi-readiness @ 905afe72cbd1170dffc080fcb10437f971e9acef`, `patch.diff`) and implement ALL 7 owner/lead decisions from `msg-r12-hotwater-patch-1752` cleanly on top of `f24cf262ab6f829b5e3bc269699020f3df1e315d` (`origin/handoff-wip/r12-brc-ckpt2`)!

1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-brc-ckpt2` and `origin/probe/pre-t-patch-brc-combi-readiness`, checkout `f24cf262ab6f829b5e3bc269699020f3df1e315d`, read `origin/probe/pre-t-patch-brc-combi-readiness:RESULT.md` WHOLE, and apply `patch.diff` cleanly (`git apply`).
2. Implement ALL 7 decisions from `msg-r12-hotwater-patch-1752`:
   - **(1) Eight-cell check (`tests/features_plan.py`)**: use the author's question — *"the plan's priced miss is no more than that of the same store charged at full power in every step"* (NOT *"no more than a separate tank"*).
   - **(2) `outlet_bounded_kw` standing loss (`0.10 K` under 55 C limit)**: **DO NOT change it** (carry to Round 13).
   - **(3) `tests/optimality.py` `dhw|two|winter_moderate|winter_cold`**: **remove the stale exemption**.
   - **(4) `tests/optimality.py` `dhw|one|winter_narrow|shoulder`**: **add NO exemption** — measure its exact % on this tree and report the number!
   - **(5) `tests/stress.py` softplus vs hard hinge**: **change NO floor** — measure its exact ratio on this tree and report the number!
   - **(6) Bounded-work check in `tests/features_plan.py` (`28,592` tank steps in 2 builds vs `10,000` allowed — MUST BE CURED, NOT RE-RECORDED!)**: find what starts the second build and make the held charge count against the work budget like every other stage so a slow machine never pays for a second build and the bounded-work check passes (`<= 10,000` steps, 1 build) cleanly!
   - **(7) `tests/guard_pins.py` `brc-v1135` + mutation ledger**: update `brc-v1135` for the one call of `hold_to_the_hour`, and pin the new `block_kw` line (and any new work-budget lines from #6) in `tests/mutation_ledger/killed_by/` (`mutation_table.py --scope changed --base f24cf262ab --pin-killed --max 0` `rc=0`)!
3. Hard constraints:
   - Author & Committer: `tvofi <70032254+tvofi@users.noreply.github.com>`.
   - NO budget raises (`tests/structure_budgets.json`, `tests/stress_budgets.json` untouched!).
   - Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1`.
4. Verification at committed HEAD (record exact unpiped `rc` + verbatim last line + NOT RUN list in commit body and status note):
   - `python3 tests/features_plan.py`
   - `python3 tests/features_dhw.py`
   - `python3 tests/optimality.py` (including exact `dhw|one|winter_narrow|shoulder` %)
   - `python3 tests/physics_metamorphic.py` (explicitly noting `2z_no_valve` energy-balance check!)
   - `python3 tests/mutation_table.py --scope changed --base f24cf262ab6f829b5e3bc269699020f3df1e315d --max 0`
   - `python3 tests/comment_ratchet.py`, `python3 tests/closure.py canonical`, `python3 tests/closure.py no-copies`
   - Softplus ratio measurement on `shoulder/tariff+pv+cycle`!
Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1` and stop cleanly.
