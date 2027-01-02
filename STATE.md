# R13-NZONE-PUBLISH state (2027-01-02 01:45Z)

Code: handoff-wip/r13-nzone-publish-wip at 92b07e15ada5 (main 4989674191b5 merged). The
handoff-wip/r13-nzone-publish branch is still at 567243f601. Not handed in.

## Done
- Feature, tests, structure paid and gains recorded, archscore dS +0.0000 (measured at
  the EG-B3 commit a74a6be3df; only comments and one test changed after it).
- Finder probe 1 on main, 0 at head. Null control (12 house kinds, frozen clock) was
  measured before the F1 fix; only the zone rows' config source changed since.
- Review F1, F3, F4, F5, F6, F7, F8 fixed. F2 carried to R13-SEAM-READINGS (BODY.md).
  F9 answered in BODY.md.
- tests/features_surface.py: 1488 checks pass at 92b07e15ada5.

## Left
1. Trial note (R13-CARD-HOUSE-ZONES, inbox CMD 9), not started:
   - `max_c` in ZoneView, from `limits.max_temp` of the same held_at config (attribute read;
     a method call on a zone config adds two false hub_solve_writes);
   - `problem: str | None` in the row: the reading's own word when the zone has a
     thermometer that does not read, None where it reads or has none (inputs.read_groups,
     the two places that give (None, None));
   - both in tests/zone_rows.py ROW and fixture rows; tests: max_c equals
     zone_configs(held)[i].max_temp at home, away, holiday; unavailable sensor has problem,
     no sensor has None.
2. Scoped gate on the final head. The run in progress (head 6342555582 tree) had no
   failure at 01:43Z, with entities.py and the later scripts still running.
3. `python3 tests/mutation_table.py --scope changed --base $(git merge-base origin/main HEAD)
   --pin-killed --jobs 3`, then `--max 0`. No pin run has completed; about 12 new sites
   (list in review F8). Each driver baseline is slow (features.py about 40 min under load).
4. Archscore, structure.py, closure.py no-copies, doc_claims.py again; push
   handoff-wip/r13-nzone-publish; BODY.md Head and mutation proof; RESULT.md `Fix done:`.
