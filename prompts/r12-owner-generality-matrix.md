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
HPO_SEAT_KEY: role=fixer group=r12-owner-generality-matrix model=pro
- Role/Topic: `fixer` / `r12-owner-generality-matrix`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-generality-matrix`, `refs/heads/handoff-body/r12-owner-generality-matrix`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-generality-matrix model=pro
- Role/Topic: `fixer` / `r12-owner-generality-matrix`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-generality-matrix`, `refs/heads/handoff-body/r12-owner-generality-matrix`

---

# `R12-OWNER-GENERALITY-MATRIX` (`B3.1`)

Build a deterministic pairwise (all-pairs) covering-array runner to lift `0018` `generality` coverage from ~0.01% (3 / 27,719) toward >95% pairwise, starting from latest `origin/main` (`git fetch origin --no-tags main`).

## Requirements
1. Read `dev/governance/decisions/0018-objective-function.md` (generality term), `tools/audit/seat/enumerate.py` (how levels/pairs are enumerated), `tests/config_flow_steps.py`, and `tests/closure.py`.
2. Add `tests/generality_matrix.py`:
   - Deterministically generates a minimal-covering all-pairs test matrix covering every level (236 levels / all options/config schema axes discovered from the tree — derive counts dynamically, never hardcode) and pairwise tuples using pure Python (no unpinned external deps).
   - Executes each generated config vector against the integration's config-flow / schema validation and optimizer/plan smoke boundary, asserting acceptance (or documented expected refusal), finite outputs, valid unit scaling, and zero unhandled exceptions.
   - Emits a compact machine-readable witness ledger (`--emit-ledger <path>`) keyed by axis/level pairs so `0018`'s generality evaluator can credit covered pairs deterministically.
   - Includes a `--self-test` mode and a null control proving an intentionally invalid config combination is caught/refused.
3. Classify `tests/generality_matrix.py` in `tests/closure.py` (or `INERT` / scoped entry as appropriate) so `tests/entities.py` does NOT fail with unclassified tracked file; keep runtime fast (`<30s` default subset or `--all` flag for full matrix).
4. Record any newly discovered genuine product bugs in `## Forward-carry` (do NOT mix broad production bugfixes into this test-harness PR).

## Constraints
- Do NOT edit `.github/workflows/*`, `tests/entities.py` (unless strictly required for registration — prefer `tests/closure.py`!), Option B files (`tools/audit/classes/`, `review_packet.py`, `ci_predict.py`, `bus.sh`, `loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Run mutation proof on the covering-array generator and assertion checks, plus `GATE_SCOPE=auto`.
- Push code to `refs/heads/handoff/r12-owner-generality-matrix` and `BODY.md` to `refs/heads/handoff-body/r12-owner-generality-matrix`.
