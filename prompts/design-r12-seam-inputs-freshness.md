## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=design-r12-seam-inputs-freshness model=pro
- Role/Topic: `designer` / `design-r12-seam-inputs-freshness`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/design-r12-seam-inputs-freshness`

---

Designer seat (`dev/governance/roles/designer.md`) for Round 12 group `R12-SEAM-inputs-freshness` (size `L`, seam `input boundary`, base `origin/main` `89df4c1b29d87e25e92ff3b0a435cff51c461535`).

## Roster Brief
InputReader is the one age gate: every live value the cycle reads (irradiance, PV export price, compressor frequency, meter, DHW inlet, room-source probes, grid-fee entity, external-heat slots) passes its age and its on-change limit, and an unavailable source is reported as missing, never replaced by an invented value (4446 merged into 4492: one fallback trajectory). Prework: prework/r12/4491 READY is the start; prework/r12/4492 (no STATUS line) is a delta the fixer re-verifies before use. 10 issues (1 merged in), 10 finding ids, size L; class tags N-no-expiry, N-staleness, N12-fabricated-fallback, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4491 (READY), prework/r12/4492 (no STATUS line); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta. Revision 5: closes class roll-up(s) #4764, #3774 (R12-N-staleness), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029). Revision 5: closes class roll-up(s) #4754 (R12-N12-fabricated-fallback), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Architect Note
InputReader is the one age gate: every live value the cycle reads (irradiance, PV export price, compressor frequency, meter, DHW inlet, room-source probes, grid-fee entity, external-heat slots) passes its age and its on-change limit, and an unavailable source is reported as missing, never replaced by an invented value (4446 merged into 4492: one fallback trajectory). Prework: prework/r12/4491 READY is the start; prework/r12/4492 (no STATUS line) is a delta the fixer re-verifies before use. 10 issues (1 merged in), 10 finding ids, size L; class tags N-no-expiry, N-staleness, N12-fabricated-fallback, P2. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. Revision 5: closes class roll-up(s) #4764, #3774 (R12-N-staleness), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029). Revision 5: closes class roll-up(s) #4754 (R12-N12-fabricated-fallback), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Issues & Files
- Issues: [3774, 4446, 4487, 4488, 4490, 4491, 4492, 4493, 4494, 4495, 4563, 4754, 4764]
- Files: ['custom_components/heatpump_optimizer/coordinator.py', 'custom_components/heatpump_optimizer/payload.py', 'tests/features_inputs.py', 'custom_components/heatpump_optimizer/freq_control.py', 'custom_components/heatpump_optimizer/quiet_windows.py', 'custom_components/heatpump_optimizer/running_signal.py', 'tests/features.py', 'custom_components/heatpump_optimizer/const.py', 'tests/features_cycle.py', 'custom_components/heatpump_optimizer/strings.js', 'docs/configuration.md']

## Deliverable & Rules
1. Follow `dev/governance/roles/designer.md`: produce an architect-ready `design.md` (no production code edits).
2. Cover owning module/seam boundaries, minimal clean design, exact edits planned, mutation proofs, null controls, regression/edge risks, and architecture score (`tools/audit/archscore/`) impact (zero structural budget raises without explicit payment analysis).
3. Push `design.md` ONLY as an orphan/single-file commit to `refs/heads/design/r12-seam-inputs-freshness` (no PR, no `<host>/...`absolute host home paths, no `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits).
4. Verify your pushed ref and report the commit SHA in status note.
