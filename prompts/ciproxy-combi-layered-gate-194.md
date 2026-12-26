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
HPO_SEAT_KEY: role=fixer group=combi-layered-gate-194 model=flash
- Role/Topic: `fixer` / `combi-layered-gate-194`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/combi-layered-gate-194`, `refs/heads/handoff-body/combi-layered-gate-194`

---

## HPO Cloud Seat Dispatch: CIPROXY
You are an autonomous measurement seat on tvofi/heatpump_optimizer. Never modify production branches or open any pull request.
- Always fetch with `--no-tags`.
- Never emit local host workstation, home, or temp directory paths in commits, `RESULT.md`, or logs.
- Push ONLY your assigned return ref (`refs/heads/ciproxy/combi-layered-gate-194`) and stop cleanly.

--- SEAT ---
HPO_SEAT_KEY: role=ciproxy group=ciproxy-combi-layered-gate-194 model=flash
- Role/Topic: `ciproxy` / `ciproxy-combi-layered-gate-194`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/ciproxy/combi-layered-gate-194`

---

Never send push notifications. No tool footer, trailer or session link in any commit or result. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, run `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `ciproxy-combi-layered-gate-194`.

---

# ciproxy-combi-layered-gate-194

Run the `R12-OWNER-COMBI-LAYERED` pre-merge gate (design section 6 of `dad7d929` and verdict `ce4fcc18` ruling 4) comparing `d8f38327b87267b91f14ac81d5583ce166e986e0` (`main`) against `c86794fcd91d83cc76ff5f66b7d6b6427775bede` (`head`, `refs/heads/handoff/r12-owner-combi-layered`).

## Binding Acceptance Context

- **Option 1B**: `unasked` migrates and plans as `layered` (share `0`) until user answers; new setups preselect `layered`.
- **Option 2A**: clean general two-tank model, no per-setup special-case off switches. The 4 small accepted residual cells from `ce4fcc18` are:
  1. `direct slab, cold week, mixed` (`+0.14–0.16 kWh`)
  2. `wood tank, mixed` (`+0.02–0.08 kWh`)
  3. `one pipe pair, family taps` (`+10.0` cost vs `4.2` null spread while `unasked`)
  4. `tank_in_tank, stirred` at `2 h` (`+0.12 kWh`)
- **Decision 3**: `tank_in_tank` stays at share `0`.
- **Pre-merge gate rule (`ce4fcc18`)**: settled starts at `30 min` and `2 h` across the active combi installs (194) and second plant, each type with its own effectiveness, reporting the owner's 25 Dec single number per row (bill + product-weighted comfort terms, end heat priced by what it costs to make again) and paired null-noise spreads on both plants and both intervals.

## Exact Steps & Runtime Guardrail

1. Fetch:
   - `d8f38327b87267b91f14ac81d5583ce166e986e0`
   - `c86794fcd91d83cc76ff5f66b7d6b6427775bede`
   - `refs/heads/design/r12-owner-combi-layered` (`dad7d929e6fbe8794882e03f4d0ed72e1da1b932`, read `design.md` section 6 and `proto/r4/` scripts: `layered.py`, `live.py`, `plant.py`, `plantjob.sh`, `second2.sh`, `table.py`, `houses.jsonl`, `settings.py`).
2. Prepare two clean trees (`main` at `d8f38327b872`, `head` at `c86794fcd91d`) and run with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` parallelized across 4 workers (using `xargs -P 4` or Python multiprocessing).
   - Run the second-plant comparison first (30 min & 2 h, `mixed`/`lay50` installs 363, 97, 119, `field`, `direct`, plus paired null-noise spreads).
   - Then run the settled 194-install matrix at `30 min` and `2 h` with 25 Dec single-number scoring and paired null-noise spreads.
3. **Runtime guardrail (~40 min wall clock)**: Do NOT stall unpushed. If the full 194-install × 2-interval sweep cannot finish inside ~40 min wall clock, stop starting new slices, assemble `RESULT.md` and tables from every completed slice (marking exact completed vs remaining row indices and the exact resume command/shard spec), and push cleanly so nothing is lost.
4. Build a clean orphan commit containing:
   - `RESULT.md` (`# ciproxy-combi-layered-gate-194`, `VERDICT: PASS` / `FAIL` / `PARTIAL`, exact SHAs, CPU/Python/NumPy info, second-plant table, 194-install summary table, null-noise spreads, flag any cell worse than main beyond null noise OUTSIDE the 4 accepted Option 2A residuals, and list exact remaining slice spec if `PARTIAL`).
   - Output JSONL/table artifacts (gzip if >25 MB).
5. Scan all committed files for any absolute workstation, home, or temp directory path and run `ref_privacy.py` before pushing.
6. Push ONLY to `refs/heads/ciproxy/combi-layered-gate-194`, verify via `git ls-remote origin refs/heads/ciproxy/combi-layered-gate-194`, post comms `DONE`, run `bash $HOME/seat_comms.sh done finished`, end cleanly.

Comms topic `ciproxy-combi-layered-gate-194`
