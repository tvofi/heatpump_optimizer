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
HPO_SEAT_KEY: role=fixer group=r12-owner-combi-layered model=pro
- Role/Topic: `fixer` / `r12-owner-combi-layered`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-combi-layered`, `refs/heads/handoff-body/r12-owner-combi-layered`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-combi-layered-r2 model=pro
- Role/Topic: `fixer` / `fix-r12-owner-combi-layered-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-combi-layered`, `refs/heads/handoff-body/r12-owner-combi-layered`

---

## Antigravity Cloud Migration Header
- Push code to `refs/heads/handoff/r12-owner-combi-layered` and `BODY.md` to `refs/heads/handoff-body/r12-owner-combi-layered` (or `refs/heads/handoff-wip/r12-owner-combi-layered-body` if `body_push` refuses).

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-combi-layered-r2

Decision: build `R12-OWNER-COMBI-LAYERED` (two ordinary tanks for one combi store, `buffer_charged` lower-zone heat path, migration & repair notice) from the approved design `dad7d929`.

You are the fixer of `tvofi/heatpump_optimizer` under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md`, and `dev/governance/rules/`. Call the owner `tvofi`. Post your comms INIT line first, and post brief progress heartbeats / WIP checkpoints after each major milestone (design read, migration+model commit, test run, 194-install gate) so the run never goes silent.

Start from current **`origin/main`** (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`, post-`#4944` Tools Batch 1). (Re-dispatch of stalled `cloud-2` attempt that pushed only `INIT`.) First fetch and read BOTH in full:
- Approved design: `git fetch -q origin refs/heads/design/r12-owner-combi-layered:refs/remotes/origin/design/r12-owner-combi-layered && git show origin/design/r12-owner-combi-layered:design.md` (`dad7d929e6fbe8794882e03f4d0ed72e1da1b932`)
- Design verdict: `git fetch -q origin refs/heads/design-verdict/r12-owner-combi-layered:refs/remotes/origin/design-verdict/r12-owner-combi-layered && git show origin/design-verdict/r12-owner-combi-layered:verdict.md` (`ce4fcc18`)

## Binding rulings (quote verbatim in `BODY.md`)

1. **Owner ruling (2026-12-26 15:53 local, Option 1B — default for existing `unasked` combi stores):**
   Existing active combi stores migrate with `combi_store = "unasked"` and **are planned as `layered` (share `0`)** until the user answers the repair notice (NOT `uniform` `0.7`). New setups preselect `layered`. The repair notice still asks existing owners to choose `layered` (`0`) vs `uniform` / mixed (`0.7`) vs `tank_in_tank` (`0`).
2. **Owner ruling (2026-12-26 15:53 local, Option 2A — clean general model, residuals accepted):**
   Build the clean, general two-tank model with **no per-setup special-case off switches**. The 4 small residual cells noted in `ce4fcc18` (`direct slab, cold week, mixed` `+0.14–0.16 kWh`; `wood tank, mixed` `+0.02–0.08 kWh`; `one pipe pair, family taps` `+10.0` cost vs `4.2` null spread while `unasked`; `tank_in_tank, stirred` at 2 h `+0.12 kWh`) are accepted.
3. **Owner ruling (2026-12-26 15:53 local, Decision 3):**
   `tank_in_tank` stays at **share `0`** until real tank-in-tank sensor readings exist.
4. **Orchestrator ruling (`ce4fcc18`, pre-merge gate):**
   The pre-merge gate (design section 6, all 194 active installs settled at 30 min and 2 h, each type with its own effectiveness) MUST also report the owner's 25 Dec single number per row (bill plus product-weighted comfort terms, end heat priced by what it costs to make again) and measure null-noise spreads on both plants and both intervals.
   Also address minor notes **F2** and **F3** from `ce4fcc18` (refusal attribution and mean temperature).

## Additional scope & coordination notes

- **No-combi null control**: installs without a combi store MUST be byte-identical to `origin/main` (`60032bc8ebd4`). The two zone volumes sum to the store plus potable litres. Migration (`store_as_two_tanks`) is idempotent (run twice changes nothing).
- **`combi_store` coordination with `R12-OWNER-ASSISTANT-GUIDE` 1a**: check if `setup_history.py` / `one_tank` is already on `origin/main` — if present, switch it to read `combi_store` with its migration test; otherwise record a `Carry: R12-OWNER-ASSISTANT-GUIDE` note in `BODY.md`.
- **Translations**: add the repair notice and config-flow strings in `strings.json` and all 6 language files (`da`, `de`, `en`, `fi`, `nb`, `sv`).
- **Preheating**: do NOT plan preheating in a layered store as a default (settled in `design.md` §1).
- Do NOT touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or raise `tests/structure_budgets.json`.
- Follow `fixer.md`: failing test first, mutation proof (`tools/audit/seat/mutant_run.py`), null control, architecture score before/after (`tools/audit/archscore/`), and `python3 -I tools/audit/seat/ref_privacy.py` before pushing.

Push code to `refs/heads/handoff/r12-owner-combi-layered` and `BODY.md` (with `## Head` matching the pushed commit SHA, `## Mutation proof`, `## Null control`, `## Figures`, and the 194-install pre-merge gate table) to `refs/heads/handoff-body/r12-owner-combi-layered` (or `refs/heads/handoff-wip/r12-owner-combi-layered-body` if `body_push` refuses).

LAST STEP (binding): after your return refs are pushed and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.

Comms topic `fix-r12-owner-combi-layered-r2`
