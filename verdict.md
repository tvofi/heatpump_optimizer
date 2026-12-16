Design review: approve 6b3d598351634e8a7ee839a72a229d9f26f93c34

Seat design-reviewer-r11-replay-cost-class-rule, round 3. design.md at 6b3d598351 (detached worktree), diff against 5741d9bf4b. Note base ed8258cbcf; dispatch base cf6702ac89 descends from it by 4 commits. `git diff --stat ed8258cbcf cf6702ac89 -- tests/replay.py tests/replay_cost_draws.tsv tests/replay_draws.py tools/policy/field_coverage.mjs tests/structure_budgets.json` prints nothing, so the note's base holds. Nothing re-run: there is no code. vacuous_probe.py not run: the commit carries design.md only, so rules A/B/C have no code diff to read.

## Round-2 points
- Point 1 (architecture-unsound, the bound): answered.
  - design.md:24-29 makes the test per class and all-or-none. A class is superseded only when sqrt(min x max) of its post-anchor clean draws lies inside the projected pre-anchor span. The test holds no number the fixer chooses.
  - design.md:15-23 names the classes of the bound: the pre-anchor rows alone, through `derive_cost_classes`. It shows why the two other derivations lose.
  - design.md:30-39 states what the rule bounds: a centre move of at most sqrt(max/min) of the class's own pre span. It also says that a wide span admits more: ref23 x1.281, ref47 x1.105. The raise justification (design.md:117-119) restates that, so it no longer claims more than the rule gives.
- Point 2 (harness, unmeasured shape): answered.
  - design.md:57-90 measures both arms over the 986-row union: per class, bands, budgets, superseded rows, `draw_offenders` (8, ref30) and `level_shift_offenders` (0).
  - design.md:92-99 gives the brief's null on job 127046649273 in both arms. With the harvest it is ref47 at 2.7567; without it, ref47 at 2.3121. Each arm reads as drawn pass, x1.1079 pass, x2 over.
  - design.md:81 states the red at p2's head as D1's measured cost, not a stop left to the fixer.
- Fixer item bound-null-row: answered at design.md:105-109. The named row is job 124914706691, synthetic, ref31, 1.218.

## Decisions open at approve (no fixer is dispatched before each ruling is quoted on this ref)
- decision: owner -- D1 (design.md:126-128), bounded. Orchestrator NOTE CMD 1 relays it as an in-person owner ruling. This seat cannot read that command or the ruling. It is pending owner confirmation until the ruling is quoted verbatim here.
- decision: owner -- D3 (design.md:129-137), D1's measured cost. The choices are (i) p2 lands without the harvest, which leaves the live lane red on 16 of 72 recent jobs on the ref28/ref31 runners, or (ii) p2 is held for a residual bisect. The recommendation is (i). The choice of arm sets which table the fixer commits, so it is owed before dispatch.
- decision: orchestrator -- D2 (design.md:138-139): the p1 -> p2 `after` edge, and #4296 landing before p2 harvests. To be quoted here.

## Checked, no point
- Step 1, seam: unchanged. tests/replay.py owns the rule. replay_draws.py and field_coverage.mjs only read it. There is no production path, so no D12 row is reachable.
- Step 2, shape: (A), (B) and (C) are named by the brief. "Bands over every ruler" (design.md:40-45) is not, but the note shows it must move with them: cut from kept jobs only, the null job flips to ref53 and reads over budget as drawn.
- Step 3, sibling sites: §6 is kept from 0dd3bbc59a, which round 1 checked. The new statistic reuses `derive_cost_classes`' centre (base tests/replay.py:567 "geometric midpoint").
- Step 5, designs in flight: `git ls-remote origin 'refs/heads/design/*'`, then each design.md grepped for replay.py|replay_cost_draws|COST_CLASS|field_coverage.mjs. Ten match. None claims the cost-class rule. r11-nightly-cold-rank (5c457b7024) only measures cpu_ratio through `tests/replay.py --one`. r11-hotfix-solve-cost (344738bb57) and r11-zero-power-builds-t3 (5b13f25a88) are as in round 2.
- Step 6, cost: size L, three hot files, two parts. Unchanged, and it fits.

## Notes for the fixer
- Under D3 (i) the committed table holds no post-anchor rows, so (B) supersedes nothing at p2's head. The mutation targets of design.md:111-115 would then be vacuous against the committed table: the all-or-none supersession, the pre-anchor bound classes, and the bands over every ruler. Every kill the note names was measured on the 986-row union: the bound-null row 124914706691, as-drawn red on ref53, and ref30 superseded with 0 offenders. The controls that kill them must load a table with post-anchor rows as their own input, for example the d1848e39fa union frozen as a control fixture, classified per `tests/closure.py`. If those controls read only `tests/replay_cost_draws.tsv`, the kills are vacuous. Carry: R11-REPLAY-COST-CLASS-RULE (item b-kills-under-d3i)
- design.md:52 and :28 both say "band" for two partitions: the pre-anchor bound classes, and the final bands over every ruler. They differ: ref23, ref28 and ref31 are separate bound classes but merge into ref30 as a final band. Name the partition at each call site in code, so the test does not place a post job by the final bands. Carry: R11-REPLAY-COST-CLASS-RULE (item bound-vs-band-partition)

TOKENS input_tokens=25 output_tokens=7635 cache_creation_input_tokens=56872 cache_read_input_tokens=874189 turns=12 (at drafting)
