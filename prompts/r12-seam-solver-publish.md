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
HPO_SEAT_KEY: role=fixer group=r12-seam-solver-publish model=pro
- Role/Topic: `fixer` / `r12-seam-solver-publish`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-solver-publish`, `refs/heads/handoff-body/r12-seam-solver-publish`

---

# Round 12 Wave 1 FIXER: R12-SEAM-solver-publish

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Roster group: `R12-SEAM-solver-publish` (size `M`, kind `defect`, lane `CORE`)
- Issues: [4361, 4362, 4441, 4657, 4660, 4661, 4771]
- Assigned return refs:
  - Code: `refs/heads/handoff/r12-seam-solver-publish`
  - Body: `refs/heads/handoff-body/r12-seam-solver-publish` (via `tools/audit/seat/body_push.sh`)
- Candidate files:
- `custom_components/heatpump_optimizer/optimizer.py`
- `docs/configuration.md`
- `custom_components/heatpump_optimizer/coordinator.py`

## Brief (from `origin/handoff/audit-r12-roster`)
What a plan publishes is what it solved: the unvalved two-zone buffer trajectory, the valved buffer in single-zone stored heat, predicted_cost on one draw basis, a preheat_weather label only on a weather change, a silent-mode cap named as such, and schedule rows carrying the DHW share. Each coordinator.data key this group corrects is declared in a package TypedDict on its path to coordinator.data (ADR-R12-007), which is the round's planned P6 move (untyped_payload_keys). 6 issues (0 merged in), 6 finding ids, size M; class tags N-dead-input, N12-partial-component-publish, N12-reason-misattribution, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Revision 5: closes class roll-up(s) #4771 (R12-N12-reason-misattribution), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Architect note
What a plan publishes is what it solved: the unvalved two-zone buffer trajectory, the valved buffer in single-zone stored heat, predicted_cost on one draw basis, a preheat_weather label only on a weather change, a silent-mode cap named as such, and schedule rows carrying the DHW share. Each coordinator.data key this group corrects is declared in a package TypedDict on its path to coordinator.data (ADR-R12-007), which is the round's planned P6 move (untyped_payload_keys). 6 issues (0 merged in), 6 finding ids, size M; class tags N-dead-input, N12-partial-component-publish, N12-reason-misattribution, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. Revision 5: closes class roll-up(s) #4771 (R12-N12-reason-misattribution), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Required rules
- Branch from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`) in a detached worktree; never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Follow `dev/governance/roles/fixer.md` strictly: failing test first, mutation proof (`mutant_run.py`), null control, `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` non-degradation, `ref_privacy.py`, zero host paths, zero opinions, zero agent attribution (`Co-Authored-By`).
- Do NOT raise any `*_budgets.json` metric without documenting payment attempts and `Architecture score: dS`.
- Run targeted tests + `python3 tests/structure.py` + `python3 tests/closure.py no-copies`.
- Push code to `refs/heads/handoff/r12-seam-solver-publish` and PR body to `refs/heads/handoff-body/r12-seam-solver-publish`.
