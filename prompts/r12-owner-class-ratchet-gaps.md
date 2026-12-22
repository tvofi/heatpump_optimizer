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
HPO_SEAT_KEY: role=fixer group=r12-owner-class-ratchet-gaps model=pro
- Role/Topic: `fixer` / `r12-owner-class-ratchet-gaps`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-class-ratchet-gaps`, `refs/heads/handoff-body/r12-owner-class-ratchet-gaps`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` before editing.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to `refs/heads/handoff/r12-owner-class-ratchet-gaps` and PR body to `refs/heads/handoff-body/r12-owner-class-ratchet-gaps` (`tools/audit/seat/body_push.sh`).

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-class-ratchet-gaps model=pro
- Role/Topic: `fixer` / `r12-owner-class-ratchet-gaps`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-class-ratchet-gaps`, `refs/heads/handoff-body/r12-owner-class-ratchet-gaps`

---

# Task: Implement Option B Part 1 — Close `class_ratchet.py` T1 Blind Spots & `void` Enumerators (`R12-OWNER-CLASS-RATCHET-GAPS`)

Start from current `origin/main` (which already ships `R11-CLASS-RATCHET`: `tests/class_ratchet.py`, `dev/audit/config/class_ratchet.json`, and `tools/audit/classes/*.py`).

## Scope & Hard Constraints
- Keep ALL changes inside `tools/audit/classes/`, `dev/audit/config/class_ratchet.json`, `dev/audit/config/bugclasses.json`, and existing test scripts (do **NOT** add any new standalone `tests/*.py` file — **0 new `tests/ci_budgets.json` script-run slots**!).
- Do **NOT** edit `tools/pr/prepr.sh`, `tools/pr/ci_predict.py`, `tools/audit/seat/review_packet.py`, `tools/audit/seat/bus.sh`, or `dev/governance/roles/*.md` (owned by sibling Option B / active PR groups).
- Do **NOT** touch `N-comment-style` (must remain excluded from PR blocking until `N-instrument-locator` is resolved).
- Do **NOT** touch `custom_components/` production code unless a tiny existing defect strictly blocks a clean `--null` control; prefer recording existing residual seams accurately at their current tree count in `dev/audit/config/class_ratchet.json` (one-sided ratchet: never grow above `count`).

## Exact Requirements
1. **Extend `tools/audit/classes/p1_nonfinite_input.py`** to cover documented R12 blind spots:
   - `bool` coerced as numeric float/int (e.g., `isinstance(x, (int, float))` without `not isinstance(x, bool)` on external/store input boundaries),
   - unguarded `OverflowError` on timestamp/float parsing/conversion,
   - malformed JSON envelope decoding lacking error guard,
   - `state.attributes` numeric plausibility reads (closing the S6 blind spot).
   Verify `--null` prints `0` and `--perturb` moves count by `+1` per new detector arm, and update `count` in `class_ratchet.json` to the exact measured baseline at `origin/main`.
2. **Promote `N-unreleased-hold` out of `void`:**
   - Implement a working `tools/audit/classes/n_unreleased_hold.py` enumerating actuator write/hold/refusal sites and verifying each names/wires a release path without needing manual intervention (must catch missing cycle exit paths such as the `off_restore.async_cycle` pattern).
   - Confirm `--null` prints `0` and `--perturb` moves count by `+1`, then move `N-unreleased-hold` from `void` into `classes` in `dev/audit/config/class_ratchet.json` with its measured baseline `count`.
3. **Close `P7` `<`/`>=` same-zone autumn-fold comparison blind spot:**
   - Implement `tools/audit/classes/p7_dst_compare.py` (or extend `tests/dst_checks.py` + register in `class_ratchet.json`) catching unguarded `<`, `<=`, `>`, `>=` comparisons between same-zone wall-clock datetimes inside autumn DST fold ambiguity.
   - Confirm `--null` prints `0` and `--perturb` moves count by `+1`; register in `class_ratchet.json` with measured baseline `count`.
4. **Add `N-registry-leak`:**
   - Implement `tools/audit/classes/n_registry_leak.py` pairing module-level dict/set/list registrations keyed by coordinator/hass/entry IDs with cleanup/pop on unload (`_release_registrations` / `async_unload_entry`).
   - Confirm `--null` prints `0` and `--perturb` moves count by `+1`; register in `class_ratchet.json` with measured baseline `count`.
5. **Update `dev/audit/config/bugclasses.json` statuses** (`barriered` / `barrier` / `detector` fields) accurately for any promoted/extended classes, leaving counts truthful.

## Verification & Deliverable
- Run `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` and `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test` (confirm all null and perturb controls pass!).
- Run `mutant_run.py --probe`, `python3 tools/audit/archscore/gate.py`, `python3 tests/structure.py`, `tools/pr/ci_predict.py --apply-inert` (if `tests/closures.json` needs inert classification), and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`.
- Push code to `refs/heads/handoff/r12-owner-class-ratchet-gaps` and PR body (`BODY.md` matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-owner-class-ratchet-gaps` via `tools/audit/seat/body_push.sh`.
