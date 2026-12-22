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
HPO_SEAT_KEY: role=fixer group=r12-owner-mutant-router model=pro
- Role/Topic: `fixer` / `r12-owner-mutant-router`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-mutant-router`, `refs/heads/handoff-body/r12-owner-mutant-router`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-mutant-router model=pro
- Role/Topic: `fixer` / `r12-owner-mutant-router`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-mutant-router`, `refs/heads/handoff-body/r12-owner-mutant-router`

---

# `R12-OWNER-MUTANT-ROUTER` (`B3.5`)

Close the orphan `survivors.txt` loop (`R11-RCA-CLASS-I1`) by adding a compact, self-tested mutant survivor router under `tools/audit/seat/`, starting from latest `origin/main` (`git fetch origin --no-tags main`).

## Requirements
1. Inspect `tools/audit/seat/survivor_list.py`, `tests/mutation_table.py`, `tests/mutation_ledger/`, `tools/audit/seat/INSTRUMENTS.md`, and `tools/audit/seat/selftest_wiring.py` to reuse existing parsing/formatting conventions cleanly.
2. Add `tools/audit/seat/mutant_router.py`:
   - Parses `survivors.txt` (and/or `mutation_table.py` survivor JSON/text output) plus an optional `--changed-files` list.
   - Groups surviving mutants by owning module, deduplicates equivalent/stale entries, ranks by severity/risk (guard/branch/boundary sites first), and emits prioritized **top-5 surviving mutants per module** as compact Markdown or JSON fixer briefs.
   - Includes `--self-test` proving: (a) empty/clean input yields 0 briefs, (b) multi-module input ranks top-5 per module accurately, (c) `--changed-files` filters cleanly to touched modules, and (d) malformed lines fail closed or emit explicit refusal/warning (no silent zero).
3. Add companion instrument doc `tools/audit/seat/instruments/mutant_router.py.md` and register in `tools/audit/seat/INSTRUMENTS.md` / `tests/closure.py` if required by `entities.py` / `selftest_wiring.py`.
4. Prove with `--self-test`, mutation proof (breaking ranking/filter/empty-refusal fails `--self-test`), `selftest_wiring.py`, and `GATE_SCOPE=auto`.

## Constraints
- Do NOT edit `.github/workflows/*`, Option B files (`tools/audit/classes/`, `review_packet.py`, `ci_predict.py`, `bus.sh`, `loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Push code to `refs/heads/handoff/r12-owner-mutant-router` and `BODY.md` to `refs/heads/handoff-body/r12-owner-mutant-router`.
