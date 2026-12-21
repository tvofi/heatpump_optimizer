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
HPO_SEAT_KEY: role=fixer group=r12-seam-learners-sysid model=pro
- Role/Topic: `fixer` / `r12-seam-learners-sysid`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-learners-sysid`, `refs/heads/handoff-body/r12-seam-learners-sysid`

---

# Round 12 Wave 1 FIXER: R12-SEAM-learners-sysid

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Roster group: `R12-SEAM-learners-sysid` (size `L`, kind `defect`, lane `CORE`)
- Issues: [3767, 4360, 4500, 4554, 4558, 4564, 4666, 4667, 4668, 4699, 4717, 4752]
- Assigned return refs:
  - Code: `refs/heads/handoff/r12-seam-learners-sysid`
  - Body: `refs/heads/handoff-body/r12-seam-learners-sysid` (via `tools/audit/seat/body_push.sh`)
- Candidate files:
- `custom_components/heatpump_optimizer/sysid.py`
- `tests/features.py`
- `custom_components/heatpump_optimizer/coordinator.py`
- `custom_components/heatpump_optimizer/fabric_learning.py`
- `custom_components/heatpump_optimizer/services.py`
- `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/room_history.py`
- `custom_components/heatpump_optimizer/room_record.py`
- `custom_components/heatpump_optimizer/sensor.py`

## Brief (from `origin/handoff/audit-r12-roster`)
The adoption gate prices every error it can be told (COP, outdoor reading, drifting room sensor), the arm-time predictor reads the slab's settle hold, the heat-loss scale and internal-gain clip are not confounded, refit adoption waits for the thermal store read, replay failures log, zero-heat intervals never fold into the COP learner, room separability returns no value on an empty ring, and the least-squares fit leaves the event loop. Prework: prework/r12/4360 (no STATUS line) is re-verified before use. 10 issues (0 merged in), 10 finding ids, size L; class tags I1, N-confounded-learner, N-restore-race, N-swallowed-failure, N12-empty-collection-raise, P10, P5. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4360 (no STATUS line); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta. Revision 5: closes class roll-up(s) #4752, #3767 (R12-P5), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Architect note
The adoption gate prices every error it can be told (COP, outdoor reading, drifting room sensor), the arm-time predictor reads the slab's settle hold, the heat-loss scale and internal-gain clip are not confounded, refit adoption waits for the thermal store read, replay failures log, zero-heat intervals never fold into the COP learner, room separability returns no value on an empty ring, and the least-squares fit leaves the event loop. Prework: prework/r12/4360 (no STATUS line) is re-verified before use. 10 issues (0 merged in), 10 finding ids, size L; class tags I1, N-confounded-learner, N-restore-race, N-swallowed-failure, N12-empty-collection-raise, P10, P5. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. Revision 5: closes class roll-up(s) #4752, #3767 (R12-P5), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Required rules
- Branch from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`) in a detached worktree; never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Follow `dev/governance/roles/fixer.md` strictly: failing test first, mutation proof (`mutant_run.py`), null control, `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` non-degradation, `ref_privacy.py`, zero host paths, zero opinions, zero agent attribution (`Co-Authored-By`).
- Do NOT raise any `*_budgets.json` metric without documenting payment attempts and `Architecture score: dS`.
- Run targeted tests + `python3 tests/structure.py` + `python3 tests/closure.py no-copies`.
- Push code to `refs/heads/handoff/r12-seam-learners-sysid` and PR body to `refs/heads/handoff-body/r12-seam-learners-sysid`.
