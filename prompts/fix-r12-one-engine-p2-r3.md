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
HPO_SEAT_KEY: role=fixer group=r12-one-engine-p2 model=pro
- Role/Topic: `fixer` / `r12-one-engine-p2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-one-engine-p2`, `refs/heads/handoff-body/r12-one-engine-p2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md`.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-one-engine-p2-r3 model=pro
- Role/Topic: `fixer` / `fix-r12-one-engine-p2-r3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-one-engine-p2`, `refs/heads/handoff-body/r12-one-engine-p2`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Owner ruling 2026-12-23: always run `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. Before pushing run `ref_privacy.py guard`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `fix-r12-one-engine-p2-r3`.

---

# fix-r12-one-engine-p2-r3

Resume and complete critical-path **`R12-ONE-ENGINE-P2`** (part 2 of `refs/heads/design/r12-one-engine` `819eae91ebd7`, approved `5de7b8d89d`, section 4 part 2: the exact step removing `s_inv`, `alpha`, `beta`, and `k_slab_eff`).

## CRITICAL START REF (DO NOT CHECK OUT `c95382882169`)

- Start directly from **`a984e5ce4effd05fec4078671b4a48d9cd87784c`** (`origin/handoff-wip/r12-one-engine-p2-r2~1`).
  - It stacks cleanly on approved `R12-ONE-ENGINE-P1` (`1ddb1da33f2b6f308417bd1cb553607bc7cea85b`, verdict `e14e7f19e30c`) and carries the 5-file code + harness work (`custom_components/heatpump_optimizer/zone_physics.py`, `dev/audit/harnesses/r12_exact_zone_step.py`, `tests/closures.json`, `tests/features_surface.py`, deleted `step_air_slab.RETURN_DEL.4ce48fa8.json`).
- **NEVER check out `c9538288216936a54394cfcae847166b0f023faa` (`handoff-wip/r12-one-engine-p2-r2` tip)** — that commit is a WIP raw-rows snapshot commit that deleted the repository tree!
- Merge approved repaired `R12-SIMPLIFY-P08` head **`f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`** (`refs/heads/handoff/r12-simplify-p08`, verdict `9dbecb3c15edb`: `Fix review: merge`) cleanly into `a984e5ce4effd05fec4078671b4a48d9cd87784c`. (`git merge-tree --write-tree f6ffcce2a12c a984e5ce4eff` is already confirmed `CLEAN`.) Record the exact merged P08+P1 base commit SHA as `<merged-base>` for diffs and checks below.
- Do **NOT** rebase, do **NOT** open a PR, and do **NOT** touch `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, or `RELEASE_NOTES.md`.

## Acceptance Criteria & Runtime Guardrail

- One and two zones must be **equal to the bit** (`null`) against the merged P08+P1 base.
- Stored zone groups move; no supported setup may be worse beyond paired null noise under the 25 Dec single-number independent-plant rule (settled starts + settings read proof + D12 combination matrix).
- Comments and text changed by the diff are updated in the same commit (`ADR-R12-049`).
- No new special-case gate, threshold, or branch for one test row.
- **RUNTIME GUARDRAIL (do NOT repeat `r2`'s timeout)**: Do **NOT** launch a 12-hour 17,280-solve sweep! Run:
  1. Full D12 single-day matrix + paired null check (`1` and `2` zones equal to the bit).
  2. Bounded multi-seed followed-day rows for moved stored-group setups using available cores, sized to finish within **~30–45 minutes** wall clock.
  3. If more followed-day draws are needed for statistical certainty after the bounded slice finishes, **push the completed code + bounded measurements + `BODY.md` first**, and list the exact remaining shard commands/parameters in `BODY.md` so nothing times out unpushed.

## Exact Required Verification (against `<merged-base>` containing `f6ffcce2a12c` + `1ddb1da33f2b`)

- `python3 tests/structure.py` (zero budget raises)
- `python3 tests/mutation_table.py --base <merged-base> --max 0`
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only <merged-base>`
- `python3 tests/class_ratchet.py`
- `python3 tools/audit/archscore/score.py --diff`
- Mutation proof for every production edit in `zone_physics.py` (and any other edited production file) against the relevant tests/harness, plus null control.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-one-engine-p2 --commits <merged-base>..HEAD --over <merged-base>` (exit `0`).

## Publish & Finish

1. Push code fast-forward/cleanly to `refs/heads/handoff/r12-one-engine-p2`.
2. Write clean `BODY.md` (no local host paths, no usernames, no tool footers; include D12 matrix, one-number plant results, bit-equal null proof for 1 & 2 zones, mutation proof, archscore diff, check outputs, and any remaining follow-up followed-day shard spec) and publish to `refs/heads/handoff-body/r12-one-engine-p2` via `tools/audit/seat/body_push.sh` (`export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`).
3. Confirm both refs via `git ls-remote origin refs/heads/handoff/r12-one-engine-p2 refs/heads/handoff-body/r12-one-engine-p2`.
4. Post comms `DONE` with both 40-char SHAs, summary of bounded measurements and check exits, run `bash $HOME/seat_comms.sh done finished`, and end cleanly.

Comms topic `fix-r12-one-engine-p2-r3`
