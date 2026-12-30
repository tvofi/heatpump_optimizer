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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-joined model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-joined`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-joined`

---

Assemble Round 12 **M2 (`handoff/r12-m2-joined`)** cleanly on top of M1 final (`e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`, `refs/heads/handoff/r12-m1-final`) on clean Linux cloud hardware!

## Hard Constraints (NEVER violate)
- **Base commit**: `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (`origin/handoff/r12-m1-final`).
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>` on every commit.
- **ZERO diff to**: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` (relative to `e6494df9f1` — unless a branch intentionally carries a card claim in `card_claimed_drift.txt`, which `late-repairs` does).
- **`tests/closures.json`** MUST stay `indent=1` (`tests/closure.py canonical` `rc=0`).
- **ZERO budget raises**: run `python3 tests/structure.py --record` ONCE at the end if downward improvements exist, and verify `python3 tools/policy/budget_raise_gate.py --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --head HEAD --pr 0` exits `rc=0`.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-joined`** (do NOT push `handoff-body/*`, `handoff/r12-m2-joined`, `probe/*`, `review/*`, or PR branches — the local orchestrator verifies and promotes via `hpo-author`!).

## Exact 7 Branches to Join onto `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
Fetch `--no-tags` all 8 refs first:
- Base: `origin/handoff/r12-m1-final` (`e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`, ancestor `897ad68493c99734f24491af63b52992f74ad281`, ancestor `a5b4956115a9a399e00bf0a157b2f22779569653`)
1. `origin/handoff-wip/r12-late-repairs`: cherry-pick `a5b4956115a9a399e00bf0a157b2f22779569653..bbd66bd9675b9982eb05519ed6522e5ada93054a` (2 commits: `fe8fa4f60f`, `bbd66bd967`).
2. `origin/handoff-wip/r12-safety-s0`: cherry-pick `a5b4956115a9a399e00bf0a157b2f22779569653..d7fe903fc087d162dc9927d5af9984a2512a72cc` (2 commits: `65093fe1b9`, `d7fe903fc0`).
3. `origin/handoff-wip/r12-late-4997-5003`: cherry-pick `a5b4956115a9a399e00bf0a157b2f22779569653..67cbe0089b8c8b3ce06c8618f4f0cd8a09516c3b` (1 commit). **IMPORTANT**: `897ad68493` already landed the Finding 1a `tests/features_model.py` fix (`4eae334cd2`), so omit any redundant `tests/features_model.py` Finding 1a hunk if it conflicts, while keeping 100% of `store_schema.py` + `thermal_learning.py` `buffer_tank_volume_anchor` + its tests & ledger pins!
4. `origin/handoff-wip/r12-late-two-notices`: cherry-pick `a5b4956115a9a399e00bf0a157b2f22779569653..81813615de6b80a23963072ba5a5fc7f88b586ec` (1 commit — keeps `0` diff to `strings.json`/`translations/*` from this commit, adds `_r12_check_raised_issues_translated` CLASS pin in `tests/entities.py`).
5. `origin/handoff-wip/r12-late-m1-delta-2finds`: cherry-pick `897ad68493c99734f24491af63b52992f74ad281..c9b7b894c8507a8f5b237b7fa08b732602aff390` (1 commit — `emitter_learning` frost-hold/unavailable-buffer `_store_admitted` + `dhw_charges.py` `time.sleep(0)` removed).
6. `origin/handoff-wip/r12-late-coverage-deadline`: cherry-pick `897ad68493c99734f24491af63b52992f74ad281..2591293451660443f01bedb2ba83445214e56ab0` (1 commit — all 3 timeout bumps: `tests/coverage --base 60->80`, `tests/closures 150->210`, `governance/instrument-self-tests PR 45->75`).
7. `origin/handoff/r12-l1-partb`: cherry-pick `a5b4956115a9a399e00bf0a157b2f22779569653..6714408ab1130e389cd39c3db30268efe2f6d3bf` (1 commit — `L1` Part B without direct-slab disinfection: `closeout.py`, texts, Finding 6 fix, `D6/claims.py` C35/C36).

Resolve any merge conflicts cleanly (likely small adjacent hunks in `tests/entities.py`, `tests/guard_pins.py`, `tests/doc_claims.py`, `tests/structure_budgets.json`, or `tests/mutation_ledger/killed_by/*`) — preserving BOTH sides of every change! Never drop any fix, test, or ledger entry.

## Final Hygiene & Verification at Joined HEAD
1. Run `python3 tests/structure.py`; if it exits `rc=2` (downward improvement only), run `python3 tests/structure.py --record` ONCE and commit that recording (reason in commit msg), then confirm `python3 tests/structure.py` exits `rc=0` AND `python3 tools/policy/budget_raise_gate.py --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --head HEAD --pr 0` exits `rc=0`.
2. Run `python3 tests/mutation_table.py --scope changed --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --max 0` (pin any killed changed-line mutants if needed so `--max 0` exits `rc=0` with 0 added unpinned and 0 stale!).
3. Run EVERY ONE of these scripts WHOLE (unpiped) and record exact `rc` + verbatim last line:
   - `python3 tests/structure.py`
   - `python3 tools/policy/budget_raise_gate.py --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --head HEAD --pr 0`
   - `python3 tests/mutation_table.py --scope changed --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --max 0`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
   - `python3 dev/audit/harnesses/features_freeze.py --check`
   - `python3 tests/env_drift.py --claims-only e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
   - `python3 tests/guard_pins.py`
   - `python3 tests/doc_claims.py`
   - `python3 tests/debug_collect.py`
   - `python3 tests/setup_check.py`
   - `python3 tests/wood_advisor.py`
   - `python3 tests/host_probe.py --self-test`
   - `python3 tools/ci/shards.py --self-test`
   - `python3 tools/audit/seat/closeout.py --self-test`
   - `python3 tests/features_inputs.py`
   - `python3 tests/features_actuation.py`
   - `python3 tests/features_surface.py`
   - `python3 tests/finite_boundary.py`
   - `node tests/card.mjs` and `node tests/card_drift.mjs e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
   - `python3 tests/entities.py` (**WHOLE!** Fix any join-induced failure cleanly before pushing; report exact unpiped `rc` + last line and any failure verbatim!)
4. Note explicitly in the final commit message & status note every script run (`rc` + verbatim last line) AND every script NOT run (e.g., `tests/run.sh` WHOLE, `tests/stress.py`, `tests/env_drift.py --all`, `tests/features.py` — Claude Code's 28 cloud seats will run `tests/run.sh` WHOLE on the joined SHA!).
5. Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-joined` and stop cleanly.
