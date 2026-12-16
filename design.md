# Design: R11-REPLAY-COST-CLASS-RULE — the replay cycle-cost class rule (revision 1)

Base `ed8258cbcfa9aec655f749244a0d218d11e0afd2`, no predecessor (`After: none`). Re-cut of design `0dd3bbc59a` against
verdict `c3f7f13c75` (revise, harness). Measured on the stopped fixer's spike head `d1848e39fa` (from `0a21e68315`):
base + the 3a96a0182a cut + 73 CI jobs of 2026-12-13..16; second stop `213c43c3ed`. Sections 1, 2, 5 and 6 are kept
from `0dd3bbc59a` as the verdict checked them and are not repeated: cause (max fallback blind once the class-budget
spread passes 2x; the gap rule merges classes when old draws stay), seam (`tests/replay.py` sole owner;
`tools/audit/seat/replay_draws.py` and `tools/policy/field_coverage.mjs` only read), alternatives 1-6, sibling sites.

## 3. Shape
**(A) Fallback = the nearest outer class** — unchanged from `0dd3bbc59a`: `fallback_budget(name, ref_ms)`; under the
lowest edge the first class's budget, at or above the highest the last's; `runner_notice` names the borrowed class;
a borrowed budget that cannot see 2x is refused by name. Fixer item a-holes: `runner_class` also requires the class
to be keyed for the fixture (base `tests/replay.py:812-814`), so `class_rule` asserts every band is keyed for every
class-budgeted fixture; a hole inside the range is red, never graded on (A).

**(B) Superseded draws leave the derivation — bounded** (see Decisions, D1, pending owner confirmation). A (job,
fixture) row created before its anchor is superseded only when a clean job of the same fixture created at or after
the anchor has a job ruler less than `COST_CLASS_GAP_MS` from its own **and** that job's clean `cpu_ratio` lies inside
the row's class's projected band: the class's pre-anchor clean span (min..max over its own jobs, already projected by
every cut, the declared one included). Nothing in the bound is a number the fixer chooses: it is the class's own
measured span times the declared factor. A superseding draw above that band is the unattributed residual; its row is
not superseded and stays in the derivation, where `level_shift_offenders`/`draw_offenders` name it. Rulers are still
taken over all rows before the skip (`0dd3bbc59a` §3; skipping first adds loop offender 125652838863). Fixer item
b-anchor: the anchor is taken from the `cuts` argument used for the projection, never the module's `COST_CUTS`
beside a different argument; `cost_draws(cuts=())` (read by `level_shift_offenders`) stays the table as recorded.

**(C) The 3a96a0182a cut** (synthetic-dhw-only.json, `cpu_ratio`). Factor rule, per revise point 1:
1. A CI pair counts only when its pre side is code at or after `dc0facbae7^1` (end of the +10.8 % drift window
   7a8e1c659a -> dc0facbae7^1) and before `from`, and is a class span (two or more clean jobs), as every precedent's
   pre side is (17bb738485: two classes; 2c84a85c8c: a span 204.23-271.15; 689f33e265: 29 jobs). A midpoint of one draw is one
   reading.
2. Failing that: the box interleave `980d2c9e39` (= 3a96a0182a^1) -> `3a96a0182a`, `replay_draws.py interleave`,
   cross-checked against the cProfile step `d6c5338c25` -> `3a96a0182a`.

Measured at d1848e39fa's table (command: synthetic clean rows with `created` in
[2026-12-12T11:08:38Z, 2026-12-13T12:23:15Z), class by job ruler): **one** job, 150873224933 (nightly run
49048856515, head 884ac91c80, which contains dc0facbae7 and lacks 3a96a0182a), ruler 45.97, clean 1.8271. No other
synthetic row lies between 2026-11-11T00:48:46Z and that one. The rule therefore returns **the box factor 1.0912**.
Cross-checks, recorded in the cut's evidence, not used: cProfile calls +6.0 %; the one-job CI reading against the 19
post-`from` jobs of ruler 42.96-51.12 (clean 1.8963-2.0037, midpoint 1.9493) is 1.0669. All three lie within that
class's own post-`from` clean spread (2.0037/1.8963 = 1.057), so the choice moves no class's sight of a 2x cycle.
The commit message names the window: pre side empty of a span in [dc0facbae7^1, 3a96a0182a); factor = box arm
980d2c9e39 vs 3a96a0182a.

Fixer item c-from: `from` = the merge time 2026-12-13T12:23:15Z. #4183's branch starts 2026-12-07 (6210b6d93a); the
table carries no synthetic draw from 2026-11-11T00:48:46Z to 2026-12-13T01:01:51Z, and that one is main without
#4183, so no branch draw carries its code earlier (the 2c84a85c8c case).

**Data flow.** Before: rows -> projected by every cut -> gap classes -> budgets; unbanded -> max. After: rows ->
projected -> rows superseded inside their projected band skipped (rulers over all rows) -> gap classes -> budgets;
unbanded -> adjacent outer class; residual rows stay and are named.

