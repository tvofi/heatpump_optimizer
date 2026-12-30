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
HPO_SEAT_KEY: role=fixer group=R12-BRC-CKPT2-JOIN-FINAL model=pro
- Role/Topic: `fixer` / `R12-BRC-CKPT2-JOIN-FINAL`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `cef71798ff50cffbf611cc6627f8013a3be91afb`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined`

---

# Fast Final Join: Checkpoint 2 Pre-Freeze (`r12-cloud-brc-ckpt2-join-final`)

- **Base**: `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-join` (`cef71798ff50cffbf611cc6627f8013a3be91afb`, strictly FF over `22fe976d3a` / `f24cf262ab` — NEVER rewrite `..22fe976d3a`!).
- **Return ref**: `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined` (push ONLY to this ref; DO NOT open a PR or touch `main`).

## Exact Join Order (Apply Strictly in Order!)
1. Start at `cef71798ff50cffbf611cc6627f8013a3be91afb`.
2. Cherry-pick / apply `ff5653914737eb098b188cf9931dfa50e7ae45cc` (`r12-cloud-brc-ledger-hygiene`).
3. Cherry-pick / apply `67048316ded5217267bbd0e5e9eb5f60ef13f76f` (`r12-cloud-brc-abc-fixes`).
4. Cherry-pick / apply `a5c8231e2023fde168063b76afc0d7783154adcc` (`r12-cloud-brc-hotwater-f1`, **MUST BE LAST!**).
   - Production code merges cleanly.
   - `tests/features_dhw.py` and `tests/features_plan.py` will conflict: **UNION BOTH SIDES' CHECKS — ZERO checks may disappear!**
   - Compare the list of check names before and after in both `tests/features_dhw.py` and `tests/features_plan.py` and record the exact diff in the commit message / status note!
   - Do **NOT** touch `tests/structure_budgets.json` or `tests/stress_budgets.json` (Claude Code's `r12-brc-structure-pay` seat handles the +3 LOC in `DhwPlanner._plan_dhw_cheapest_first`!).
   - Leave `dhw|one|winter_narrow|shoulder` at `0.147%` (red against `0.1%`).

## Fast Smoke Check & Immediate Push
- Run ONLY fast smoke checks so we push `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined` ASAP (we will fan out all 13 scripts in parallel across cloud slots right after!):
  1. `python3 tests/features_dhw.py`
  2. `python3 tests/features_plan.py` (report exact `rc`, last line, AND exact values for `"that house's hot water stays served"` and zero/negative price days if any fail!)
  3. `python3 tests/features_surface.py`
  4. `python3 tests/guard_pins.py`
  5. `python3 tests/mutation_table.py --normalize` (verify 0 retired keys / inventory agrees!)
- Push IMMEDIATELY to `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined` and report:
  - 40-char `HEAD` SHA
  - Before/after check-name diff for `tests/features_dhw.py` and `tests/features_plan.py`
  - Exact unpiped `rc` and verbatim last line of each of the 5 scripts run + list every script NOT run.
