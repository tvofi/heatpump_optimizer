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
HPO_SEAT_KEY: role=fixer group=r12-one-engine-p3 model=pro
- Role/Topic: `fixer` / `r12-one-engine-p3`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `01808f99c11c70da77e351c45655c6682aff1b68`
- Expected return ref(s): `refs/heads/handoff/r12-one-engine-p3`, `refs/heads/handoff-body/r12-one-engine-p3`

---

# Fixer (Round 2): `R12-ONE-ENGINE-P3` (resume from `01808f99c11c70da77e351c45655c6682aff1b68`)

Role: `fixer` (`dev/governance/roles/fixer.md`).
Resume directly from: `refs/heads/handoff/r12-one-engine-p3` at `01808f99c11c70da77e351c45655c6682aff1b68` (stacked on `97df6db202d8407eccdf1c917e0003940bc45a38` `handoff-wip/r12-one-engine-p2`).
Design: `refs/heads/design/r12-one-engine` (`819eae91ebd7e64665214dadadceda30e9bc6f6d`, approved `5de7b8d89d`, section 4 part 3: drop direct-slab curve branch in `valve_flow_set` and `flow_target_for_indoor`).
Return refs:
- Code ref (only if a failure needs repair): `refs/heads/handoff/r12-one-engine-p3`
- Body ref: `refs/heads/handoff-body/r12-one-engine-p3` (published via `tools/audit/seat/body_push.sh`)

Previous attempt on `cloud-7` pushed code/test/harness commit `01808f99c11c70da77e351c45655c6682aff1b68` (including `dev/audit/harnesses/r12_direct_slab_curve.py`), then timed out under VM load 135-141 before completing measurements and `body_push.sh`.

**Do NOT rewrite code unless a check or measurement fails.** Complete only the remaining work:
1. Fetch with `--no-tags` (`git fetch --no-tags --unshallow origin` if needed for history). Check out `01808f99c11c70da77e351c45655c6682aff1b68` (also check if `handoff-wip/r12-one-engine-p2` or `handoff/r12-one-engine-p2` moved past `97df6db202d8` and merge if new).
2. Run `dev/audit/harnesses/r12_direct_slab_curve.py` covering the D12 combination matrix and the 25 Dec one-number independent-plant rule (settled start + read proof; verify only `valve_upper_direct_slab` moves with no setup worse beyond null noise, and null rows equal to the bit).
3. Run scoped checks:
   - `python3 tests/structure.py`
   - `tests/typing_ruler.py` (with mypy)
   - `python3 tests/class_ratchet.py`
   - `python3 tools/audit/check_scopes.py --repo .`
   - `python3 tests/mutation_table.py --base 97df6db202d8407eccdf1c917e0003940bc45a38 --max 0`
   - `python3 tools/audit/archscore/score.py --diff`
   - `PYTHONPATH=tests/hastub python3 tests/features_model.py`
   - `PYTHONPATH=tests/hastub python3 tests/features.py`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`
4. Confirm zero budget raises without stopping and saying so. Fix any real failure found, re-run affected checks, and push updated code to `refs/heads/handoff/r12-one-engine-p3`.
5. Write clean `BODY.md` (no home paths, no local usernames, no tool footers; include D12 matrix, one-number plant comparison, every rule/constant dropped or added with reason, archscore before/after, and `ref_privacy.py` check), then run:
   `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 && bash tools/audit/seat/body_push.sh`
   targeting `refs/heads/handoff-body/r12-one-engine-p3`. Confirm via `git ls-remote origin refs/heads/handoff/r12-one-engine-p3 refs/heads/handoff-body/r12-one-engine-p3` before stopping.