**Measured result, restated under the factor the rule returns.** The `0dd3bbc59a` figures were made with 1.0912,
which is what rule (C) returns, so they stand *for unbounded (B)*: bands ref24 … ref53; synthetic budgets 3.3251
3.2578 3.0025 2.3918 3.1879 2.7567 2.2067 1.4361 (ref38 2.3918 = 2.192 x 1.0912, ref53 1.4361 = 1.316 x 1.0912: no
fresh draws, projected only); install-away flat 1050.4062 / 0.2501; offenders 0/0. **Under bounded (B) they are not
yet measured.** Estimate from the tree: base ref47 midpoint 2.1188/√2 = 1.4982, x1.0912 = 1.635, while the 19 post jobs
of that ruler range midpoint at 1.9493 (x1.19); most of them sit above the projected span, so most pre rows of that
class stay, and the residual is expected to surface as named offenders. **The fixer measures this first** and stops
before handoff if `tests / replay` would be red at p2's head (Decisions, D1).

## 4. Null control (lands in `control:cycle_cost:lane_prints_notice`)
Kept from `0dd3bbc59a` §4: job 127046649273 as drawn passes; clean x the measured drift (cProfile 14601119/13179513 =
1.1079, 7a8e1c659a -> dc0facbae7^1, committed with its command) passes; clean x 2 is over its budget. Fixer item
null-selfref: after unbounded (B) that job is ref50's only job, budget √2 x its own clean, so this leg holds for any
drift under 1.414 and is moved by neither (A) nor (B) reverted. The mutants of (A) and (B) are killed by the edge
legs, the keyed-hole leg, the supersession null (every row unsuperseded reproduces ref30 with 10 offenders) and a new
**bound null**: the same table with the band bound removed reproduces the unbounded tables above.

## 7. Evidence plan, by file
Kept from `0dd3bbc59a` §7 (failing test first in `tests/replay.py`; harness `PYTHONPATH=tests/hastub python3
tests/replay.py`, `replay_draws.py shift`, the `field_coverage.mjs` run, both ends; no golden moves, both claim files
byte-identical), plus: mutation targets the bound (`inside` -> always true; span taken unprojected), the anchor
source, and the keyed-hole assertion; `vacuous_probe.py` per the round note. Budgets: the raise lives in
`tests/replay.py`, not a `*_budgets.json`, so `budget-raise-gate` does not key on it (item roster-files: the roster's
`files` names tests/replay_budgets.json, absent at ed8258cb; the orchestrator corrects it). The `## Raise
justification` is still owed: #4183 attributed by bisect and box arm; under bounded (B) no unattributed share is
absorbed; `Architecture score: dS` from `score.py --diff`; `tests/structure.py` passes.

## 8. Hot files, order, carries — the split is required
Hot files: `tests/replay.py`, `tests/replay_cost_draws.tsv`, `tools/policy/field_coverage.mjs`.
`.github/workflows/governance.yml:241-242` runs field coverage as the base's pinned copy (`PINNED` = base SHA), and
`:262` selects it on any diff touching `tools/policy`. One PR carrying the verdict fix and a second synthetic cut is
graded by the base's `REPLAY_CUTS` verdict, which §6 of `0dd3bbc59a` measures red on two synthetic cuts. So:
- **p1** (merges first): `REPLAY_CUTS`'s verdict substitutes the perturbed cut into the full `COST_CUTS`
  (`tools/policy/field_coverage.mjs:229-233`); green at base, which has one synthetic cut.
- **p2**, `after: p1`: (A)+(B)+(C), appended draws, controls; its draws harvested only after #4296 lands (D2).
Carry: none outward; fixer items a-holes, b-anchor, c-from, null-selfref and roster-files are answered above.

## Decisions for the owner
- **D1 — owner: may a declared cut absorb the unattributed residual?** Routed by verdict `c3f7f13c75`. An
  orchestrator NOTE (comms, CMD 1) reports a default ruling "BOUNDED" under mandate 7761231887; this seat cannot
  verify that mandate, so it is recorded **pending owner confirmation**, quoting the rule it would settle: the
  2026-12-16 ruling, "a budget re-record only where a bisect attributes the creep to intended merged behaviour".
  - Bounded (this note's shape): the +10.8 % stays visible; expected consequence (to be measured, §3) is that p2's
    `tests / replay` reads red on named residual offenders, so p2 cannot merge green until the residual is
    attributed or separately ruled.
  - Unbounded (`0dd3bbc59a`): p2 measured green; any attributed cut of any size absorbs whatever residual has built
    up since the classes' last draws, with nothing bounding it.
  - **Recommendation: bounded**, as it is the only reading of the 12-16 ruling that leaves unattributed creep
    unabsorbed; with it, a second ruling is needed on the residual if the fixer's measurement shows p2 red.
- **D2 — orchestrator (decided by CMD 1, the orchestrator's to make):** p1 -> p2 is a required `after` edge; #4296
  (fix/r11-zero-power-builds-t3, changes synthetic-dhw-only's solve path) lands before p2's draws are measured.
  Recommendation, recorded for the reviewer: if #4296 moves synthetic's level, it is declared as its own cut by
  rule (C), never folded into 3a96a0182a's factor.
