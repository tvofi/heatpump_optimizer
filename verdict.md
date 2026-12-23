Plan review: approve e2440c620628293e5b27d51fbc115c8d3ee29e0d

Delta review of 225764e36d..e2440c6206, read 2026-12-23 against origin/main d92805c868. Group names drop the `R12-` prefix. `plan/r12` has since moved to 608deecda6; that commit is not covered here.

## What was checked

1. **The blocking item at 225764e36d: resolved.** INSTR-UNTRACKED-TASK's brief and architect note carry the replacement text asked for, and the stop condition is gone.
2. **The earlier notes: resolved.** STEP_CALLS is in the refreshed enumerator at e782516aba, which contains #4839's 992ff1e995. #4761, #4767, #4740, #4763 and #3764 are held by CLASS-CLOSE-PRODUCT only, and it waits, directly or through others, on every group that holds a late member. GOV-metrics waits on INSTR-CLASS-BARRIERS. ADR-R12-045 carries the merge-only wait and the text condition. The 12 seat SHAs in FINDERS-LATE match origin.
3. **Settlement carries: true.** The figures match the review comment on #4835.
4. **D6-s6-01 and D6-s6-02: placed once each, evidence sound.** Both are verified high at fe0be59819. Main computes `power_cap_breach_c` in `_publish_breach_reports`; only the simulation path reads it. #4854 registers both heat-curve consumers with `stale=True`, and its body names D6-s6-02. The register has 888 rows and no duplicate id.
5. **Projection: reproduced.** `replan.py` gives closure 2027-01-04T05:19Z, critical path 291.34 h, 120 groups, 109 open; every start and finish equals the committed file. `objective-check` over a local commit on d61fb33c08: `OBJECTIVE PASS`, 2027-01-06T15:41Z, floor cost 0.0 h. No dangling edge, no cycle.
6. **The lifecycle split matches the approved design** (3dfeec0688, approved at 85f39dbc53): SEAM-cycle-lifecycle takes #4478 and #4462, SEAM-actuation-lifecycle keeps #4464 and #4485 and merges after it, and D14-s1-03 stays an open carry. The owed edge makes no cycle and moves no date in the projection.
7. **Stacked store: true.** `handoff/r12-seam-store` contains cfd6c77f, which has a `Fix review: merge` verdict. #4808 merged at 15:01Z.
8. **Drain route: the count is true.** 42 pull requests were open at 09:21Z.

## Notes, none blocking

1. **#4851 still says `Closes #4740`** at 6e8539285c. The plan now closes that roll-up in CLASS-CLOSE-PRODUCT, because D10-s1-07 is in SEAM-climate-state. Route: #4851's fixer changes it to `Refs` before the merge. This one is urgent.
2. **The next roster move** should carry more than the deviation lists. Route: architect.
   - Findings D1-k1-1 (#4478) and D10-k1-4 (#4462) move with their issues.
   - The design also puts SEAM-cycle-lifecycle's merge after #4854 (SEAM-actuation-release) and #4872 (SEAM-cycle). The roster has neither edge. Adding both makes no cycle and leaves the closure date the same.
3. **"With no time bound" has one exception in the approved design.** The disinfection write stops being awaited after 10 s, and a slower switch can still land after the unload. The deviation was written before that revision was approved. Route: architect, one clause at the next edit.
4. **tvofi's two rulings of 2026-12-23 were not found on origin**: neither the quoted "never on hold" sentence nor the 09:21Z drain order. I searched `dev/`, `.claude/` and `CLAUDE.md` on main, and #3394's body and the first 100 of its comments since 12-22. They are not confirmed here. Route: orchestrator, into `RULINGS.md`.
5. **ADR-R12-011 is a loose fit for SEAM-plan-breach-surface.** It rules metadata and handler errors, and its heading does not name the group. The brief itself is specific enough to build from. Route: architect.
6. **The PLAN.json reason for #4762** still says every member is in GOV-metrics; D14-s2-01 is in INSTR-CLASS-BARRIERS. The new edge makes the closing order right. Route: architect.

Not run: the suite, `prepr`, mutation, the dS prototypes and the two D6 harnesses; for the harnesses I read the verifier's recorded output.
