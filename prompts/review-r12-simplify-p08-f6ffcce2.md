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
HPO_SEAT_KEY: role=fixer group=review-r12-simplify-p08-f6ffcce2 model=pro
- Role/Topic: `fixer` / `review-r12-simplify-p08-f6ffcce2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`
- Expected return ref(s): `refs/heads/handoff/review-r12-simplify-p08-f6ffcce2`, `refs/heads/handoff-body/review-r12-simplify-p08-f6ffcce2`

---

# Delta Fix Review: `R12-SIMPLIFY-P08` (`f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`)

Role: adversarial delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-simplify-p08`
Body ref: `refs/heads/handoff-wip/r12-simplify-p08-body` (`396ee9bf59`)
Pinned head SHA: `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`
Stacked base: D2 base `ca2af75a9da` (NOT yet merged onto `origin/main` — all 10 `origin/main` conflicts are inherited from `ca2af75a9da`, so do NOT block on `origin/main` conflicts against `ca2af75a9da`; review own diff `ca2af75a9da..f6ffcce2a12c`).
Prior verdict: `refs/heads/probe/pre-simplify-p08-9e7ba119-local`.
Return ref: `refs/heads/probe/pre-simplify-p08-f6ffcce2-local` (override any generic fixer return ref; orphan commit containing `verdict.md` and `ev/HEAD.txt`).

Check out a FULL detached checkout (`--no-tags`, never shallow) at `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`.
Confirm `git ls-remote origin refs/heads/handoff/r12-simplify-p08` is still `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` right before pushing.

## Prior local verification summary (macOS arm64, Python 3.14.7, numpy 2.5.5, scipy 1.18.1)

- `f6ffcce2a12c` is byte-identical to dead-seat snapshot `592ccc9ee99` on `custom_components/`, `dev/`, and test logic (diff touches only `tests/golden/claimed_drift.txt` and `tests/structure_budgets.json`, zero budget raises).
- `follow120` unlearned (21/21 cells, `n=4` draws): ALL `OK` (`d <= max(base_spread, head_spread)`).
- `follow30` `floors_winter_cold` (`n=4`): `loss=1.05` `Δ=-0.001` (sp `0.274`), `loss=1.1` `Δ=-0.041` (sp `0.627`).
- `learn120` (`loss=1.1`, `n=4`): `floors_winter_cold` `Δ=+0.239` (sp `1.519`, 2/4 worse); `g2_direct_typ_cold` `Δ=+0.242` (sp `3.893`, **2/4 worse** — clears `cloud-2`'s `4/4 worse` concern); `floors_winter_cold_hot` `Δ=+1.244` (sp `1611.261`, 3/4 worse, `dmhw=+0.0`).
- `d12` matrix (53 rows seed 0: 36 identical, 17 moved, 0 fail diffs; 5 notable rows at `n=8` all `OK`: `d12_08 -0.1049`, `d12_09 -0.0096`, `d12c_12 -0.6158`, `d12c_13 -1.2553`, `d12c_14 -26.7653`).
- `features_dhw` 135/135, `features_model` 683/683, `backtest` 25/25, `structure.py` passed zero raises; `features_plan` 589/590 and `optimality` 113/116 had only macOS-inherited failures identical on `ca2af75a9da` (Linux `cloud-2` reported 590/590 and 116/116).

## Verify independently on Linux

1. Run:
   - `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (expect 590/590 on Linux)
   - `PYTHONPATH=tests/hastub python3 tests/optimality.py` (expect 116/116 on Linux)
   - `python3 tests/structure.py`
   - `python3 tests/mutation_table.py --base ca2af75a9da --max 0`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only ca2af75a9da`
2. Independently audit the production diff `ca2af75a9da..f6ffcce2a12c`, verify the 8/8 mutation kills cited in `396ee9bf59:BODY.md`, spot-check `dev/audit/harnesses/r12_simplify_p08.py` on Linux (especially `learn120` `g2_direct_typ_cold` `loss=1.1` and `follow30` `floors_winter_cold`), and judge whether any prior `setup-worse` / `class-open` block remains.
3. Run `python3 -I tools/audit/seat/ref_privacy.py` on commits + `396ee9bf59:BODY.md`, and confirm `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched vs `ca2af75a9da`.

## Output requirements

- Orphan commit pushed to `refs/heads/probe/pre-simplify-p08-f6ffcce2-local` containing:
  - `ev/HEAD.txt` holding exact `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (no case-colliding `ev/` files).
  - `verdict.md` whose line 1 is exact:
    `Fix review: merge f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`
    or:
    `Fix review: blocked f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d <reason>`
- Every finding item (notes included) MUST carry `Carry: <group>`, `Carry: #<issue>`, or `Carry: dismissed: <2+ words>` (`Carry: none` refused).
