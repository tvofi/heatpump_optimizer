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
HPO_SEAT_KEY: role=fixer group=r12-seam-entry-config model=pro
- Role/Topic: `fixer` / `r12-seam-entry-config`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-entry-config`, `refs/heads/handoff-body/r12-seam-entry-config`

---

# Round 12 Wave 1 FIXER: R12-SEAM-entry-config

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Roster group: `R12-SEAM-entry-config` (size `M`, kind `defect`, lane `CORE`)
- Issues: [4710, 4689, 4484, 4505, 4443, 4704]
- Assigned return refs:
  - Code: `refs/heads/handoff/r12-seam-entry-config`
  - Body: `refs/heads/handoff-body/r12-seam-entry-config` (via `tools/audit/seat/body_push.sh`)
- Candidate files:
- `custom_components/heatpump_optimizer/entry_config.py`
- `custom_components/heatpump_optimizer/coordinator.py`
- `docs/configuration.md`
- `custom_components/heatpump_optimizer/supply_hold.py`

## Brief (from `origin/handoff/audit-r12-roster`)
EntryConfig is the one parser of a stored option: raw float()/or-default readers and the coordinator's ten inline readers go through it, a migrated list/dict choice is normalised, credentials and required sources live in entry.data, a settings reset keeps the room-source kind and combi flag, and on/off vocabularies are inputs.parse_bool's. 6 issues (0 merged in), 6 finding ids, size M; class tags N-duplicated-rule, N-entry-data-placement, N12-reset-scope, P1, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut.

## Architect note
EntryConfig is the one parser of a stored option: raw float()/or-default readers and the coordinator's ten inline readers go through it, a migrated list/dict choice is normalised, credentials and required sources live in entry.data, a settings reset keeps the room-source kind and combi flag, and on/off vocabularies are inputs.parse_bool's. 6 issues (0 merged in), 6 finding ids, size M; class tags N-duplicated-rule, N-entry-data-placement, N12-reset-scope, P1, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

## Required rules
- Branch from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`) in a detached worktree; never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Follow `dev/governance/roles/fixer.md` strictly: failing test first, mutation proof (`mutant_run.py`), null control, `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` non-degradation, `ref_privacy.py`, zero host paths, zero opinions, zero agent attribution (`Co-Authored-By`).
- Do NOT raise any `*_budgets.json` metric without documenting payment attempts and `Architecture score: dS`.
- Run targeted tests + `python3 tests/structure.py` + `python3 tests/closure.py no-copies`.
- Push code to `refs/heads/handoff/r12-seam-entry-config` and PR body to `refs/heads/handoff-body/r12-seam-entry-config`.
