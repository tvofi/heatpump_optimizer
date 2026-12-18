# P-R11-CARRY-BASE-RECHECK: re-test each pending carry at the base before routing it or firing a fixer on it

Kind: instrument (beat line + dispatch opener), with a source-side repair at the merge writer.
Process state addressed: (c). The discharge and the dispatch checks existed and ran, but their unit did
not reach the carry. RCA: `r11/rca/carry-only-open-stale.md`.
Prototype (local overlay, instrument freeze): `r11/proto/carry-base-recheck/`.

## What it prevents
On 2026-12-09 the CARRY-ONLY-OPEN routing cut four groups whose only carry was already closed at the
base they were cut on: R11-D12-TANKLESS-DHW-PARAMS, R11-D12-WOOD-MIX-PROBE-TEXT-P2,
R11-HOTFIX-CODESCAN-CARRIED-P2 and R11-SEAM-SERVICE-ERROR-KEYS. Each of their opus fixers stopped
BLOCKED with nothing to build. The same batch moved five more already-closed carries
(R11-SEAM-product-text c0, c1, c4, c5, c6) into live groups.

## The change, in rung order
1. **Delete (partial; propose with the next item).** When a group is cut *for* a carry
   (`append-group` + `append-carry` of the same text), the carry should be written into the new
   group's brief only, and the source carry marked `moved`. Today it is also kept in the new group's
   `carry` list, so the new group's own merge writes `carries-open` over its own deliverable. That loop
   was observed: R11-D12-WOOD-MIX-PROBE-TEXT was cut this way, #4198 built it, and it looped to -P2.
   This does not cover a carry folded into a live group whose open PR already builds it (codescan) or
   a carry built by a part-N PR of the holder (tankless, service keys).
2. **Self-repair at the source: `postmerge.py marks`.** It discharges a carry only from a
   `Carry N: built here (KEY)` body line. Two of 290 round-11 fix bodies use that form, and no
   contract, template or dispatch payload names it. Two changes:
   - (a) the fixer payload (`cloud_dispatch.py`, which already renders `Carry 0: <text>`) prints the
     exact line `postmerge` reads, so the cheapest writer produces the form;
   - (b) `postmerge` also accepts the forms bodies actually carry, and only with an explicit key or
     index: `Carries 2, 4, 5 and 6 are built here`, `Carries 0, 1 and 3 are already closed at the
     base`, `**Carry N** (item K)` with build or closed language, and `builds carry N of <G> (body item K)`.

   It stays a body claim on a merged sha, which is what `implemented` already means
   (`roster_lib`: "it is not a verification").
3. **Narrow: the recheck (this prototype).** `carry_base_recheck.py` runs per pending carry:
   - where: in the CARRY-ONLY-OPEN line producer (the tracked successor of the overlay, the beat row
     the P-R11-CARRY-ONLY-OPEN proposal names) and in the dispatch seat's opener, before a fixer
     fires on a group whose carries all read `Moved from ...`;
   - what it tests: the holder's and the named source groups' PRs (merged into base, or in flight),
     the holder's own deliverable, and quoted stale text at base;
   - what it prints: a `CLOSED-CANDIDATE` line with its evidence and the
     `mark-carry ... implemented` command, instead of "route each".

   It is advisory, not a refusal. A candidate costs a verify of minutes; a miss is today's behaviour.
4. **New refusal: rejected.** A gate in `roster_edit.py append-group` / `mark-carry moved` would put
   network reads inside the roster-writer lease. The 12-09 routing run already lost about three hours
   to that lease (`proto/carry-only-open/PROPOSAL.md`). `carry_fold.py` runs before the merge, so it
   sees only the in-flight case; that arm would be secondary.

## Demonstration
Both runs are in `proto/carry-base-recheck/demo.out`, produced by `demo.sh`.
- Fails on the defect: R11-HOTFIX-CODESCAN-CARRIED c0 at the cut base 84b68dc994, as of 22:27Z:
  `CLOSED-CANDIDATE deliverable: #4199 touched tools/ci/codescan_wait.py and the holder's brief holds 6/6 of the carry's code tokens (on base)`,
  rc 1.
- Passes when the carry is truly open: the same carry at main f2a3169d89 as of 11:30Z, before #4199
  existed, where `carried_over()` has no `run_started_at` test: `OPEN`, rc 0.
- Second pair, decided by the tree: WOOD-MIX-PROBE-TEXT-P2 c1 (strings-1324):
  - at 84b68dc994 the quoted stale text is absent: rc 1;
  - at 39c91a61a1, where the carry was measured, the text is present and no PR existed yet: rc 0.
- In flight: R11-D12-apply-schedule-dhw c0 as of 19:47Z, when the routing seat wrote its queue, is
  flagged from open #4194.
- Null controls at the tip are all OPEN, rc 0: R11-D0-SOLVER-BASINS-P2 (5),
  R11-D12-CAUSE-LANGUAGE-POLICY, R11-OUTSIDE-DHW-RESTART-HEATING-CUT and R11-TRAIN-THROUGHPUT-P2 (7).
- Fails closed: an unknown group and an unreadable roster are rc 3, never OPEN.
- Shadow over the last 20 roster heads (`shadow20.out`):
  - the union of candidates is exactly the 11 carries confirmed closed or in flight;
  - zero false candidates;
  - 10 of the 11 OPEN carries at the cut base are confirmed open work, and one (store-cells-loaders
    c0) is unverified.

## Cost
- Standing cost:
  - about 3.5 s per beat pass warm, against a 3.9 s overlay pass (cached per roster blob, main sha
    and group);
  - 16 s cold for 9 groups and 22 carries;
  - one `gh pr list --search` per source group, cached for 600 s.
- Defect cost: about 22 min of seat time per cut group (RCA section 4), 4 instances on 12-09.
- Exposure: 36 live groups hold 148 pending carries today. Each will write `carries-open` at merge
  unless the body uses the postmerge form or someone marks the carries by hand.

## Limits (stated, not hidden)
- PR bodies are read as they are now, not as they were at the as-of time.
- Carries with neither a key nor an index, nor a quoted literal, are only caught by the deliverable
  arm. That arm needs the carry's named paths in the holder's merged PR and half of its code tokens in
  the holder's brief.
- Index evidence trusts the body's numbering to match the roster's 0-based order. The numbering held
  for #4196 and #4194.
