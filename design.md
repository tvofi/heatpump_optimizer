# Design: R11-REPLAY-COST-CLASS-RULE — the replay cycle-cost class rule (revision 2)

Base `ed8258cbcfa9aec655f749244a0d218d11e0afd2`, no predecessor (`After: none`). This re-cuts `5741d9bf4b` against
verdict `57c675c564` (revise, architecture-unsound). The points of verdict `c3f7f13c75` stay answered as in
`5741d9bf4b`: the (C) factor rule and its result 1.0912, items c-from, a-holes, b-anchor and roster-files, and the
required p1 -> p2 split. Sections 1, 2, 5 and 6 are kept from `0dd3bbc59a`. Every figure below was measured on the
stopped fixer's spike head `d1848e39fa`. Its module is `tests/replay.py`, with the 3a96a0182a cut. The table is the
union of base `tests/replay_cost_draws.tsv` and d1848e39fa's: 986 rows. d1848e39fa's own table drops the hand-retired
rows, so it is not the input.

## 3. Shape
**(A) The fallback is the nearest outer class.** Unchanged from `5741d9bf4b`.

**(B) Bounded supersession, cut per class (verdict point 1).**
- *The classes of the bound.* These are the classes `derive_cost_classes` cuts from the fixture's rows created before
  the anchor alone. The anchor is the latest `from` in the `cuts` argument (item b-anchor). Job rulers are taken over
  every row, before any skip. Two other choices lost, both on the code:
  - *Pre-skip classes over every row.* The post-anchor rulers fill the gaps between the old classes, so ref23, ref28
    and ref31 merge into one class, ref30. Its pre span is 1.218-2.4884, which is 2.04x. The bound then admits almost
    any level. Measured: ref30 is superseded, the residual is absorbed and there are 0 offenders. That is the
    absorption D1 refuses.
  - *The committed `COST_RUNNER_CLASSES`.* The bound would read the table that this same derivation rewrites, so a
    re-record would test against its own output. At this table it gives the same verdicts as the choice above.
- *The test, per class.* A class's pre-anchor rows are superseded together, or none of them is. They are superseded
  only when the geometric midpoint sqrt(min x max) of the class's post-anchor clean draws lies inside the span
  [min, max] of its pre-anchor clean draws, as projected by every cut. That midpoint is the statistic `centre`
  multiplies by √2 (base `tests/replay.py:567` "geometric midpoint", `derive_cost_classes`). A post-anchor job counts for the
  class whose band holds its ruler. Nothing in the test is a number the fixer chooses. A class with no post draws
  keeps its rows.
- *What it bounds.* A superseded class's centre moves by at most sqrt(max/min) of its own pre span. The move is
  allowed only to a level the class's own projected pre-anchor draws have already read. A class whose post midpoint
  lies outside that span keeps every pre row. Its old and new readings then sit in one class, and `draw_offenders`
  names them.
  - The bound does not depend on the residual's size. A wide pre span admits more. Measured: ref23 absorbs 1.281
    against its bound of 1.355, because its pre span holds 1.3548 and 2.4884. ref47 absorbs 1.105 against 1.130,
    because its pre span already holds job 150873224933. That job is code from the drift era without #4183, and it
    projects to 1.9937.
  - A class with one pre job has a span of one point. Pure noise supersedes nothing there, and the class stays
    visible.
- *Supersession removes figures, never rulers (new).* Bands are cut over every job's ruler. Budgets are centred on the
  draws that are not superseded. A superseded job still measured a real runner.
  - Measured: when the bands are cut from the kept jobs only, removing job 127046649273 (ruler 50.07) moves the
    ref47/ref53 border from 51.12 to 49.76. That puts the brief's null job on ref53's 1.4361, and the job reads over
    budget as drawn.
  - With bands over every ruler, the job stays in ref47.

**(C)** Unchanged: `from` is 2026-12-13T12:23:15Z and the factor is 1.0912, the box arm 980d2c9e39 -> 3a96a0182a.

**Data flow.**
1. The rows are projected by every cut.
2. Rulers are taken over every row, and the bands are cut over every job.
3. The bound classes are cut from the pre-anchor rows. Classes whose post midpoint lies inside their span are
   superseded.
4. Budgets are centred on the kept rows.
5. A job in no band takes the adjacent outer class.

**Measured (verdict point 2).** The spike installs (A) and (B) as above over the 986 rows, through `cost_draws`,
`derive_cost_classes`, `draw_offenders` and `level_shift_offenders`, with `draw_rulers` fixed to the rulers over
every row.

| fixture | bound class | pre jobs / post jobs | pre span | post midpoint | superseded |
|---|---|---|---|---|---|
| synthetic | ref23 | 18 / 19 | 1.3548-2.4884 | 2.3512 | yes |
| synthetic | ref28 | 2 / 8 | 1.309-1.8586 | 2.3217 | no |
| synthetic | ref31 | 33 / 25 | 1.218-2.1231 | 2.3036 | no |
| synthetic | ref40 | 3 / 1 | 1.8841-1.9927 | 2.2542 | no |
| synthetic | ref47 | 50 / 19 | 1.5604-1.9937 | 1.9493 | yes |
| synthetic | ref38, ref53 | no post draws | | | no |
| install-away | ref23, ref27, ref31, ref40, ref47 | | | | yes |
| install-away | ref37, ref53 | no post draws | | | no |

