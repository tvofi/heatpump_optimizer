## HPO Cloud Seat Dispatch (fixer / r11-outside-cop-source-card-4282-repair)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `274c1e11d855904dd967f0f374c84718f06f205a`
- Expected return ref(s): `refs/heads/handoff/r11-outside-cop-source-card-4282-repair`, `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

CLOUD FIXER seat for PR #4282 of tvofi/heatpump_optimizer (`fix/r11-outside-cop-source-card`, head `274c1e11d855904dd967f0f374c84718f06f205a`). Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, PR body, or comment you produce.

Contract & Standing Rules:
- Read `CLAUDE.md` and `dev/governance/roles/fixer.md` from `origin/main` (`94b29e25578a916950e934e108498efac0b157bb`, `v10.4.6`) first. Mandate `#6893738184` (`scope: all`) is in force.
- Isolated Cloud clone: NEVER push to `main`, NEVER push directly to `fix/r11-outside-cop-source-card`, NEVER open a second PR, NEVER edit GitHub comments/approvals. Pass `--no-tags` on git fetches.
- Push ONLY your assigned return refs: `refs/heads/handoff/r11-outside-cop-source-card-4282-repair` and `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair` (plus optional `refs/heads/handoff-wip/r11-outside-cop-source-card-4282-repair` while working, deleted at handoff).
- Never emit local host home paths in commits or PR bodies.

Your Task (repair `#4282` at `274c1e11d855904dd967f0f374c84718f06f205a` + merge `origin/main` `v10.4.6`):
1. Fetch `origin/main` (`94b29e25578a916950e934e108498efac0b157bb`) and `origin/fix/r11-outside-cop-source-card` (`274c1e11d855904dd967f0f374c84718f06f205a`). Note a prior local handoff `c8c0edb0` failed push-order behind `274c1e11d855` — start strictly from `274c1e11d855904dd967f0f374c84718f06f205a`!
2. Merge `origin/main` (`v10.4.6`) into the branch via `bash tools/audit/seat/remerge_main.sh` (or `git merge origin/main`, keeping branch-only claims if `tests/golden/claimed_drift.txt` conflicts). Never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md` headings.
3. Read the PR #4282 body (`gh pr view 4282 --repo tvofi/heatpump_optimizer --json body --jq .body`) and run/verify the exact 4 owed CI failures observed on `49178360000` (`274c1e11d855`):
   - **Failure 1 (`tests / mutation`)**: `ADDED UNPINNED custom_components/heatpump_optimizer/sensor.py:1783 GUARD_OFF: if data.get("cop_refusal") == COP_REFUSED_LEARNING_OFF:` (482 unpinned vs 481 at base). Run `python3 tests/mutation_table.py --pin-killed --base origin/main` (if any mutant survives, add a killing test in `tests/features_surface.py` or record `survivor_triage` per `ci-autofix.md`).
   - **Failure 2 (`tests / fast (3.14, 1/4)` -> `tests/entities.py`)**: `STRAY [('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')]` in `no migrated module reads a key off a mapping outside a dispositioned site`. Read `CONF_COP_SCALE` through the dispositioned reader (or disposition the site as `tests/entities.py` requires).
   - **Failure 3 (`tests / fast (3.14, 3/4)` -> `tests/doc_claims.py`)**: 40-word comment ratchet (`long units 0 -> 1` in `tests/card.mjs` (`"R11-OUTSIDE-COP-SOURCE-CARD (rasenschachmatt on #4013): under a map..."`) and `long units 0 -> 1` in `tests/features_surface.py` (`"R11-OUTSIDE-COP-SOURCE-CARD (rasenschachmatt on #4013): with the COP learner turned off..."`)). Split those sentences under 40 words.
   - **Failure 4 (`tests / fast (3.14, 4/4)` -> `tests/structure.py`)**: `1 metric(s) IMPROVED and not yet recorded`: `module_excess_loc 21591` (budget `21592`, `-1`). Re-check `python3 tests/structure.py` after your edits on `origin/main` (`94b29e2557`), pay if anything grew, and run `python3 tests/structure.py --record` if a metric improved, stating which rows moved and why in the **commit message** (`CLAUDE.md` rule 2).
   - *(Note on other `49178360000` reds: `tests/features_model.py` failed 2 wood-coil checks `1.1728 K / 0.009930 kW` = known `T3` kernel nondeterminism, verify on head vs main; `tests / replay` `synthetic-dhw-only.json` `cpu_ratio 2.398 > 2.38` is not an owed check per `python3 tools/audit/seat/merge_train.py owed-reds`.)*
4. Run verification scripts (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/structure.py`, `tests/card.mjs`, `tests/card_drift.mjs`) and `GATE_SCOPE=auto bash tools/pr/prepr.sh` (if `closures` fails in Cloud container, rerun with `PREPR_SKIP_CLOSURES=1` and record that in `## Friction`).
5. Push your clean code commit to `refs/heads/handoff/r11-outside-cop-source-card-4282-repair` (commit message noting `PR: #4282`, `Base-Head: 274c1e11d855904dd967f0f374c84718f06f205a`, and any `structure.py --record` reason).
6. Update the PR body (`## Head` summarizing each repair + merged `origin/main` `94b29e2557`, `## Red checks` + `## Unpinned sites`, `Code: <new_code_sha>`, preserving all required headings) and push it to `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair` using `bash tools/audit/seat/body_push.sh r11-outside-cop-source-card-4282-repair <body.md>` (if `body_push.sh` exits 4 `CARRY-LANDED`, push `BLOCKED.md` to `handoff-wip/r11-outside-cop-source-card-4282-repair`; otherwise repair body until `handoff-body/r11-outside-cop-source-card-4282-repair` lands cleanly).
