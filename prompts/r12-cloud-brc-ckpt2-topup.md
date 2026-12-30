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
HPO_SEAT_KEY: role=fixer group=R12-BRC-CKPT2-TOPUP model=pro
- Role/Topic: `fixer` / `R12-BRC-CKPT2-TOPUP`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `da370ea4b4e98ffd83309687ab4997c3d232bb52`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-freeze-cand`

---

# Checkpoint 2 Freeze Candidate Top-Up (`r12-cloud-brc-ckpt2-topup`)

- **Base**: `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined` (`da370ea4b4e98ffd83309687ab4997c3d232bb52`, strictly FF over `22fe976d3a` — NEVER rewrite `..22fe976d3a`!).
- **Return ref**: `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-freeze-cand` (push ONLY to this ref; DO NOT open a PR or touch `main`).

## Exact Steps
1. Start at `da370ea4b4e98ffd83309687ab4997c3d232bb52`.
2. Cherry-pick / apply `refs/heads/handoff-wip/r12-brc-structure-pay` (`2021c46d9f34f9e9e2f4b54c9786cdf1c2eba0b0` — 2 commits on `cef71798ff`: `e3963cdb9c` typing + `2021c46d9f` `_plan_dhw_cheapest_first` dedup).
3. Cherry-pick / apply `refs/heads/handoff-wip/r12-brc-speed-notes` (`d53acb91803bb023a099eab2890c77e42ed8dcab` — 4 small commits; its last commit `bar 2.6 to 0.4` follows `a5c8231e20`).
4. Repair the two stand-in sources so scripts run to 100% completion (zero shortened runs):
   - Add `one_store` to the stand-in source (`_DsArb` in `tests/features_plan.py` and the stand-in near `tests/features.py:65771`) so `pump_arbiter.py _effective` never raises `AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store'`.
   - Add `combi_heat_stop_c` to the stand-in source (`_ep_row` in `tests/features_inputs.py` and any stand-ins in `tests/features.py` lacking it).
5. Check `tests/features_surface.py:11167`: `67048316de` restored `_worst_substep_rate` to `22fe976d3a` (so stiff house returns `1` substep, green at `22fe976d3a`), whereas `cef71798ff` had an older line-11167 edit. Restore `features_surface.py:11167` to match `67048316de` / `22fe976d3a` so `tests/features_surface.py` passes `1474/1474`!
6. Leave `guard_pins` pin `5b123e9e` ("step at p_dhw_max - 1e-6 is full") untouched (Claude Code's `r12-brc-hotwater-pin` settles it) and leave `dhw|one|winter_narrow|shoulder` at `0.147%`.
7. Do NOT touch `tests/structure_budgets.json` or `tests/stress_budgets.json`.

## Fast Verification & Immediate Push
Run ONLY these fast scripts and report exact unpiped `rc` + verbatim last line (with check counts!):
- `python3 tests/structure.py` (must be `rc=0`!)
- `python3 tests/features_dhw.py`
- `python3 tests/features_surface.py`
- `python3 tests/features_inputs.py`
- `python3 tests/features_plan.py`
- `python3 tests/mutation_table.py --normalize`
Push IMMEDIATELY to `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-freeze-cand` so we can fan out all 15 scripts in parallel across our free cloud slots!
