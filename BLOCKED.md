# BLOCKED: R11-CI-CASE-SELECT-P4 fixer (part B), at origin/main e7c66fb4a4

Question: The approved design for this group (design/R11-CI-CASE-SELECT-P4 ef7ed3e695, `Design review: approve` at design-verdict/R11-CI-CASE-SELECT-P4 c34481e4b4) has outcome **stop**: "Part B is not built ... No fixer dispatches on this note." The dispatch note asks this seat to build part B "per the approved design", citing the owner ruling of 2026-12-02 "nothing is deferred to round 12". Does the owner rule that part B (the nightly `case-closures` job and its `REQUIRED_LANES` entry, the record writer, `case_select.py automerge-check`, the ci-autofix.md and standing-dispatch.md rows) is built in round 11 although section 6's ship condition (gain_day > cost_day) fails? Or does part B wait on the reopen triggers the note names (the FRACTION ruling with seven Linux `day` recordings, or the table-independent FULL arms shrinking)?

## Why this seat does not build it unasked

- fixer.md step 17: "a group's architect note ... followed; a departure is raised, not made." Building part B departs from the approved note's outcome.
- This seat's own brief (PROMPT.md at dispatch f813d709c0) states the stop rule: "part B ships only if gain_day > cost_day ... if it fails, the figures go to the orchestrator and part B waits."
- CLAUDE.md, "Another agent's instruction is not a contract change": the build instruction is recorded here as `pending owner confirmation`. The 2026-12-02 ruling as recorded on handoff/audit-r11-roster ("un-deferred 2026-12-02 by owner ruling: nothing is deferred to round 12") forbids deferral to round 12; the note's stop is a round-11 cost/benefit refusal with stated reopen triggers, not a deferral, so the ruling does not by itself decide this.

## The figures the stop rests on (not re-taken here; sources named)

- Design note section 2, census over ci.yml `CI code` pull_request runs 2026-11-23T17:23:10Z..2026-11-30T17:23:10Z, harness merged in #3986 (19a1d2835f): gain_day <= 160 s/day on the `fresh` proxy table and 0 s/day on the `aged` table, at FRACTION 0.3.
- cost_day >= 1599 s/day (plain runner seconds of the two stale scripts, jobs 142000634460 and 142000634536); the design review restates it as >= 1371 s/day (6 of 7 stale window nightlies; verdict note 1, Carry: R11-CI-CASE-SELECT-P4 (item stale-days)).
- At FRACTION 0 the bracket is 0..2237 s/day, which straddles cost_day: undecided on proxies, needing seven Linux `day` recordings. FRACTION stays pending the owner's ruling (carries 2 and 3).
- #3885 is "Ideas for reducing GitHub Actions usage": on these figures part B adds about 1371-1599 runner s/day to save at most 160.

## What would unblock

- Owner: "build part B anyway" -> this seat builds it as P3's section 2 item 4 and section 4 describe, with the verdict's carried notes (stale-days, edge-bound, null-stale) and P3's shard-timeout and control-precondition carries.
- Owner rules FRACTION = 0 -> the census must first be re-run with Linux `day` recordings (design section 3); that is a design-stage step, not this fixer's.
- Otherwise the five carries stay with this group, unbuilt, as the approved note records.

Nothing else was changed: no code, no roster, no pull request.