- Superseded: 217 (job, fixture) rows; 196 are kept.
- Bands: ref30 (19.36, 35.81), ref38 (35.81, 38.92), ref40 (38.92, 43.09), ref47 (43.09, 51.12), ref53 (51.12, 57.34).
- Synthetic `cpu_ratio` budgets: 2.4709, 2.3918, 2.9145, 2.7567, 1.4361.
- Flat budgets: synthetic `loop_cpu_ratio` 0.1745; install-away `cpu_ratio` 1050.4062 and `loop_cpu_ratio` 0.2501.
- `level_shift_offenders`: 0.
- **`draw_offenders`: 8, all in ref30.** Jobs 124914706691, 124920331674 and 125008866961 are old ref31 rows (clean
  1.218 and 1.229, and their cpu arms not over 2.4709). Jobs 151611537309, 152166616486 and 152349735749 are new rows
  (2.478, 2.506 and 2.487 over 2.4709). ref30's kept span is 1.218-2.5064, which is 2.058x.

**This is D1's measured cost: `tests / replay` is red at p2's head (`control:cycle_cost:draws`) when p2 carries the
harvest.** The rule works as ruled: ref28 and ref31, whose post midpoints lie above their pre spans, keep the
residual visible.

**p2 without the harvest** is base rows + (A), (B) and (C). Nothing is superseded. The bands are base's. The budgets
are base x 1.0912: ref23 2.5966, ref28 2.2059, ref31 2.2742, ref40 2.7402, ref47 2.3121, ref53 1.4361. Results:
- `draw_offenders` 0 and `level_shift_offenders` 0;
- 16 of the 72 post-anchor synthetic jobs read over budget on these tables: 8 on ref28 and 8 on ref31, for example
  151611537309 at 2.4781 against 2.2742. The live lane is therefore red on those runners. That is where the residual
  stays visible.

## 4. Null control (in `control:cycle_cost:lane_prints_notice`), measured under (B) as above
Job 127046649273: ruler 50.07, class ref47, budget 2.7567. Its own row is superseded, and its ruler still places it.
- As drawn, 1.5604: passes.
- x 1.1079, the cProfile drift 14601119/13179513 over 7a8e1c659a -> dc0facbae7^1: 1.729, passes.
- x 2: 3.121, over.

Without the harvest the job is in ref47 at budget 2.3121, and the same three legs read pass, pass, over. Item
null-selfref is retired: ref47 now holds 19 kept jobs (span 1.8963-2.0037), not one.

Leg "moved under every band": 127046649273 now borrows ref30's 2.4709 and is held, with the notice printed. The
refused-by-name leg moves to any ref53 job, whose kept span is 0.9987-1.0325, for example 125051003592. Twice its
reading is under 2.4709, so the job is refused by name.

Item bound-null-row: the "inside -> always true" mutant supersedes ref31. Job 124914706691's synthetic row (pre,
ref31, 1.218) then leaves `draw_offenders`, so that row is the bound null's named row. The other mutants are killed
by named legs:
- bands cut from the kept jobs: the as-drawn leg goes red on ref53;
- the bound taken over the pre-skip classes: ref30 is superseded and the offenders fall to 0.

## 7. Evidence plan
Kept from `5741d9bf4b` §7. The mutation targets add:
- the per-class all-or-none supersession;
- the pre-anchor derivation of the bound classes;
- bands over every ruler.

The `## Raise justification` states what the bound absorbs:
- ref23 x1.281 and ref47 x1.105, each inside the span its own projected pre draws already read;
- ref28, ref31 and ref40 absorb nothing.

## 8. Hot files and order
Unchanged from `5741d9bf4b`: p1 (`tools/policy/field_coverage.mjs` cut substitution) merges first; p2 follows with
`after: p1`. Carry: none outward.

## Decisions
- **D1, bounded.** Relayed in orchestrator NOTE CMD 1 (2026-12-16T13:00Z) as ruled by the owner in person,
  ~12:15Z: "a declared attributed cut absorbs only what lies inside its projected band, and unexplained creep stays
  visible". This seat cannot read the ruling itself, so the approving verdict quotes it.
- **D3 (owner, new; D1's measured cost).** The residual in ref28 and ref31 keeps p2 red either way: with the harvest,
  8 table offenders; without it, a lane red on 16 of 72 recent jobs. Choose one:
  - (i) p2 lands without the harvest. The table is green, (A) fixes the blind fallback, and the lane stays red on the
    ref28 and ref31 runners until the residual is attributed.
  - (ii) Hold p2 until a bisect on those classes attributes the residual. Their post/pre midpoint ratios are 1.49 and
    1.43, against a cProfile drift of 1.108. Part of that gap is the 17bb738485 projection: ref31's pre span is
    bimodal.

  Recommendation: (i). It lands the fix the brief names, the 2x sight on every class, and leaves the residual
  visible as ruled.
- **D2 (orchestrator, CMD 1):** the p1 -> p2 edge; #4296 lands before p2 harvests.
