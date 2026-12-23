# Round 12 plan: decision cards C1 to C3, ruled (revision 2)

The owner ruled on all three cards on 2026-12-20, at about 09:15Z, in decision cards in the
round-12 prep session. The round-12 coordinator relayed the rulings to this plan. Ruling 0:
no item names a later round, so every card resolves inside round 12.

Every issue below is still re-verified at `<BASE>`, like every intake issue. An issue that
reads NOT-REPRODUCED closes with the number. Costs come from replan.py's duration bases in
`PROJECTION-draft.json` (durations blob `d6ece5958f`):

- S instrument: 12.4 h plus 1.40 extra rounds, 1219 min in all.
- M instrument: 18 h plus 2.26 extra rounds, 1846 min in all.

## C1. Archscore counter blind spots: #4675, #4678, #4679, #4680, #4681, #4682

**Ruling.** Build them at round 12's start as one M instrument group with `gates_finders:
false`. The round's end-to-end dS is read with the `<BASE>` scorer, and the corrected
scorer's reading is recorded beside it.

- **Group:** R12-ARCHSCORE-COUNTERS (ADR-R12-021).
- **What it moves:** `tools/audit/archscore/metrics/`, the counters for six metrics:
  - `unread_private_globals`
  - `hub_solve_writes`
  - `untyped_payload_keys`
  - `family_splits`
  - `unused_boundary_imports`
  - `card_dead_definitions`

  Weights and calibration are untouched.
- **Cost:** one M instrument group, 1846 min in the model.
- **Null controls:**
  - For each counter, a planted spelling that the finding names reads 0 before the fix and
    1 after.
  - A spelling the counter already sees reads the same count before and after.
  - The two dS readings, with the `<BASE>` scorer and with the corrected one, differ only
    in the six metrics.

## C2. Main commits without a pull request: #4609

**Ruling: option (a).** Keep direct stamp and record pushes, and record an exemption that
names those two commit classes.

- **Group:** R12-GOV-identity-exemption, size S, `gates_finders: false` (ADR-R12-023).
- **What it moves:** CLAUDE.md, the Identity section. That is policy.
- **Approval:** under mandate 7761231887 once its reviewer returns merge. This was relayed
  (ADR-R12-024).
- **Cost:** one S group, 1219 min in the model.
- **Null control:** every one of the 11 commits without a pull request in the last 30 on
  main falls in a named class. A planted direct push by any other identity still counts.

## C3. Strict checks and last-push approval off on main: #4611

**Ruling: option (a).** Keep both off. The issue closes as a recorded decision with its
reason, and nothing is built.

- **Reason recorded:** strict up-to-date checks re-run every open pull request's gate
  after each main merge. The owner's CI rulings bound that load. Last-push approval stays
  off with them.
- **What it moves:** nothing. The `main` ruleset is unchanged.
- **Cost:** none.
- **Null control:** at the close, the ruleset read at `<BASE>` with `counts.mjs` (or the
  ruleset drift check from R12-GOV-merge-integrity, #4612, once it lands) still shows both
  settings off.
- **Triage verdict:** `decided`.
