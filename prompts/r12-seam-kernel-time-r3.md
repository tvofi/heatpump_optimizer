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
HPO_SEAT_KEY: role=fixer group=r12-seam-kernel-time-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-kernel-time-r3`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4808`
- Target base/head SHA: `63d094e35e89b26de498b77bd787c35f2e4a1e0b`
- Expected return ref(s): `refs/heads/handoff/r12-seam-kernel-time-r3`, `refs/heads/handoff-body/r12-seam-kernel-time-r3`

---

# Task: Fix PR #4808 Round 3 (`R12-SEAM-kernel-time`, `fix/r12-seam-kernel-time`)

Base your work on `origin/fix/r12-seam-kernel-time` at `63d094e35e89b26de498b77bd787c35f2e4a1e0b` (merge `origin/main` first if needed so your branch is clean against current `origin/main`).
Push your return to:
- `refs/heads/handoff/r12-seam-kernel-time-r3` (commit)
- `refs/heads/handoff-body/r12-seam-kernel-time-r3` (containing `BODY.md`)

Note: Round 2 (`63d094e35e`) already resolved ALL 5 Round-1 `class-open` DST findings (`159/159` `tests/dst_checks.py` passed, 11/15 mutation proofs + 2 direct ZoneInfo fold proofs), plus `tests/structure.py`, `tests/env_drift.py --claims-only` (merge-base), and `ref_privacy.py`. Do NOT regress any of those.

## Exact 2 blocking findings from Round 2 verdict (4 `tests/features.py` checks)

1. **`custom_components/heatpump_optimizer/coordinator.py:464` (`_stored_isoformat`):**
   - Changed from `datetime.fromisoformat(raw)` to `stored_instant(raw)` (default `naive_zone=timezone.utc`). Naive ISO strings now return UTC-aware datetimes instead of naive datetimes.
   - Breaks 3 checks in `tests/features.py` (`L53082`, `L53172`, `L53198`):
     - `a well-formed thermal-learning payload loads every key (null control)`
     - `a non-numeric snow accumulation is reset to zero, not left standing`
     - `an unparseable accumulator clock is cleared, not left standing`
   - Pass `naive_zone=None` to `stored_instant(raw, naive_zone=None)` (preserving naive datetimes) so all 3 checks pass without changing load semantics.

2. **`custom_components/heatpump_optimizer/drift.py:153` (`stored_instant`) via `custom_components/heatpump_optimizer/manual_plan.py:86` (`_coerce_awareness`):**
   - `result = when if when.tzinfo is not None else when.replace(tzinfo=naive_zone)` calls `when.replace(tzinfo=None)` when both are `None`, allocating a new `datetime` object in CPython.
   - Breaks `tests/features.py:60963` (`a slot's awareness is matched to the reference before anything compares them`), asserting `is` identity on naive-into-naive.
   - Fix: `when if when.tzinfo is not None or naive_zone is None else when.replace(tzinfo=naive_zone)`.

## Also check if quick
- Keep an eye on `tests / replay` (`synthetic-dhw-only.json: cycle_cost` cpu_ratio `2.3658` vs budget `2.206` in prior run): check if `plan_step.covering_index` allocates `[utc_instant(s) for s in starts]` unnecessarily per call; avoid redundant allocations if trivial.
- Do NOT touch `tests/card_drift.mjs` (unrelated pre-existing `maxBuffer` bug).
- Do NOT touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
- No host-absolute paths (e.g. home directory prefixes), no opinions, no `Co-Authored-By`.
- Leave all 8 required PR template headings in `BODY.md`: `## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`.

## Verification before handoff
1. `PYTHONPATH=tests/hastub python3 tests/features.py` (all 4 failing checks pass)
2. `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` (`ALL 159 DST / QUARTER-GRID CHECKS PASSED`)
3. `python3 tests/structure.py`
4. `python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`
5. `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`
6. Targeted mutation proofs for both fixes (`coordinator.py:464` and `drift.py:153`).
